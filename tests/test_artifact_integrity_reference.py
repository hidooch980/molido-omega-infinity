import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from artifact_integrity_reference import verify_artifact_digest


class ArtifactIntegrityTests(unittest.TestCase):
    def test_expected_digest_matches(self):
        data = b"synthetic update artifact"
        result = verify_artifact_digest(data, hashlib.sha256(data).hexdigest())
        self.assertTrue(result.valid)
        self.assertEqual(result.code, "DIGEST_MATCH_REFERENCE_ONLY")

    def test_modified_artifact_fails(self):
        expected = hashlib.sha256(b"original").hexdigest()
        result = verify_artifact_digest(b"modified", expected)
        self.assertFalse(result.valid)
        self.assertEqual(result.code, "DIGEST_MISMATCH")

    def test_malformed_digest_fails_closed(self):
        result = verify_artifact_digest(b"data", "sha256:abc")
        self.assertFalse(result.valid)
        self.assertEqual(result.code, "INVALID_EXPECTED_DIGEST")

    def test_uppercase_digest_rejected_as_noncanonical(self):
        data = b"data"
        result = verify_artifact_digest(data, hashlib.sha256(data).hexdigest().upper())
        self.assertFalse(result.valid)

    def test_non_bytes_artifact_rejected(self):
        result = verify_artifact_digest("data", hashlib.sha256(b"data").hexdigest())
        self.assertFalse(result.valid)
        self.assertEqual(result.code, "INVALID_ARTIFACT_TYPE")


if __name__ == "__main__":
    unittest.main()
