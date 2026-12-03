"""Executable structural and backlog-audit tests for Molido registries."""
import csv
import io
import unittest
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_registries import EXPECTED, EXPECTED_HEADERS, REGISTRY_DIR, build_report, load_registry


def parse_registry_text(content, expected_columns=None, expected_rows=None):
    rows = list(csv.reader(io.StringIO(content, newline="")))
    if not rows:
        raise ValueError("CSV is empty")
    header = rows[0]
    if not header or any(not item.strip() for item in header):
        raise ValueError("CSV has an empty header name")
    if len(header) != len(set(header)):
        raise ValueError("CSV has duplicate header names")
    if expected_columns is not None and len(header) != expected_columns:
        raise ValueError(f"expected {expected_columns} columns, found {len(header)}")
    data = rows[1:]
    for line_number, row in enumerate(data, start=2):
        if len(row) != len(header):
            raise ValueError(f"line {line_number}: expected {len(header)} columns, found {len(row)}")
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
        with self.assertRaisesRegex(ValueError, "duplicate primary IDs"):
            parse_registry_text("id,name\nA,first\nA,second\n")

    def test_rejects_malformed_row_width(self):
        with self.assertRaisesRegex(ValueError, "line 3"):
            parse_registry_text("id,name\nA,one\nB\n")

    def test_rejects_blank_primary_id(self):
        with self.assertRaisesRegex(ValueError, "blank primary ID"):
            parse_registry_text("id,name\n,unnamed\n")

    def test_rejects_duplicate_or_blank_headers(self):
        with self.assertRaisesRegex(ValueError, "duplicate header"):
            parse_registry_text("id,id\nA,B\n")
        with self.assertRaisesRegex(ValueError, "empty header"):
            parse_registry_text("id,\nA,B\n")

    def test_rejects_wrong_expected_count(self):
        with self.assertRaisesRegex(ValueError, "expected 2 data rows"):
            parse_registry_text("id,name\nA,one\n", expected_rows=2)

    def test_all_repository_registries_match_declared_structure(self):
        for filename, (columns, count) in EXPECTED.items():
            with self.subTest(registry=filename):
                header, rows = parse_registry_text(
                    (REGISTRY_DIR / filename).read_text(encoding="utf-8"),
                    columns, count
                )
                self.assertEqual(len(header), columns)
                self.assertEqual(len(rows), count)

    def test_exact_header_names_and_order_match_each_registry_schema(self):
        for filename, expected_headers in EXPECTED_HEADERS.items():
            with self.subTest(registry=filename):
                headers, _ = load_registry(filename)
                self.assertEqual(tuple(headers), expected_headers)

    def test_role_catalogue_has_20_areas_and_25_slots_each(self):
        _, roles = load_registry("roles.csv")
        areas = Counter(row["command_area"] for row in roles)
        self.assertEqual(len(areas), 20)
        self.assertEqual(set(areas.values()), {25})
        for area in areas:
            slots = sorted(int(row["slot"]) for row in roles if row["command_area"] == area)
            self.assertEqual(slots, list(range(1, 26)))

    def test_role_backlog_is_visible_not_misreported_as_complete(self):
        _, roles = load_registry("roles.csv")
        pending = sum(row["title"] == "PENDING_TITLE_MIGRATION" for row in roles)
        proposed = sum(row["status"] == "PROPOSED_DRAFT_UNAPPROVED" for row in roles)
        missing_owners = sum(not row["owner"].strip() for row in roles)
        self.assertEqual(pending, 0)
        named = sum(row["status"] == "NAMED_DRAFT_ID_RECONCILIATION_PENDING" for row in roles)
        self.assertEqual(proposed, 493)
        self.assertEqual(named, 7)
        self.assertEqual(len({row["title"] for row in roles}), 500)
        self.assertEqual(missing_owners, 500)

    def test_motor_catalogue_distinguishes_slots_from_concepts(self):
        _, motors = load_registry("motors.csv")
        counts = Counter(row["status"] for row in motors)
        self.assertEqual(len(motors), 148)
        self.assertEqual(counts["SLOT_UNSPECIFIED"], 128)
        self.assertEqual(counts["SPECIFICATION_DRAFT_UNAPPROVED"], 20)
        draft_specs = [row for row in motors if row["status"] == "SPECIFICATION_DRAFT_UNAPPROVED"]
        for row in draft_specs:
            for field in ("mandate", "inputs", "outputs", "permissions", "dependencies", "kpi", "cost_model", "rollback"):
                self.assertTrue(row[field].strip(), f"{row['motor_id']} missing {field}")
            self.assertFalse(row["owner"].strip())
            self.assertFalse(row["test_id"].strip())

    def test_acceptance_statuses_match_evidence_backed_registry_cases(self):
        _, tests = load_registry("tests.csv")
        self.assertEqual(len(tests), 35)
        statuses = Counter(row["status"] for row in tests)
        self.assertEqual(statuses["PASS"], 5)
        self.assertEqual(statuses["NOT_RUN"], 30)
        passed = {row["test_id"]: row for row in tests if row["status"] == "PASS"}
        self.assertEqual(set(passed), {"T-01", "T-02", "T-03", "T-04", "T-05"})
        for record in passed.values():
            self.assertIn("actions/runs/47197365631", record["evidence_ref"])

    def test_audit_report_preserves_unresolved_references(self):
        report = build_report()
        self.assertEqual(report["integrity"], "PASS")
        self.assertEqual(report["roles"]["pending_titles"], 0)
        self.assertEqual(report["roles"]["proposed_titles_pending_approval"], 493)
        self.assertEqual(report["ownership_backlog_by_registry"]["roles.csv"], 500)
        self.assertEqual(report["ownership_backlog_by_registry"]["commands.csv"], 8)
        self.assertEqual(report["ownership_backlog_by_registry"]["governance.csv"], 32)
        self.assertEqual(report["ownership_backlog_total"], 797)
        self.assertEqual(report["unresolved_test_reference_counts"]["councils.csv"], 47)
        self.assertEqual(report["unresolved_test_reference_counts"]["labs.csv"], 27)
        self.assertEqual(report["acceptance_tests"]["total"], 35)
        self.assertFalse(report["acceptance_tests"]["all_not_run"])
        self.assertEqual(report["acceptance_tests"]["status_counts"]["PASS"], 5)
        self.assertEqual(report["acceptance_tests"]["status_counts"]["NOT_RUN"], 30)
        self.assertIsInstance(report["unresolved_test_references"], list)
        self.assertTrue(
            any(item["test_id"] == "X-02" for item in report["unresolved_test_references"]),
            "Known X-02 references must remain visible until reconciled",
        )

    def test_all_primary_ids_are_unique_and_nonempty(self):
        for filename in EXPECTED:
            _, rows = load_registry(filename)
            primary = next(iter(rows[0]))
            values = [row[primary].strip() for row in rows]
            self.assertTrue(all(values), filename)
            self.assertEqual(len(values), len(set(values)), filename)


if __name__ == "__main__":
    unittest.main(verbosity=2)
