import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_responsibility_assignments import validate_assignments

class ResponsibilityAssignmentTests(unittest.TestCase):
    def test_assignment_metrics_count_real_populated_fields(self):
        from validate_responsibility_assignments import assignment_metrics
        rows = [
            {"accountable_role_id": "MOL-001", "responsible_role_ids": "", "consulted_role_ids": "", "informed_role_ids": ""},
            {"accountable_role_id": "", "responsible_role_ids": "MOL-002;MOL-003", "consulted_role_ids": "", "informed_role_ids": ""},
            {"accountable_role_id": "", "responsible_role_ids": "", "consulted_role_ids": "", "informed_role_ids": ""},
        ]
        self.assertEqual(assignment_metrics(rows), {"assigned_rows": 2, "assigned_role_slots": 2})

    def test_repository_register_has_full_coverage_and_no_fake_assignments(self):
        self.assertEqual(validate_assignments(), [])

if __name__ == "__main__":
    unittest.main()
