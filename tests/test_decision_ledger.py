"""Tests for the reference decision event ledger validator."""
import csv, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_decision_ledger import FIELDS,ZERO_HASH,canonical_json,event_digest,sha256_text,validate_ledger

def make_event(event_id="EV-1",decision="DEC-1",sequence=1,event_type="PROPOSAL_RECORDED",actor="agent-1",actor_type="AGENT",payload=None,previous=ZERO_HASH):
    payload={"proposal":"recommendation"} if payload is None else payload
    row={"event_id":event_id,"decision_id":decision,"sequence":str(sequence),"event_type":event_type,"recorded_at_utc":"2026-12-04T05:00:00Z","actor_id":actor,"actor_type":actor_type,"payload_json":canonical_json(payload),"payload_sha256":sha256_text(canonical_json(payload)),"previous_event_sha256":previous,"event_sha256":"","approval_ref":"","evidence_refs":"EV-SOURCE-1"}
    row["event_sha256"]=event_digest(row)
    return row

def write_rows(path,rows):
    with path.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.DictWriter(handle,fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)

class DecisionLedgerTests(unittest.TestCase):
    def test_empty_header_only_ledger_is_valid(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[]); self.assertTrue(validate_ledger(p)["valid"])
    def test_valid_single_event_chain(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[make_event()]); self.assertTrue(validate_ledger(p)["valid"])
    def test_valid_two_event_chain(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; a=make_event(); b=make_event("EV-2",sequence=2,event_type="HUMAN_DISPOSITION",actor="human-1",actor_type="HUMAN",previous=a["event_sha256"]); write_rows(p,[a,b]); self.assertTrue(validate_ledger(p)["valid"])
    def test_payload_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; a=make_event(); a["payload_json"]='{"proposal":"changed"}'; write_rows(p,[a]); self.assertFalse(validate_ledger(p)["valid"])
    def test_event_hash_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; a=make_event(); a["event_sha256"]="f"*64; write_rows(p,[a]); self.assertFalse(validate_ledger(p)["valid"])
    def test_broken_previous_hash_is_detected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[make_event(previous="a"*64)]); self.assertFalse(validate_ledger(p)["valid"])
    def test_non_human_cannot_record_disposition(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[make_event(event_type="HUMAN_DISPOSITION")]); self.assertFalse(validate_ledger(p)["valid"])
    def test_duplicate_event_id_is_detected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[make_event(),make_event("EV-1",decision="DEC-2")]); self.assertFalse(validate_ledger(p)["valid"])
    def test_sequence_must_be_contiguous(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write_rows(p,[make_event(sequence=2)]); self.assertFalse(validate_ledger(p)["valid"])
    def test_event_after_close_is_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"
            first=make_event()
            close=make_event("EV-2",sequence=2,event_type="DECISION_CLOSED",previous=first["event_sha256"])
            later=make_event("EV-3",sequence=3,event_type="EVIDENCE_ATTACHED",previous=close["event_sha256"])
            write_rows(p,[first,close,later])
            self.assertFalse(validate_ledger(p)["valid"])
    def test_payload_must_be_json_object(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"
            write_rows(p,[make_event(payload=["not","an","object"])])
            self.assertFalse(validate_ledger(p)["valid"])
    def test_timestamp_must_be_explicit_utc(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; a=make_event(); a["recorded_at_utc"]="2026-12-04T05:00:00"; a["event_sha256"]=event_digest(a); write_rows(p,[a]); self.assertFalse(validate_ledger(p)["valid"])

if __name__=="__main__":
    unittest.main(verbosity=2)
