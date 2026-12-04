import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_anchor_reference import verify_external_anchor


class AuditAnchorTests(unittest.TestCase):
    def test_matching_external_anchor(self):
        evidence = b"synthetic audit checkpoint"
        result = verify_external_anchor(evidence, hashlib.sha256(evidence).hexdigest())
        self.assertTrue(result.valid)
        self.assertEqual(result.code, "ANCHOR_MATCH_REFERENCE_ONLY")

    def test_tampered_evidence_detected(self):
        result = verify_external_anchor(b"tampered", hashlib.sha256(b"original").hexdigest())
        self.assertEqual(result.code, "ANCHOR_MISMATCH")

    def test_malformed_anchor_rejected(self):
        self.assertEqual(verify_external_anchor(b"evidence", "sha256:bad").code,
                         "INVALID_TRUSTED_ANCHOR")

    def test_wrong_evidence_type_rejected(self):
        self.assertEqual(verify_external_anchor("evidence", "0" * 64).code,
                         "INVALID_EVIDENCE_TYPE")


if __name__ == "__main__":
    unittest.main()
