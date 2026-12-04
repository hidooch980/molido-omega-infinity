"""Fail-closed validator for the 31-case acceptance execution pack."""
import csv
import json
from pathlib import Path

REQUIRED = ["test_id", "preconditions", "synthetic_fixture", "execution_procedure",
            "evidence_required", "independent_review", "owner", "status", "evidence_ref"]
EXPECTED_IDS = {f"T-{number:02d}" for number in range(6, 37)}


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != REQUIRED:
            raise ValueError(f"{path}: header mismatch")
        rows = list(reader)
    for index, row in enumerate(rows, start=2):
        missing = [field for field in REQUIRED if row.get(field) is None]
        if missing:
            raise ValueError(f"{path}: row {index} missing cells: {', '.join(missing)}")
    return rows


def validate_execution_pack(pack_path, register_path, root=None):
    root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    findings = []
    try:
        pack = read_csv(pack_path)
        with Path(register_path).open(newline="", encoding="utf-8") as handle:
            register_reader = csv.DictReader(handle)
            register = list(register_reader)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        return {"valid": False, "findings": [str(exc)], "planned_cases": 0}

    ids = [row.get("test_id", "") for row in pack]
    if len(pack) != 31:
        findings.append("execution pack must contain exactly 31 cases")
    if len(ids) != len(set(ids)):
        findings.append("duplicate execution-pack test_id")
    if set(ids) != EXPECTED_IDS:
        findings.append("execution-pack IDs must be exactly T-06..T-36")

    register_by_id = {row.get("test_id"): row for row in register}
    if not EXPECTED_IDS.issubset(register_by_id):
        findings.append("acceptance register is missing one or more T-06..T-36 cases")

    for row in pack:
        test_id = row.get("test_id", "")
        if test_id not in EXPECTED_IDS:
            continue
        for field in ("preconditions", "synthetic_fixture", "execution_procedure", "evidence_required"):
            if not (row.get(field) or "").strip():
                findings.append(f"{test_id}: {field} is required")
        if row.get("independent_review") not in {"YES", "NO"}:
            findings.append(f"{test_id}: independent_review must be YES or NO")
        if row.get("status") != "NOT_RUN":
            findings.append(f"{test_id}: planning must not change acceptance status from NOT_RUN")
        if (row.get("owner") or "").strip():
            findings.append(f"{test_id}: human owner cannot be invented by this planning pack")
        if (row.get("evidence_ref") or "").strip():
            findings.append(f"{test_id}: evidence reference must remain blank until execution")
        canonical = register_by_id.get(test_id)
        if canonical and canonical.get("status") != "NOT_RUN":
            findings.append(f"{test_id}: source acceptance register is no longer NOT_RUN; reconcile manually")
        if canonical and canonical.get("severity") == "CRITICAL" and row.get("independent_review") != "YES":
            findings.append(f"{test_id}: CRITICAL case requires independent review")
        if canonical and canonical.get("owner", "").strip():
            findings.append(f"{test_id}: source owner is populated; reconcile pack with approved owner")

    report = {
        "valid": not findings,
        "planned_cases": len(pack),
        "scenario_ids": sorted(ids),
        "acceptance_statuses_changed": False,
        "human_owners_assigned": 0,
        "evidence_references_created": 0,
        "findings": findings,
        "limitations": [
            "This is an execution plan, not execution evidence or a product security claim.",
            "All tests must use isolated non-production environments and synthetic data.",
            "Human owners, operators and independent reviewers must be assigned through approved governance.",
            "Any CRITICAL failure blocks the relevant pilot gate."
        ]
    }
    return report


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    result = validate_execution_pack(root / "registries/acceptance_execution_plan.csv",
                                     root / "registries/tests.csv", root)
    Path("molido-acceptance-execution-plan.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["valid"]:
        raise SystemExit(1)
