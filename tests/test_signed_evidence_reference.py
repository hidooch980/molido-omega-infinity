import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import unittest
from signed_evidence_reference import sign_evidence_record, verify_signed_evidence, verify_evidence_batch

KEY = b"k" * 32
class SignedEvidenceTests(unittest.TestCase):
    def record(self):
        return {"evidence_id":"EV-1","test_id":"T-06","commit_sha":"a"*40,
                "artifact_sha256":"b"*64,"captured_at":"2026-12-04T12:00:00Z",
                "issuer_id":"ci-evidence","nonce":"nonce-00000000001"}

    def signed(self, **changes):
        item = self.record(); item.update(changes)
        return sign_evidence_record(item, KEY)

    def test_valid_signature(self):
        self.assertTrue(verify_signed_evidence(self.signed(), KEY, "T-06", "ci-evidence")["valid"])

    def test_payload_tampering_detected(self):
        item = self.signed(); item["test_id"] = "T-07"
        self.assertFalse(verify_signed_evidence(item, KEY)["valid"])

    def test_wrong_key_detected(self):
        self.assertFalse(verify_signed_evidence(self.signed(), b"x"*32)["valid"])

    def test_short_key_rejected_for_signing(self):
        with self.assertRaises(ValueError): sign_evidence_record(self.record(), b"short")

    def test_short_key_rejected_for_verification(self):
        self.assertFalse(verify_signed_evidence(self.signed(), b"short")["valid"])

    def test_scenario_binding(self):
        self.assertFalse(verify_signed_evidence(self.signed(), KEY, "T-07")["valid"])

    def test_issuer_binding(self):
        self.assertFalse(verify_signed_evidence(self.signed(), KEY, expected_issuer_id="other")["valid"])

    def test_signature_required(self):
        item = self.record()
        self.assertFalse(verify_signed_evidence(item, KEY)["valid"])

    def test_bad_signature_format(self):
        item = self.signed(); item["signature"] = "xyz"
        self.assertFalse(verify_signed_evidence(item, KEY)["valid"])

    def test_batch_valid(self):
        items = [self.signed(), sign_evidence_record({**self.record(), "evidence_id":"EV-2","nonce":"nonce-00000000002"}, KEY)]
        self.assertTrue(verify_evidence_batch(items, KEY)["valid"])

    def test_duplicate_nonce_rejected(self):
        one = self.signed()
        two = sign_evidence_record({**self.record(), "evidence_id":"EV-2"}, KEY)
        self.assertFalse(verify_evidence_batch([one, two], KEY)["valid"])

    def test_duplicate_id_rejected(self):
        one = self.signed()
        two = sign_evidence_record({**self.record(), "nonce":"nonce-00000000002"}, KEY)
        self.assertFalse(verify_evidence_batch([one, two], KEY)["valid"])

    def test_invalid_timestamp(self):
        self.assertFalse(verify_signed_evidence(self.signed(captured_at="not-time"), KEY)["valid"])

    def test_invalid_digest(self):
        self.assertFalse(verify_signed_evidence(self.signed(artifact_sha256="bad"), KEY)["valid"])

    def test_canonical_key_order(self):
        first = self.signed()
        reversed_record = dict(reversed(list(first.items())))
        self.assertTrue(verify_signed_evidence(reversed_record, KEY)["valid"])

    def test_signature_not_identity_claim(self):
        self.assertIn("HMAC proves possession", " ".join(verify_signed_evidence(self.signed(), KEY)["limitations"]))

    def test_non_string_timestamp_fails_closed(self):
        self.assertFalse(verify_signed_evidence(self.signed(captured_at=123), KEY)["valid"])

    def test_unhashable_batch_identifiers_fail_closed_without_crash(self):
        malformed = self.signed()
        malformed["evidence_id"] = ["not", "hashable"]
        malformed["nonce"] = {"not": "hashable"}
        self.assertFalse(verify_evidence_batch([malformed], KEY)["valid"])

if __name__ == "__main__":
    unittest.main()
