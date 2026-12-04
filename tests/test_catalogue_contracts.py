import copy
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from validate_catalogue_contracts import validate_catalogue_contracts


class CatalogueContractTests(unittest.TestCase):
    def fixture(self):
        return {
            "motors.csv": [
                {"motor_id":"ENG-001","status":"SLOT_UNSPECIFIED","owner":"","inputs":"","outputs":"","kpi":"","cost_model":"","rollback":""},
                {"motor_id":"ENG-129","status":"SPECIFICATION_DRAFT_UNAPPROVED","owner":"","mandate":"m","inputs":"i","outputs":"o","permissions":"least","dependencies":"d","kpi":"k","cost_model":"c","rollback":"r"},
            ],
            "councils.csv":[{"council_id":"COU-001","status":"DRAFT_OVERLAP_REVIEW","owner":""}],
            "labs.csv":[{"lab_id":"LAB-001","status":"DRAFT_OVERLAP_REVIEW","owner":""},{"lab_id":"LAB-026","status":"RESERVED","owner":""}],
            "oversight.csv":[{"oversight_id":"OVS-001","status":"DESIGNED_NOT_ACTIVE"}],
            "commands.csv":[{"command_id":"CMD-001","status":"DESIGNED","accountable_owner":""}],
            "governance.csv":[{"layer_id":"GOV-001","status":"DESIGNED","policy_owner":""}],
        }

    def test_clean_draft_catalogues_pass(self):
        data = self.fixture()
        # The production inventory cardinality is checked by the full repo audit;
        # this unit fixture checks field-level contracts without inventing entries.
        self.assertEqual(validate_catalogue_contracts(data), [])

    def test_active_command_without_owner_is_rejected(self):
        data = self.fixture()
        data["commands.csv"][0]["status"] = "ACTIVE"
        self.assertTrue(any("active without accountable_owner" in e for e in validate_catalogue_contracts(data)))

    def test_unspecified_motor_cannot_claim_inputs(self):
        data = self.fixture()
        data["motors.csv"][0]["inputs"] = "live customer data"
        self.assertTrue(any("unspecified slot has populated inputs" in e for e in validate_catalogue_contracts(data)))

    def test_motor_draft_requires_rollback(self):
        data = self.fixture()
        data["motors.csv"][1]["rollback"] = ""
        self.assertTrue(any("draft missing rollback" in e for e in validate_catalogue_contracts(data)))

    def test_council_cannot_be_activated_by_status_edit_alone(self):
        data = self.fixture()
        data["councils.csv"][0]["status"] = "ACTIVE"
        self.assertTrue(any("unexpected status ACTIVE" in e for e in validate_catalogue_contracts(data)))

    def test_oversight_must_remain_inactive(self):
        data = self.fixture()
        data["oversight.csv"][0]["status"] = "ACTIVE"
        self.assertTrue(any("not DESIGNED_NOT_ACTIVE" in e for e in validate_catalogue_contracts(data)))


if __name__ == "__main__":
    unittest.main()
