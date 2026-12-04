"""Fail-closed semantic contracts for Molido's draft catalogues.

This checks consistency and activation safety only; it does not approve any record.
"""
from __future__ import annotations

from collections import Counter


def validate_catalogue_contracts(registries: dict[str, list[dict[str, str]]]) -> list[str]:
    errors: list[str] = []

    def rows(name: str) -> list[dict[str, str]]:
        return registries.get(name, [])

    # A catalogue entry cannot become active without a named accountable owner.
    for filename, status_field, active_values, owner_field in (
        ("councils.csv", "status", {"ACTIVE", "APPROVED", "OPERATIONAL"}, "owner"),
        ("labs.csv", "status", {"ACTIVE", "APPROVED", "OPERATIONAL"}, "owner"),
        ("motors.csv", "status", {"ACTIVE", "APPROVED", "OPERATIONAL"}, "owner"),
        ("commands.csv", "status", {"ACTIVE", "APPROVED", "OPERATIONAL"}, "accountable_owner"),
        ("governance.csv", "status", {"ACTIVE", "APPROVED", "OPERATIONAL"}, "policy_owner"),
    ):
        for row in rows(filename):
            if row.get(status_field, "").strip().upper() in active_values and not row.get(owner_field, "").strip():
                errors.append(f"{filename}:{row.get(next(iter(row)), '?')} active without {owner_field}")

    # The 128 motor placeholders must not masquerade as specified motors.
    motors = rows("motors.csv")
    motor_counts = Counter(row.get("status", "") for row in motors)
    if len(motors) == 148 and (motor_counts["SLOT_UNSPECIFIED"] != 128 or motor_counts["SPECIFICATION_DRAFT_UNAPPROVED"] != 20):
        errors.append("motors.csv expected exactly 128 unspecified slots and 20 unapproved specification drafts")
    for row in motors:
        mid = row.get("motor_id", "?")
        if row.get("status") == "SLOT_UNSPECIFIED":
            for field in ("owner", "inputs", "outputs", "kpi", "cost_model", "rollback"):
                if row.get(field, "").strip():
                    errors.append(f"motors.csv:{mid} unspecified slot has populated {field}")
        elif row.get("status") == "SPECIFICATION_DRAFT_UNAPPROVED":
            for field in ("mandate", "inputs", "outputs", "permissions", "dependencies", "kpi", "cost_model", "rollback"):
                if not row.get(field, "").strip():
                    errors.append(f"motors.csv:{mid} draft missing {field}")
            if row.get("owner", "").strip():
                errors.append(f"motors.csv:{mid} draft has unapproved owner")

    # Council/lab placeholders remain explicitly review-pending; reserved rows stay reserved.
    for filename, key, draft_status, reserved_status in (
        ("councils.csv", "council_id", "DRAFT_OVERLAP_REVIEW", None),
        ("labs.csv", "lab_id", "DRAFT_OVERLAP_REVIEW", "RESERVED"),
    ):
        for row in rows(filename):
            status = row.get("status", "")
            if status not in ({draft_status, reserved_status} if reserved_status else {draft_status}):
                errors.append(f"{filename}:{row.get(key, '?')} has unexpected status {status}")
            if status == draft_status and row.get("owner", "").strip():
                errors.append(f"{filename}:{row.get(key, '?')} has owner before governance approval")

    # Oversight offices must not claim activation before independent staffing.
    for row in rows("oversight.csv"):
        if row.get("status") != "DESIGNED_NOT_ACTIVE":
            errors.append(f"oversight.csv:{row.get('oversight_id', '?')} is not DESIGNED_NOT_ACTIVE")

    # Draft governance and command layers remain design-only until owners and reviews exist.
    for filename, owner_field in (("commands.csv", "accountable_owner"), ("governance.csv", "policy_owner")):
        for row in rows(filename):
            if row.get("status") != "DESIGNED":
                errors.append(f"{filename}:{row.get(next(iter(row)), '?')} has unexpected status")
            if row.get(owner_field, "").strip():
                errors.append(f"{filename}:{row.get(next(iter(row)), '?')} has owner before approval")

    return errors


def load_all():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from audit_registries import load_registry, EXPECTED
    return {name: load_registry(name)[1] for name in EXPECTED}


if __name__ == "__main__":
    import json
    from pathlib import Path
    issues = validate_catalogue_contracts(load_all())
    report = {"contract_integrity": "PASS" if not issues else "FAIL", "issues": issues,
              "scope": "static catalogue consistency and activation-safety only"}
    Path("molido-catalogue-contract-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if issues:
        raise SystemExit(1)
