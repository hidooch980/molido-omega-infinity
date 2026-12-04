"""Reference-only approval policy evaluator for Molido.

This module evaluates an action request. It does not execute tools, persist
approvals, authenticate people, or replace a production policy gateway.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from typing import Iterable, Mapping


RISK_LEVELS = {"L0", "L1", "L2", "L3", "L4"}
L3_APPROVER_ROLES = {"human_approver", "owner_approver", "security_approver"}
L4_REQUIRED_ROLES = {"owner_approver", "security_approver"}


@dataclass(frozen=True)
class ActionRequest:
    action_id: str
    actor_id: str
    risk_level: str
    action: str
    target: str
    parameters: Mapping[str, object]
    version: str
    tool_id: str = ""


@dataclass(frozen=True)
class Approval:
    approval_id: str
    approver_id: str
    approver_role: str
    is_human: bool
    action_digest: str
    expires_at: str


@dataclass(frozen=True)
class Decision:
    allowed: bool
    code: str
    reasons: tuple[str, ...]
    action_digest: str


def action_digest(request: ActionRequest) -> str:
    """Hash the exact action, target, parameters, actor, tool and version."""
    payload = {
        "action_id": request.action_id,
        "actor_id": request.actor_id,
        "risk_level": request.risk_level,
        "action": request.action,
        "target": request.target,
        "parameters": request.parameters,
        "version": request.version,
        "tool_id": request.tool_id,
    }
    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _parse_aware_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    return parsed


def evaluate_action(
    request: ActionRequest,
    approvals: Iterable[Approval] = (),
    *,
    now: datetime,
    kill_switches: Iterable[str] = (),
    allowed_tools: Mapping[str, set[str]] | None = None,
) -> Decision:
    """Return a fail-closed decision; never invokes the requested action.

    L0-L2 require no approval in this reference policy. L3 requires one valid
    human approval. L4 requires two distinct human approvers: one owner and
    one security approver. Approval is bound to the exact request digest.
    """
    try:
        digest = action_digest(request)
    except (TypeError, ValueError) as exc:
        return Decision(False, "INVALID_REQUEST", (f"non-canonical request: {exc}",), "")

    if request.risk_level not in RISK_LEVELS:
        return Decision(False, "INVALID_RISK_LEVEL", ("unknown risk level",), digest)
    if not request.action_id or not request.actor_id or not request.action or not request.target or not request.version:
        return Decision(False, "INVALID_REQUEST", ("required action identity fields are blank",), digest)
    if now.tzinfo is None or now.utcoffset() is None:
        return Decision(False, "INVALID_CLOCK", ("evaluation time must include a timezone",), digest)

    active_stops = set(kill_switches)
    if "system" in active_stops:
        return Decision(False, "EMERGENCY_STOP", ("system kill switch is active",), digest)
    if f"agent:{request.actor_id}" in active_stops:
        return Decision(False, "EMERGENCY_STOP", ("actor kill switch is active",), digest)
    if request.tool_id and f"tool:{request.tool_id}" in active_stops:
        return Decision(False, "EMERGENCY_STOP", ("tool kill switch is active",), digest)

    if request.tool_id and allowed_tools is not None:
        actor_tools = allowed_tools.get(request.actor_id, set())
        if request.tool_id not in actor_tools:
            return Decision(False, "TOOL_NOT_ALLOWED", ("tool is outside the actor capability set",), digest)

    if request.risk_level in {"L0", "L1", "L2"}:
        return Decision(True, "APPROVAL_NOT_REQUIRED", (), digest)

    valid: dict[str, Approval] = {}
    seen_approval_ids: set[str] = set()
    rejected: list[str] = []
    for approval in approvals:
        if not approval.approval_id or not approval.approver_id:
            rejected.append("approval identity is incomplete")
            continue
        if approval.approval_id in seen_approval_ids:
            rejected.append(f"{approval.approval_id}: duplicate approval record identity")
            continue
        seen_approval_ids.add(approval.approval_id)
        if not approval.is_human:
            rejected.append(f"{approval.approver_id}: approver is not human")
            continue
        if approval.approver_id == request.actor_id:
            rejected.append(f"{approval.approver_id}: self-approval is forbidden")
            continue
        if approval.action_digest != digest:
            rejected.append(f"{approval.approver_id}: approval is bound to a different action")
            continue
        if approval.approver_role not in L3_APPROVER_ROLES:
            rejected.append(f"{approval.approver_id}: role cannot approve this action")
            continue
        try:
            expiry = _parse_aware_datetime(approval.expires_at)
        except (TypeError, ValueError):
            rejected.append(f"{approval.approver_id}: expiry is invalid or has no timezone")
            continue
        if expiry <= now:
            rejected.append(f"{approval.approver_id}: approval has expired")
            continue
        if approval.approver_id in valid:
            rejected.append(f"{approval.approver_id}: duplicate approval identity")
            continue
        valid[approval.approver_id] = approval

    if request.risk_level == "L3":
        if not valid:
            reasons = tuple(rejected) or ("one valid human approval is required",)
            return Decision(False, "HUMAN_APPROVAL_REQUIRED", reasons, digest)
        return Decision(True, "HUMAN_APPROVED", tuple(rejected), digest)

    roles = {approval.approver_role for approval in valid.values()}
    missing_roles = sorted(L4_REQUIRED_ROLES - roles)
    if len(valid) < 2 or missing_roles:
        reasons = list(rejected)
        if len(valid) < 2:
            reasons.append("two distinct human approvers are required")
        if missing_roles:
            reasons.append("missing required approval roles: " + ", ".join(missing_roles))
        return Decision(False, "DUAL_APPROVAL_REQUIRED", tuple(reasons), digest)
    return Decision(True, "DUAL_HUMAN_APPROVED", tuple(rejected), digest)
