"""Validate the responsibility-assignment worksheet without assigning anyone."""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_DIR = ROOT / "registries"
SOURCES = {
    "councils": ("councils.csv", "council_id"),
    "labs": ("labs.csv", "lab_id"),
    "motors": ("motors.csv", "motor_id"),
    "commands": ("commands.csv", "command_id"),
    "oversight": ("oversight.csv", "oversight_id"),
    "governance": ("governance.csv", "layer_id"),
}
FIELDS = ("accountable_role_id", "responsible_role_ids", "consulted_role_ids", "informed_role_ids")

def read_rows(name):
    with (REGISTRY_DIR / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def assignment_metrics(rows):
    assigned_rows = 0
    assigned_role_slots = 0
    for row in rows:
        populated = [field for field in FIELDS if row.get(field, "").strip()]
        if populated:
            assigned_rows += 1
            assigned_role_slots += len(populated)
    return {"assigned_rows": assigned_rows, "assigned_role_slots": assigned_role_slots}

def validate_assignments():
    errors = []
    roles = {r["role_id"] for r in read_rows("roles.csv")}
    expected = {(kind, row[key]) for kind, (filename, key) in SOURCES.items() for row in read_rows(filename)}
    rows = read_rows("responsibility_assignments.csv")
    seen = set()
    for row in rows:
        key = (row["entity_type"], row["entity_id"])
        if key in seen:
            errors.append(f"duplicate assignment row: {key}")
        seen.add(key)
        if key not in expected:
            errors.append(f"unknown governed entity: {key}")
        if row["assignment_status"] != "PENDING_HUMAN_REVIEW":
            errors.append(f"{key}: status must remain PENDING_HUMAN_REVIEW")
        for field in FIELDS:
            value = row[field].strip()
            if value:
                ids = [part.strip() for part in value.split(";")]
                if any(not role_id or role_id not in roles for role_id in ids):
                    errors.append(f"{key}: {field} contains unknown role ID")
                if field == "accountable_role_id" and len(ids) != 1:
                    errors.append(f"{key}: exactly one accountable role is required")
    if seen != expected:
        missing = sorted(expected - seen)
        extra = sorted(seen - expected)
        errors.append(f"coverage mismatch: missing={missing[:10]}, extra={extra[:10]}")
    if len(rows) != len(expected):
        errors.append(f"expected {len(expected)} assignment rows, found {len(rows)}")
    return errors

if __name__ == "__main__":
    import json
    errors = validate_assignments()
    rows = read_rows("responsibility_assignments.csv")
    metrics = assignment_metrics(rows)
    report = {"assignment_register": "PASS" if not errors else "FAIL",
              "rows": len(rows),
              "governed_entities": sum(len(read_rows(filename)) for filename, _ in SOURCES.values()),
              **metrics,
              "status": "worksheet only; no assignments or approvals are inferred",
              "issues": errors}
    (ROOT / "molido-responsibility-audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if errors:
        raise SystemExit(1)
