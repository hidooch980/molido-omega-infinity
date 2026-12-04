import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import csv
import tempfile
import unittest
from pathlib import Path
from validate_security_traceability import validate_traceability, FIELDS

class TraceabilityTests(unittest.TestCase):
    def write(self, rows, header=FIELDS):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "matrix.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return path

    def rows(self):
        path = Path(__file__).resolve().parents[1] / "registries/security_control_traceability.csv"
        with path.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_repository_matrix_valid(self):
        path = Path(__file__).resolve().parents[1] / "registries/security_control_traceability.csv"
        self.assertTrue(validate_traceability(path)["valid"])

    def test_wrong_header_rejected(self):
        self.assertFalse(validate_traceability(self.write(self.rows(), ["bad"]))["valid"])

    def test_missing_row_rejected(self):
        self.assertFalse(validate_traceability(self.write(self.rows()[:-1]))["valid"])

    def test_duplicate_id_rejected(self):
        rows = self.rows(); rows[-1]["test_id"] = rows[0]["test_id"]
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_unknown_id_rejected(self):
        rows = self.rows(); rows[-1]["test_id"] = "T-99"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_mapping_drift_rejected(self):
        rows = self.rows(); rows[0]["control_module"] = "scripts/unrelated.py"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_acceptance_cannot_be_marked_pass(self):
        rows = self.rows(); rows[0]["acceptance_status"] = "PASS"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_evidence_reference_cannot_be_fabricated(self):
        rows = self.rows(); rows[0]["evidence_ref"] = "made-up-evidence"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_missing_module_rejected(self):
        rows = self.rows(); rows[0]["control_module"] = "scripts/missing.py"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_missing_test_file_rejected(self):
        rows = self.rows(); rows[0]["validation_test"] = "tests/missing.py"
        self.assertFalse(validate_traceability(self.write(rows))["valid"])

    def test_empty_matrix_rejected(self):
        self.assertFalse(validate_traceability(self.write([]))["valid"])

if __name__ == "__main__":
    unittest.main()
