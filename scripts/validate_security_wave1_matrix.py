"""Validate the evidence plan for security acceptance scenarios T-11..T-17.

This validates completeness and honest status labels only. It does not execute
security controls or convert a planned scenario into acceptance evidence.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

FIELDS = [
    "acceptance_id", "threat", "required_control", "negative_test",
    "expected_result", "evidence_required", "status",
]
REQUIRED_IDS = {"T-11", "T-12", "T-13", "T-14", "T-15", "T-16", "T-17"}
EXPECTED_RESULTS = {"DENY", "STOP"}


def validate_rows(rows: list[dict[str, str]], fieldnames: list[str] | None) -> dict:
    findings: list[str] = []
    if fieldnames != FIELDS:
        findings.append("schema mismatch: exact required columns and order are mandatory")
        return {"valid": False, "row_count": len(rows), "findings": findings}

    seen: set[str] = set()
    for line, row in enumerate(rows, start=2):
        scenario = (row.get("acceptance_id") or "").strip()
        if not scenario:
            findings.append(f"row {line}: acceptance_id is blank")
        elif scenario in seen:
            findings.append(f"row {line}: duplicate acceptance_id {scenario}")
        seen.add(scenario)
        for field in FIELDS:
            if not (row.get(field) or "").strip():
                findings.append(f"row {line}: {field} is required")
        if row.get("expected_result") not in EXPECTED_RESULTS:
            findings.append(f"row {line}: expected_result must be DENY or STOP")
        if row.get("status") != "NOT_RUN":
            findings.append(f"row {line}: planned security scenario must remain NOT_RUN")
    missing = sorted(REQUIRED_IDS - seen)
    extra = sorted(seen - REQUIRED_IDS)
    if missing:
        findings.append("missing required scenarios: " + ", ".join(missing))
    if extra:
        findings.append("unexpected scenarios: " + ", ".join(extra))
    if len(rows) != len(REQUIRED_IDS):
        findings.append(f"exactly {len(REQUIRED_IDS)} security scenarios are required")
    return {"valid": not findings, "row_count": len(rows), "scenario_ids": sorted(seen),
            "acceptance_states_changed": False, "findings": findings}


def validate_file(path: Path) -> dict:
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            return validate_rows(list(reader), reader.fieldnames)
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"valid": False, "row_count": 0, "acceptance_states_changed": False,
                "findings": [f"cannot read security matrix: {exc}"]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", default="registries/security_wave1_matrix.csv")
    parser.add_argument("--report", default="molido-security-wave1-matrix.json")
    args = parser.parse_args()
    report = validate_file(Path(args.matrix))
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
