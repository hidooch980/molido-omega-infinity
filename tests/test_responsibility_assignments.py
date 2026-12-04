import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_responsibility_assignments import validate_assignments

class ResponsibilityAssignmentTests(unittest.TestCase):
    def test_repository_register_has_full_coverage_and_no_fake_assignments(self):
        self.assertEqual(validate_assignments(), [])

if __name__ == "__main__":
    unittest.main()
