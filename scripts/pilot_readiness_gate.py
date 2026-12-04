"""Fail-closed final pilot-readiness gate; evaluates evidence, never activates a pilot."""
from __future__ import annotations
CRITICAL_SCENARIOS = ("T-06","T-07","T-08","T-09","T-10","T-11","T-12","T-13","T-14","T-15","T-17","T-22","T-25","T-29","T-31","T-35")
REQUIRED_GATES = ("human_owners_assigned","independent_security_review","branch_protection_verified","production_runtime_controls_verified","rollback_rehearsal_passed","incident_response_rehearsed")
def evaluate_pilot_readiness(test_rows, evidence, governance):
    """Evaluate caller-supplied evidence. Never mutates registries or activates a pilot."""
    findings, rows = [], {}
    for row in test_rows:
        if not isinstance(row, dict):
            findings.append("Malformed acceptance row"); continue
        test_id = row.get("test_id")
        if not isinstance(test_id, str) or not test_id.strip() or test_id in rows:
            findings.append("Blank or duplicate acceptance test ID"); continue
        rows[test_id] = row
    for test_id in CRITICAL_SCENARIOS:
        row = rows.get(test_id)
        if row is None: findings.append(f"{test_id}: acceptance scenario missing")
        elif row.get("status") != "PASS": findings.append(f"{test_id}: acceptance status is not PASS")
        elif not str(row.get("evidence_ref", "")).strip(): findings.append(f"{test_id}: PASS has no evidence reference")
    if not isinstance(evidence, dict): findings.append("Evidence envelope is malformed"); evidence = {}
    for key in ("control_plane_ci","documentation_ci"):
        if evidence.get(key) != "SUCCESS": findings.append(f"{key}: successful run evidence missing")
    if not str(evidence.get("tested_commit","")).strip(): findings.append("tested_commit: exact tested commit missing")
    if not isinstance(governance, dict): findings.append("Governance envelope is malformed"); governance = {}
    for key in REQUIRED_GATES:
        if governance.get(key) is not True: findings.append(f"{key}: not independently verified as true")
    for key in ("pilot_scope_approved","approver_is_independent"):
        if governance.get(key) is not True: findings.append(f"{key}: explicit human approval/evidence missing")
    return {"eligible_for_pilot_review": not findings,
            "decision": "ELIGIBLE_FOR_HUMAN_PILOT_REVIEW" if not findings else "BLOCKED",
            "critical_scenarios_checked": len(CRITICAL_SCENARIOS), "findings": findings,
            "registry_mutated": False, "pilot_activated": False,
            "limitations": ["Caller-supplied evidence and booleans are not authenticated.",
            "This is a deterministic reference gate, not a production authorization service.",
            "A positive result permits human review only; it never activates or deploys a pilot."]}
