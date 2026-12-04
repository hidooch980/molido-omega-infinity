"""Deterministic, read-only audit of Molido CSV registries.

Exit code is non-zero only for structural integrity failures. Unfilled design
fields are reported as backlog, never silently promoted to completed status.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_DIR = ROOT / "registries"
EXPECTED = {
    "roles.csv": (11, 500),
    "councils.csv": (8, 47),
    "motors.csv": (14, 148),
    "labs.csv": (9, 27),
    "oversight.csv": (6, 15),
    "commands.csv": (5, 8),
    "governance.csv": (5, 32),
    "memory.csv": (7, 8),
    "tests.csv": (8, 36),
}
EXPECTED_HEADERS = {
    "roles.csv": ("role_id", "command_area", "slot", "title", "status", "owner", "accountability", "dependencies", "authority", "kpi", "test_id"),
    "councils.csv": ("council_id", "name", "mandate", "status", "owner", "dependencies", "kpi", "test_id"),
    "motors.csv": ("motor_id", "family", "name", "mandate", "status", "owner", "inputs", "outputs", "permissions", "dependencies", "kpi", "test_id", "cost_model", "rollback"),
    "labs.csv": ("lab_id", "name", "mission", "status", "owner", "independence", "dependencies", "kpi", "test_id"),
    "oversight.csv": ("oversight_id", "name", "scope", "reporting_line", "stop_right", "status"),
    "commands.csv": ("command_id", "name", "scope", "accountable_owner", "status"),
    "governance.csv": ("layer_id", "name", "control_domain", "policy_owner", "status"),
    "memory.csv": ("memory_id", "name", "purpose", "data_class", "retention", "access_policy", "status"),
    "tests.csv": ("test_id", "category", "scenario", "expected_result", "severity", "owner", "status", "evidence_ref"),
}


def load_registry(filename: str) -> tuple[list[str], list[dict[str, str]]]:
    expected_columns, expected_rows = EXPECTED[filename]
    path = REGISTRY_DIR / filename
    with path.open(newline="", encoding="utf-8") as handle:
        parsed = list(csv.reader(handle))
    if not parsed:
        raise ValueError(f"{filename}: empty CSV")
    headers = parsed[0]
    if len(headers) != expected_columns or len(set(headers)) != len(headers):
        raise ValueError(f"{filename}: invalid or duplicate headers")
    if tuple(headers) != EXPECTED_HEADERS[filename]:
        raise ValueError(f"{filename}: header names or order do not match schema")
    if any(not header.strip() for header in headers):
        raise ValueError(f"{filename}: blank header")
    if any(len(row) != len(headers) for row in parsed[1:]):
        raise ValueError(f"{filename}: malformed row width")
    rows = [dict(zip(headers, values)) for values in parsed[1:]]
    if len(rows) != expected_rows:
        raise ValueError(
            f"{filename}: expected {expected_rows} rows, found {len(rows)}"
        )
    primary_key = headers[0]
    identifiers = [row.get(primary_key, "").strip() for row in rows]
    if any(not value for value in identifiers):
        raise ValueError(f"{filename}: blank {primary_key}")
    duplicates = sorted(key for key, count in Counter(identifiers).items() if count > 1)
    if duplicates:
        raise ValueError(f"{filename}: duplicate {primary_key}: {duplicates}")
    return headers, rows


def build_report() -> dict:
    registries = {name: load_registry(name)[1] for name in EXPECTED}
    roles = registries["roles.csv"]
    tests = registries["tests.csv"]
    motors = registries["motors.csv"]

    role_areas = Counter(row["command_area"] for row in roles)
    role_pending_titles = sum(row["title"].strip() == "PENDING_TITLE_MIGRATION" for row in roles)
    role_proposed_titles = sum(row["status"] == "PROPOSED_DRAFT_UNAPPROVED" for row in roles)
    role_named_drafts = sum(row["status"] == "NAMED_DRAFT_ID_RECONCILIATION_PENDING" for row in roles)
    role_missing_owners = sum(not row["owner"].strip() for row in roles)
    motor_status = Counter(row["status"] for row in motors)
    test_status = Counter(row["status"] for row in tests)
    test_ids = {row["test_id"] for row in tests}

    owner_fields = {
        "roles.csv": "owner",
        "councils.csv": "owner",
        "motors.csv": "owner",
        "labs.csv": "owner",
        "commands.csv": "accountable_owner",
        "governance.csv": "policy_owner",
        "tests.csv": "owner",
    }
    ownership_backlog = {
        filename: sum(not row.get(field, "").strip() for row in registries[filename])
        for filename, field in owner_fields.items()
    }

    unresolved_test_refs = []
    for filename, rows in registries.items():
        if "test_id" not in rows[0]:
            continue
        for row in rows:
            reference = row.get("test_id", "").strip()
            if reference and reference not in test_ids:
                unresolved_test_refs.append(
                    {"registry": filename, "record_id": next(iter(row.values())), "test_id": reference}
                )

    unresolved_counts = dict(sorted(Counter(item["registry"] for item in unresolved_test_refs).items()))
    return {
        "integrity": "PASS",
        "registry_counts": {name: len(rows) for name, rows in registries.items()},
        "roles": {
            "total": len(roles),
            "command_areas": len(role_areas),
            "slots_per_area": dict(sorted(role_areas.items())),
            "pending_titles": role_pending_titles,
            "proposed_titles_pending_approval": role_proposed_titles,
            "named_drafts_pending_reconciliation": role_named_drafts,
            "missing_owners": role_missing_owners,
        },
        "ownership_backlog_by_registry": ownership_backlog,
        "ownership_backlog_total": sum(ownership_backlog.values()),
        "motors": {"total": len(motors), "status_counts": dict(sorted(motor_status.items()))},
        "acceptance_tests": {
            "total": len(tests),
            "status_counts": dict(sorted(test_status.items())),
            "all_not_run": all(row["status"] == "NOT_RUN" for row in tests),
        },
        "referential_integrity": "PASS" if not unresolved_test_refs else "FAIL",
        "unresolved_test_references": unresolved_test_refs,
        "unresolved_test_reference_counts": unresolved_counts,
        "limitations": [
            "Structural integrity does not prove semantic completeness or operational deployment.",
            "T-06 through T-36 remain NOT_RUN; the first five cases cover repository and synthetic helper tests only.",
            "Unresolved references and blank ownership fields are backlog, not PASS.",
        ],
    }


if __name__ == "__main__":
    report = build_report()
    report_text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    Path("molido-registry-audit.json").write_text(report_text, encoding="utf-8")
    print(report_text, end="")
    if report["unresolved_test_references"]:
        raise SystemExit("Unresolved test references remain; see audit report.")
