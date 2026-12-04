"""Tests for the T-11..T-17 security evidence-plan validator."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_security_wave1_matrix import FIELDS, REQUIRED_IDS, validate_rows

BASE = [
    {"acceptance_id": sid, "threat": "threat", "required_control": "control",
     "negative_test": "negative fixture", "expected_result": "DENY",
     "evidence_required": "evidence", "status": "NOT_RUN"}
    for sid in sorted(REQUIRED_IDS)
]


class SecurityWaveOneMatrixTests(unittest.TestCase):
    def test_complete_matrix_passes_without_changing_acceptance_states(self):
        result = validate_rows(BASE, FIELDS)
        self.assertTrue(result["valid"], result["findings"])
        self.assertFalse(result["acceptance_states_changed"])
        self.assertEqual(result["row_count"], 7)

    def test_missing_scenario_fails(self):
        result = validate_rows(BASE[:-1], FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("missing required scenarios" in item for item in result["findings"]))

    def test_duplicate_scenario_fails(self):
        rows = BASE + [dict(BASE[0])]
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate acceptance_id" in item for item in result["findings"]))

    def test_unexpected_scenario_fails(self):
        rows = [dict(row) for row in BASE]
        rows[0]["acceptance_id"] = "T-99"
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("unexpected scenarios" in item for item in result["findings"]))

    def test_schema_order_is_enforced(self):
        result = validate_rows(BASE, list(reversed(FIELDS)))
        self.assertFalse(result["valid"])
        self.assertIn("schema mismatch: exact required columns and order are mandatory", result["findings"])

    def test_blank_evidence_requirement_fails(self):
        rows = [dict(row) for row in BASE]
        rows[0]["evidence_required"] = " "
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("evidence_required is required" in item for item in result["findings"]))

    def test_unsupported_expected_result_fails(self):
        rows = [dict(row) for row in BASE]
        rows[0]["expected_result"] = "PASS"
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("expected_result must be DENY or STOP" in item for item in result["findings"]))

    def test_planned_case_cannot_be_marked_pass(self):
        rows = [dict(row) for row in BASE]
        rows[0]["status"] = "PASS"
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("must remain NOT_RUN" in item for item in result["findings"]))

    def test_empty_matrix_fails(self):
        result = validate_rows([], FIELDS)
        self.assertFalse(result["valid"])
        self.assertEqual(result["row_count"], 0)

    def test_every_row_requires_all_fields(self):
        rows = [dict(row) for row in BASE]
        rows[0]["negative_test"] = ""
        result = validate_rows(rows, FIELDS)
        self.assertFalse(result["valid"])
        self.assertTrue(any("negative_test is required" in item for item in result["findings"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
