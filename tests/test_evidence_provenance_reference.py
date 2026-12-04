import unittest
from evidence_provenance_reference import validate_evidence_record, sha256_hex
class EvidenceTests(unittest.TestCase):
 def record(self):
  return {"evidence_id":"EV-1","test_id":"T-06","commit_sha":"a"*40,"artifact_sha256":"b"*64,
          "captured_at":"2026-12-04T12:00:00Z","reviewer_id":"reviewer","submitter_id":"author","independent_review":True}
 def test_valid_record(self): self.assertTrue(validate_evidence_record(self.record())["valid"])
 def test_missing_field_blocks(self):
  r=self.record(); del r["artifact_sha256"]; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_wrong_test_binding_blocks(self): self.assertFalse(validate_evidence_record(self.record(),"T-07")["valid"])
 def test_bad_digest_blocks(self):
  r=self.record(); r["artifact_sha256"]="xyz"; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_bad_commit_blocks(self):
  r=self.record(); r["commit_sha"]="123"; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_non_utc_timestamp_blocks(self):
  r=self.record(); r["captured_at"]="2026-12-04T12:00:00+02:00"; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_naive_timestamp_blocks(self):
  r=self.record(); r["captured_at"]="2026-12-04T12:00:00"; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_independent_review_required(self):
  r=self.record(); r["independent_review"]=False; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_reviewer_must_differ(self):
  r=self.record(); r["submitter_id"]="reviewer"; self.assertFalse(validate_evidence_record(r)["valid"])
 def test_non_mapping_blocks(self): self.assertFalse(validate_evidence_record(None)["valid"])
 def test_digest_helper(self): self.assertEqual(len(sha256_hex(b"abc")),64)
if __name__=="__main__": unittest.main()
