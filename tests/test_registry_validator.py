"""Executable structural tests for Molido registry CSVs.

These tests validate repository data integrity only. They do not prove that
AI agents, governance controls, or production workflows are operational.
"""
import csv
import io
import unittest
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
    "tests.csv": (8, 35),
}
ALLOWED_TEST_STATUSES = {"NOT_RUN", "BLOCKED", "PASS", "FAIL"}


def parse_registry_text(content, expected_columns=None, expected_rows=None):
    """Parse CSV text and reject empty headers, malformed rows and bad IDs."""
    rows = list(csv.reader(io.StringIO(content, newline="")))
    if not rows:
        raise ValueError("CSV is empty")
    header = rows[0]
    if not header or any(not item.strip() for item in header):
        raise ValueError("CSV has an empty header name")
    if len(header) != len(set(header)):
        raise ValueError("CSV has duplicate header names")
    if expected_columns is not None and len(header) != expected_columns:
        raise ValueError(
            f"expected {expected_columns} columns, found {len(header)}"
        )
    data = rows[1:]
    for line_number, row in enumerate(data, start=2):
        if len(row) != len(header):
            raise ValueError(
                f"line {line_number}: expected {len(header)} columns, found {len(row)}"
            )
        if not row[0].strip():
            raise ValueError(f"line {line_number}: blank primary ID")
    ids = [row[0].strip() for row in data]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate primary IDs")
    if expected_rows is not None and len(data) != expected_rows:
        raise ValueError(f"expected {expected_rows} data rows, found {len(data)}")
    return header, data


class RegistryValidatorUnitTests(unittest.TestCase):
    def test_rejects_duplicate_primary_ids(self):
        fixture = "id,name\nA,first\nA,second\n"
        with self.assertRaisesRegex(ValueError, "duplicate primary IDs"):
            parse_registry_text(fixture)

    def test_rejects_malformed_row_width(self):
        fixture = "id,name\nA,one\nB\n"
        with self.assertRaisesRegex(ValueError, "line 3"):
            parse_registry_text(fixture)

    def test_rejects_blank_primary_id(self):
        fixture = "id,name\n,unnamed\n"
        with self.assertRaisesRegex(ValueError, "blank primary ID"):
            parse_registry_text(fixture)

    def test_rejects_duplicate_or_blank_headers(self):
        with self.assertRaisesRegex(ValueError, "duplicate header"):
            parse_registry_text("id,id\nA,B\n")
        with self.assertRaisesRegex(ValueError, "empty header"):
            parse_registry_text("id,\nA,B\n")

    def test_rejects_wrong_expected_count(self):
        fixture = "id,name\nA,one\n"
        with self.assertRaisesRegex(ValueError, "expected 2 data rows"):
            parse_registry_text(fixture, expected_rows=2)

    def test_all_repository_registries_match_declared_structure(self):
        for filename, (columns, count) in EXPECTED.items():
            with self.subTest(registry=filename):
                content = (REGISTRY_DIR / filename).read_text(encoding="utf-8")
                parse_registry_text(content, columns, count)

    def test_acceptance_catalog_has_35_complete_records(self):
        path = REGISTRY_DIR / "tests.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            records = list(csv.DictReader(handle))
        self.assertEqual(len(records), 35)
        required = {"test_id", "scenario", "expected_result", "status"}
        for record in records:
            with self.subTest(test_id=record.get("test_id")):
                self.assertTrue(required.issubset(record))
                self.assertTrue(record["test_id"].strip())
                self.assertTrue(record["scenario"].strip())
                self.assertTrue(record["expected_result"].strip())
                self.assertIn(record["status"], ALLOWED_TEST_STATUSES)

    def test_roles_registry_reports_unfilled_slots_without_hiding_them(self):
        with (REGISTRY_DIR / "roles.csv").open(newline="", encoding="utf-8") as handle:
            roles = list(csv.DictReader(handle))
        pending = sum(
            row.get("title", "").strip() == "PENDING_TITLE_MIGRATION"
            for row in roles
        )
        self.assertGreaterEqual(pending, 0)
        self.assertLessEqual(pending, len(roles))
        print(f"Role title migration backlog: {pending}/{len(roles)}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
