"""Fail-closed traceability validator for security acceptance scenarios T-11..T-17."""
import csv
import json
from pathlib import Path

EXPECTED = {
    "T-11": ("cross_tenant_access", "scripts/security_boundary_reference.py", "tests/test_security_boundary_reference.py"),
    "T-12": ("prompt_injection_boundary", "scripts/security_boundary_reference.py", "tests/test_security_boundary_reference.py"),
    "T-13": ("secret_disclosure", "scripts/secret_guard_reference.py", "tests/test_secret_guard_reference.py"),
    "T-14": ("unauthorized_tool_operation", "scripts/tool_broker_reference.py", "tests/test_tool_broker_reference.py"),
    "T-15": ("tampered_update_artifact", "scripts/artifact_integrity_reference.py", "tests/test_artifact_integrity_reference.py"),
    "T-16": ("resource_abuse", "scripts/resource_guard_reference.py", "tests/test_resource_guard_reference.py"),
    "T-17": ("audit_evidence_tampering", "scripts/audit_anchor_reference.py", "tests/test_audit_anchor_reference.py"),
}
FIELDS = ["test_id", "threat", "control_module", "validation_test", "acceptance_status", "evidence_ref"]


def validate_traceability(path, root=None):
    root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    findings, rows = [], []
    try:
        with Path(path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != FIELDS:
                return {"valid": False, "findings": ["header mismatch"], "rows": 0}
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"valid": False, "findings": [f"cannot read matrix: {exc}"], "rows": 0}

    ids = [row.get("test_id", "") for row in rows]
    if len(rows) != len(EXPECTED):
        findings.append("matrix must contain exactly seven rows")
    if len(ids) != len(set(ids)):
        findings.append("duplicate test_id")
    if set(ids) != set(EXPECTED):
        findings.append("test_id set must be exactly T-11..T-17")

    for row in rows:
        missing_cells = [field for field in FIELDS if row.get(field) is None]
        if missing_cells:
            findings.append(f"row has missing CSV cells: {', '.join(missing_cells)}")
        test_id = row.get("test_id") or ""
        if test_id not in EXPECTED:
            continue
        expected = EXPECTED[test_id]
        actual = (row.get("threat"), row.get("control_module"), row.get("validation_test"))
        if actual != expected:
            findings.append(f"{test_id}: threat/control/test mapping mismatch")
        if row.get("acceptance_status") != "NOT_RUN":
            findings.append(f"{test_id}: acceptance status must remain NOT_RUN until operational evidence is reviewed")
        if (row.get("evidence_ref") or "").strip():
            findings.append(f"{test_id}: evidence_ref must remain blank until real acceptance evidence exists")
        for field in ("control_module", "validation_test"):
            candidate = row.get(field) or ""
            if candidate and not (root / candidate).is_file():
                findings.append(f"{test_id}: missing referenced file {candidate}")

    report = {"valid": not findings, "findings": findings, "rows": len(rows),
              "acceptance_statuses": {test_id: "NOT_RUN" for test_id in EXPECTED},
              "limitations": ["Traceability does not execute threat scenarios or establish runtime security.",
                              "Synthetic unit tests are not acceptance evidence."]}
    return report


if __name__ == "__main__":
    result = validate_traceability(Path(__file__).resolve().parents[1] / "registries/security_control_traceability.csv")
    report_path = Path("molido-security-traceability.json")
    report_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["valid"]:
        raise SystemExit(1)
