"""Executable acceptance harness for registry scenarios T-01 through T-05."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_registries import EXPECTED, load_registry
from registry_rules import (
    parse_csv_text,
    validate_dependency_refs,
    validate_required_columns,
    validate_single_accountable,
    validate_unique_ids,
)


class RegistryAcceptanceCases(unittest.TestCase):
    def test_T01_all_registry_counts_and_ids_load(self):
        for filename, (_, expected_count) in EXPECTED.items():
            with self.subTest(registry=filename):
                _, rows = load_registry(filename)
                self.assertEqual(len(rows), expected_count)

    def test_T02_duplicate_primary_id_fixture_is_rejected(self):
        header, rows = parse_csv_text("id,name\nA,first\nA,second\n")
        self.assertEqual(header, ["id", "name"])
        with self.assertRaisesRegex(ValueError, "duplicate primary IDs"):
            validate_unique_ids(rows)

    def test_T03_missing_required_column_is_named_in_error(self):
        header, _ = parse_csv_text("id,name\nA,one\n")
        with self.assertRaisesRegex(ValueError, "missing required columns: owner"):
            validate_required_columns(header, ["id", "name", "owner"])

    def test_T04_undeclared_dependency_is_rejected(self):
        fixture = [
            {"record_id": "MOL-001", "dependencies": "MOL-002;MOL-999"},
        ]
        with self.assertRaisesRegex(ValueError, "MOL-999"):
            validate_dependency_refs(fixture, {"MOL-001", "MOL-002"})

    def test_T05_multiple_accountable_owners_are_rejected(self):
        fixture = {"deliverable-A": ["R", "A", "A"], "deliverable-B": ["R", "A"]}
        with self.assertRaisesRegex(ValueError, "deliverable-A has 2 accountable owners"):
            validate_single_accountable(fixture)


if __name__ == "__main__":
    unittest.main(verbosity=2)
