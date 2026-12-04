"""Small deterministic validators used by registry acceptance tests."""
from __future__ import annotations

import csv
import io


def parse_csv_text(content: str) -> tuple[list[str], list[list[str]]]:
    rows = list(csv.reader(io.StringIO(content, newline="")))
    if not rows:
        raise ValueError("CSV is empty")
    header = rows[0]
    if not header or any(not item.strip() for item in header):
        raise ValueError("CSV has blank header")
    if len(header) != len(set(header)):
        raise ValueError("CSV has duplicate header names")
    for line_number, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            raise ValueError(f"line {line_number}: malformed row width")
    return header, rows[1:]


def validate_required_columns(actual: list[str], required: list[str]) -> None:
    missing = [name for name in required if name not in actual]
    if missing:
        raise ValueError("missing required columns: " + ", ".join(missing))


def validate_unique_ids(rows: list[list[str]], id_column: int = 0) -> None:
    ids = [row[id_column].strip() for row in rows]
    if any(not value for value in ids):
        raise ValueError("blank primary ID")
    positions = {}
    for line_number, value in enumerate(ids, start=2):
        positions.setdefault(value, []).append(line_number)
    duplicates = {
        value: lines for value, lines in positions.items() if len(lines) > 1
    }
    if duplicates:
        details = [
            f"{value} at rows {', '.join(str(line) for line in lines)}"
            for value, lines in sorted(duplicates.items())
        ]
        raise ValueError("duplicate primary IDs: " + "; ".join(details))


def validate_dependency_refs(
    records: list[dict[str, str]],
    known_ids: set[str],
    field: str = "dependencies",
) -> None:
    unresolved = []
    for record in records:
        raw = record.get(field, "").strip()
        for dependency in (item.strip() for item in raw.split(";")):
            if dependency and dependency not in known_ids:
                unresolved.append(dependency)
    if unresolved:
        raise ValueError("undeclared dependencies: " + ", ".join(sorted(set(unresolved))))


def validate_single_accountable(assignments: dict[str, list[str]]) -> None:
    invalid = []
    for deliverable, codes in assignments.items():
        count = sum(code.strip().upper() == "A" for code in codes)
        if count != 1:
            invalid.append(f"{deliverable} has {count} accountable owners")
    if invalid:
        raise ValueError("; ".join(invalid))
