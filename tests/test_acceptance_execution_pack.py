import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_acceptance_execution_pack import validate_execution_pack, REQUIRED

class AcceptanceExecutionPackTests(unittest.TestCase):
    def write(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=REQUIRED)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def rows(self):
        path = ROOT / "registries/acceptance_execution_plan.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    def result(self, rows):
        return validate_execution_pack(self.write(rows), ROOT / "registries/tests.csv", ROOT)

    def test_repository_pack_valid(self):
        result = validate_execution_pack(ROOT / "registries/acceptance_execution_plan.csv",
                                         ROOT / "registries/tests.csv", ROOT)
        self.assertTrue(result["valid"], result["findings"])
        self.assertEqual(result["planned_cases"], 31)

    def test_missing_case_rejected(self):
        self.assertFalse(self.result(self.rows()[:-1])["valid"])

    def test_duplicate_case_rejected(self):
        rows = self.rows(); rows[-1]["test_id"] = rows[0]["test_id"]
        self.assertFalse(self.result(rows)["valid"])

    def test_unknown_case_rejected(self):
        rows = self.rows(); rows[-1]["test_id"] = "T-99"
        self.assertFalse(self.result(rows)["valid"])

    def test_empty_procedure_rejected(self):
        rows = self.rows(); rows[0]["execution_procedure"] = ""
        self.assertFalse(self.result(rows)["valid"])

    def test_status_cannot_be_promoted(self):
        rows = self.rows(); rows[0]["status"] = "PASS"
        self.assertFalse(self.result(rows)["valid"])

    def test_owner_cannot_be_fabricated(self):
        rows = self.rows(); rows[0]["owner"] = "invented-owner"
        self.assertFalse(self.result(rows)["valid"])

    def test_evidence_cannot_be_fabricated(self):
        rows = self.rows(); rows[0]["evidence_ref"] = "fake-evidence"
        self.assertFalse(self.result(rows)["valid"])

    def test_critical_requires_independent_review(self):
        rows = self.rows()
        critical = next(i for i, row in enumerate(rows) if row["test_id"] == "T-06")
        rows[critical]["independent_review"] = "NO"
        self.assertFalse(self.result(rows)["valid"])

    def test_bad_review_flag_rejected(self):
        rows = self.rows(); rows[0]["independent_review"] = "MAYBE"
        self.assertFalse(self.result(rows)["valid"])

    def test_short_csv_row_rejected(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "short.csv"
        path.write_text(",".join(REQUIRED) + "\nT-06,,,,,,,,\n", encoding="utf-8")
        self.assertFalse(validate_execution_pack(path, ROOT / "registries/tests.csv", ROOT)["valid"])

if __name__ == "__main__":
    unittest.main()
