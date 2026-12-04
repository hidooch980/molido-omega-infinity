"""Fail-closed governance authority evaluator (reference model only).

It validates declared authority, decision scope, role approval, approval
fingerprints, expiry, distinct actors and independent conflict clearance.
It does not authenticate people, persist approvals, or execute tools.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
AUTHORITY_FIELDS = [
    "actor_id", "role_id", "approval_role", "authority_scope",
    "authority_status", "verified_human", "independent_reviewer",
]
CONFLICT_FIELDS = [
    "decision_id", "approver_id", "reviewer_id", "status",
    "evidence_ref", "reviewed_at_utc",
]
APPROVAL_ROLES = {"human_approver", "owner_approver", "security_approver"}
L4_ROLES = {"owner_approver", "security_approver"}
HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _aware_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed


def _index_unique(rows: Iterable[Mapping[str, str]], key: str):
    result = {}
    duplicates = set()
    for row in rows:
        value = str(row.get(key, "")).strip()
        if not value:
            continue
        if value in result:
            duplicates.add(value)
        else:
            result[value] = row
    return result, duplicates


def evaluate_authority(
    decision: Mapping[str, object],
    approvals: Iterable[Mapping[str, str]],
    authority_rows: Iterable[Mapping[str, str]],
    role_rows: Iterable[Mapping[str, str]],
    conflict_clearances: Iterable[Mapping[str, str]],
    *,
    now: datetime,
) -> dict:
    """Evaluate an approval bundle; any missing/ambiguous evidence denies it."""
    findings = []

    def deny(rule, message):
        findings.append({"rule_id": rule, "message": message})

    decision_id = str(decision.get("decision_id", "")).strip()
    requester_id = str(decision.get("requester_id", "")).strip()
    risk = str(decision.get("risk_level", "")).strip()
    digest = str(decision.get("action_digest", "")).strip()

    if not decision_id or not requester_id:
        deny("GA-001", "Decision ID and requester ID are required.")
    if risk not in {"L0", "L1", "L2", "L3", "L4"}:
        deny("GA-002", "Unknown or missing risk level.")
    if now.tzinfo is None or now.utcoffset() is None:
        deny("GA-003", "Evaluation clock must be timezone-aware.")
        return {"allowed": False, "code": "AUTHORITY_DENIED", "decision_id": decision_id,
                "findings": findings, "approval_count": len(list(approvals))}
    if risk in {"L3", "L4"} and not HEX_SHA256.fullmatch(digest):
        deny("GA-004", "High-risk decision requires a canonical lowercase SHA-256 action digest.")

    approvals = list(approvals)
    authorities, duplicate_authorities = _index_unique(authority_rows, "actor_id")
    roles, duplicate_roles = _index_unique(role_rows, "role_id")
    clearances = list(conflict_clearances)

    if duplicate_authorities:
        deny("GA-005", "Authority registry contains duplicate actor IDs.")
    if duplicate_roles:
        deny("GA-006", "Role registry contains duplicate role IDs.")

    if risk in {"L0", "L1", "L2"}:
        if approvals:
            deny("GA-007", "Low-risk decisions must not carry ambiguous high-risk approval bundles.")
        return {"allowed": not findings, "code": "LOW_RISK_NO_APPROVAL" if not findings else "AUTHORITY_DENIED",
                "decision_id": decision_id, "findings": findings, "approval_count": len(approvals)}

    if not approvals:
        deny("GA-008", "At least one human approval is required for L3/L4.")

    seen_ids = set()
    seen_actors = set()
    valid_roles = set()

    for approval in approvals:
        approval_id = str(approval.get("approval_id", "")).strip()
        actor_id = str(approval.get("actor_id", "")).strip()
        role_name = str(approval.get("approval_role", "")).strip()
        if not approval_id or approval_id in seen_ids:
            deny("GA-009", "Approval IDs must be present and unique.")
        seen_ids.add(approval_id)
        if not actor_id or actor_id in seen_actors:
            deny("GA-010", "Approver actor IDs must be present and distinct.")
        seen_actors.add(actor_id)
        if actor_id == requester_id:
            deny("GA-011", "Requester cannot approve their own decision.")
        if role_name not in APPROVAL_ROLES:
            deny("GA-012", "Approval role is not permitted.")
        valid_roles.add(role_name)
        if str(approval.get("action_digest", "")).strip() != digest:
            deny("GA-013", "Approval is not bound to the exact decision action digest.")
        try:
            if _aware_time(str(approval.get("expires_at", ""))) <= now:
                deny("GA-014", "Approval is expired.")
        except (TypeError, ValueError):
            deny("GA-015", "Approval expiry is missing, invalid, or timezone-naive.")

        authority = authorities.get(actor_id)
        if authority is None:
            deny("GA-016", "Approver has no unique authority record.")
            continue
        role_id = str(authority.get("role_id", "")).strip()
        role = roles.get(role_id)
        if (authority.get("authority_status") != "APPROVED"
                or authority.get("verified_human") != "true"
                or role is None or role.get("status") != "APPROVED"):
            deny("GA-017", "Approver human verification, authority, or role approval is incomplete.")
        if authority.get("approval_role") != role_name:
            deny("GA-018", "Approval role does not match the registered authority role.")
        if authority.get("authority_scope") != f"decision:{decision_id}":
            deny("GA-019", "Authority must be explicitly scoped to this decision; wildcard scope is not accepted.")

        matches = [row for row in clearances
                   if row.get("decision_id") == decision_id and row.get("approver_id") == actor_id]
        if len(matches) != 1:
            deny("GA-020", "Exactly one independent conflict clearance is required per approver and decision.")
            continue
        clearance = matches[0]
        reviewer_id = str(clearance.get("reviewer_id", "")).strip()
        if clearance.get("status") != "CLEARED" or not clearance.get("evidence_ref", "").strip():
            deny("GA-021", "Conflict clearance is not cleared or lacks evidence.")
        if not reviewer_id or reviewer_id in {actor_id, requester_id}:
            deny("GA-022", "Conflict reviewer must be distinct from requester and approver.")
        try:
            _aware_time(str(clearance.get("reviewed_at_utc", "")))
        except (TypeError, ValueError):
            deny("GA-023", "Conflict clearance timestamp must be timezone-aware.")
        reviewer_authority = authorities.get(reviewer_id)
        if reviewer_authority is None:
            deny("GA-024", "Conflict reviewer has no unique authority record.")
        else:
            reviewer_role = roles.get(str(reviewer_authority.get("role_id", "")).strip())
            if (reviewer_authority.get("authority_status") != "APPROVED"
                    or reviewer_authority.get("verified_human") != "true"
                    or reviewer_authority.get("independent_reviewer") != "true"
                    or reviewer_authority.get("authority_scope") != f"decision:{decision_id}"
                    or reviewer_role is None or reviewer_role.get("status") != "APPROVED"):
                deny("GA-025", "Conflict reviewer is not independently authorized for this decision.")

    if risk == "L3" and len(approvals) != 1:
        deny("GA-026", "L3 requires exactly one distinct authorized human approver.")
    if risk == "L4":
        if len(approvals) != 2 or not L4_ROLES.issubset(valid_roles):
            deny("GA-027", "L4 requires exactly two distinct approvers: owner and security.")
    allowed = not findings
    return {
        "allowed": allowed,
        "code": "AUTHORIZED_REFERENCE_ONLY" if allowed else "AUTHORITY_DENIED",
        "decision_id": decision_id,
        "risk_level": risk,
        "action_digest": digest,
        "approval_count": len(approvals),
        "findings": findings,
        "limitations": [
            "Reference evaluator only; no tool is invoked.",
            "verified_human and authority records are declarations, not cryptographic identity proof.",
            "Conflict clearance is a declared record, not proof of an independently controlled review.",
            "No persistent approval store, replay protection, immutable audit anchor, or production gateway exists.",
        ],
    }


def validate_registry(authority_path: Path, conflict_path: Path, roles_path: Path) -> dict:
    issues = []
    def read(path, expected):
        try:
            with path.open(newline="", encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != expected:
                    issues.append(f"{path.name}: schema mismatch")
                    return []
                return list(reader)
        except (OSError, UnicodeError, csv.Error) as exc:
            issues.append(f"{path.name}: cannot read registry: {exc}")
            return []
    authority = read(authority_path, AUTHORITY_FIELDS)
    conflicts = read(conflict_path, CONFLICT_FIELDS)
    try:
        with roles_path.open(newline="", encoding="utf-8") as handle:
            roles_reader = csv.DictReader(handle)
            if not roles_reader.fieldnames or "role_id" not in roles_reader.fieldnames or "status" not in roles_reader.fieldnames:
                issues.append("roles.csv: role_id/status columns missing")
                roles = []
            else:
                roles = list(roles_reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        issues.append(f"roles.csv: cannot read registry: {exc}")
        roles = []
    authority_by_actor, duplicate_actors = _index_unique(authority, "actor_id")
    if duplicate_actors:
        issues.append("audit_authority.csv: duplicate actor_id values")
    role_by_id, duplicate_role_ids = _index_unique(roles, "role_id")
    if duplicate_role_ids:
        issues.append("roles.csv: duplicate role_id values")
    allowed_status = {"PENDING", "APPROVED", "REVOKED"}
    for index, row in enumerate(authority, start=2):
        actor = row.get("actor_id", "").strip()
        role_id = row.get("role_id", "").strip()
        approval_role = row.get("approval_role", "").strip()
        scope = row.get("authority_scope", "").strip()
        if not actor or not role_id or not scope:
            issues.append(f"audit_authority.csv:{index}: actor_id, role_id and authority_scope are required")
        if row.get("authority_status") not in allowed_status:
            issues.append(f"audit_authority.csv:{index}: invalid authority_status")
        if row.get("verified_human") not in {"true", "false"}:
            issues.append(f"audit_authority.csv:{index}: verified_human must be true or false")
        if row.get("independent_reviewer") not in {"true", "false"}:
            issues.append(f"audit_authority.csv:{index}: independent_reviewer must be true or false")
        if scope == "*" or (scope and not scope.startswith("decision:")) or scope == "decision:":
            issues.append(f"audit_authority.csv:{index}: authority_scope must be decision-specific; wildcard is forbidden")
        if approval_role and approval_role not in APPROVAL_ROLES:
            issues.append(f"audit_authority.csv:{index}: invalid approval_role")
        if row.get("authority_status") == "APPROVED":
            role = role_by_id.get(role_id)
            if row.get("verified_human") != "true" or role is None or role.get("status") != "APPROVED":
                issues.append(f"audit_authority.csv:{index}: approved authority requires verified human and approved role")
            if not approval_role and row.get("independent_reviewer") != "true":
                issues.append(f"audit_authority.csv:{index}: approved non-reviewer authority requires approval_role")
    seen_clearances = set()
    for index, row in enumerate(conflicts, start=2):
        decision_id = row.get("decision_id", "").strip()
        approver_id = row.get("approver_id", "").strip()
        reviewer_id = row.get("reviewer_id", "").strip()
        key = (decision_id, approver_id)
        if not decision_id or not approver_id or not reviewer_id:
            issues.append(f"authority_conflicts.csv:{index}: decision_id, approver_id and reviewer_id are required")
        if key in seen_clearances:
            issues.append(f"authority_conflicts.csv:{index}: duplicate decision/approver clearance")
        seen_clearances.add(key)
        if reviewer_id and reviewer_id == approver_id:
            issues.append(f"authority_conflicts.csv:{index}: reviewer must differ from approver")
        if row.get("status") not in {"PENDING", "CLEARED", "CONFLICT", "REVOKED"}:
            issues.append(f"authority_conflicts.csv:{index}: invalid clearance status")
        if not row.get("evidence_ref", "").strip():
            issues.append(f"authority_conflicts.csv:{index}: evidence_ref is required")
        try:
            _aware_time(row.get("reviewed_at_utc", ""))
        except (TypeError, ValueError):
            issues.append(f"authority_conflicts.csv:{index}: reviewed_at_utc must be timezone-aware")
        reviewer = authority_by_actor.get(reviewer_id)
        if reviewer is None or reviewer.get("authority_status") != "APPROVED" or reviewer.get("verified_human") != "true" or reviewer.get("independent_reviewer") != "true":
            issues.append(f"authority_conflicts.csv:{index}: reviewer must be an approved verified independent reviewer")
    return {
        "registry_integrity": "PASS" if not issues else "FAIL",
        "authority_records": len(authority),
        "conflict_clearance_records": len(conflicts),
        "approved_authority_records": sum(
            row.get("authority_status") == "APPROVED" and row.get("verified_human") == "true"
            for row in authority
        ),
        "issues": issues,
        "operational_status": "NO_AUTHORITY_CONFIGURED" if not authority else "DECLARATIONS_REQUIRE_INDEPENDENT_VERIFICATION",
        "limitations": [
            "Schema and consistency checks only; empty registries are not proof of operational readiness.",
            "No human identity is authenticated and no authority is activated by this validator.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--authority", type=Path, default=ROOT / "registries/audit_authority.csv")
    parser.add_argument("--conflicts", type=Path, default=ROOT / "registries/authority_conflicts.csv")
    parser.add_argument("--roles", type=Path, default=ROOT / "registries/roles.csv")
    parser.add_argument("--report", type=Path, default=ROOT / "molido-governance-authority-audit.json")
    args = parser.parse_args()
    report = validate_registry(args.authority, args.conflicts, args.roles)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report["registry_integrity"] == "PASS" else 1)


if __name__ == "__main__":
    main()
