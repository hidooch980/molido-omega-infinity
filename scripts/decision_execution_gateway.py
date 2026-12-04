"""Reference-only, fail-closed decision execution gateway."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Iterable, Mapping
from approval_policy import ActionRequest, Approval, evaluate_action, action_digest
from governance_authority import evaluate_authority

@dataclass(frozen=True)
class GatewayResult:
    allowed_for_reference: bool
    code: str
    decision_id: str
    action_digest: str
    findings: tuple[str, ...]
    limitations: tuple[str, ...] = (
        "Reference-only authorization result; it is not an execution permit.",
        "No tool, network, subprocess, payment, trade, publication, or external side effect is invoked.",
        "Actor and authority declarations are not cryptographically authenticated.",
        "No persistent replay store, atomic consume operation, or production enforcement boundary exists.",
    )

def evaluate_gateway(request: ActionRequest, *, decision_id: str,
    approvals: Iterable[Approval], authority_rows: Iterable[Mapping[str, str]],
    role_rows: Iterable[Mapping[str, str]], conflict_clearances: Iterable[Mapping[str, str]],
    now: datetime, kill_switches: Iterable[str] = (),
    allowed_tools: Mapping[str, set[str]] | None = None) -> GatewayResult:
    """Revalidate policy immediately before hypothetical dispatch; never dispatch."""
    try:
        digest = action_digest(request)
    except (TypeError, ValueError) as exc:
        return GatewayResult(False, "INVALID_REQUEST", decision_id, "", (str(exc),))
    approval_rows = tuple(approvals)
    policy = evaluate_action(request, approval_rows, now=now,
        kill_switches=kill_switches, allowed_tools=allowed_tools)
    if not policy.allowed:
        return GatewayResult(False, policy.code, decision_id, digest, tuple(policy.reasons))
    if request.risk_level in {"L3", "L4"}:
        decision = {"decision_id": decision_id, "requester_id": request.actor_id,
            "risk_level": request.risk_level, "action_digest": digest}
        authority_approvals = [{
            "approval_id": item.approval_id, "actor_id": item.approver_id,
            "approval_role": item.approver_role, "action_digest": item.action_digest,
            "expires_at": item.expires_at} for item in approval_rows]
        authority = evaluate_authority(decision, authority_approvals, authority_rows,
            role_rows, conflict_clearances, now=now)
        if not authority.get("allowed", False):
            messages = tuple(f'{item.get("rule_id", "AUTHORITY")}: {item.get("message", "denied")}'
                for item in authority.get("findings", []))
            return GatewayResult(False, "AUTHORITY_DENIED", decision_id, digest, messages)
    return GatewayResult(True, "AUTHORIZED_REFERENCE_ONLY", decision_id, digest, ())

def result_as_dict(result: GatewayResult) -> dict:
    """Return a JSON-safe, explicitly non-executable decision record."""
    return asdict(result)
