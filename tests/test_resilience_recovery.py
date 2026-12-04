import csv, hashlib, json, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_decision_ledger import FIELDS, ZERO_HASH, canonical_json, event_digest, sha256_text
from resilience_recovery import audit_recovery

def make_row():
    payload=canonical_json({"proposal":"synthetic"})
    row={"event_id":"EV-1","decision_id":"DEC-1","sequence":"1","event_type":"PROPOSAL_RECORDED",
      "recorded_at_utc":"2026-12-04T05:00:00Z","actor_id":"agent-1","actor_type":"AGENT",
      "payload_json":payload,"payload_sha256":sha256_text(payload),"previous_event_sha256":ZERO_HASH,
      "event_sha256":"","approval_ref":"","evidence_refs":""}
    row["event_sha256"]=event_digest(row)
    return row

def write_ledger(path, rows):
    with path.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.DictWriter(handle,fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)

class ResilienceRecoveryTests(unittest.TestCase):
    def test_valid_empty_ledger_copy_validates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; write_ledger(p,[])
            self.assertTrue(audit_recovery(p)["valid"])
    def test_valid_event_ledger_copy_validates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; write_ledger(p,[make_row()])
            self.assertTrue(audit_recovery(p)["valid"])
    def test_missing_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(audit_recovery(Path(d)/"missing.csv")["valid"])
    def test_truncated_csv_row_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; write_ledger(p,[make_row()])
            with p.open("a",encoding="utf-8") as f: f.write('"broken')
            self.assertFalse(audit_recovery(p)["valid"])
    def test_payload_corruption_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; row=make_row(); row["payload_json"]='{"broken":'
            write_ledger(p,[row])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_event_digest_corruption_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; row=make_row(); row["event_sha256"]="0"*64
            write_ledger(p,[row])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_broken_chain_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; row=make_row(); row["previous_event_sha256"]="f"*64
            row["event_sha256"]=event_digest(row); write_ledger(p,[row])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_duplicate_event_id_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; a=make_row(); b=make_row()
            b["decision_id"]="DEC-2"; b["event_sha256"]=event_digest(b)
            write_ledger(p,[a,b])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_audit_does_not_modify_source_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; write_ledger(p,[make_row()])
            before=hashlib.sha256(p.read_bytes()).hexdigest()
            audit_recovery(p)
            after=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(before,after)

    def test_duplicate_sequence_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; first=make_row(); second=make_row()
            second["event_id"]="EV-2"; second["sequence"]="1"
            second["previous_event_sha256"]=first["event_sha256"]
            second["event_sha256"]=event_digest(second)
            write_ledger(p,[first,second])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_timestamp_moving_backwards_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; first=make_row(); second=make_row()
            second["event_id"]="EV-2"; second["sequence"]="2"
            second["event_type"]="EVIDENCE_ATTACHED"
            second["recorded_at_utc"]="2026-12-04T04:59:59Z"
            second["previous_event_sha256"]=first["event_sha256"]
            second["event_sha256"]=event_digest(second)
            write_ledger(p,[first,second])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_unknown_event_type_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; row=make_row(); row["event_type"]="UNRECOGNIZED_EVENT"
            row["event_sha256"]=event_digest(row); write_ledger(p,[row])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_non_utc_timestamp_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; row=make_row()
            row["recorded_at_utc"]="2026-12-04T08:30:00+03:30"
            row["event_sha256"]=event_digest(row); write_ledger(p,[row])
            self.assertFalse(audit_recovery(p)["valid"])
    def test_event_after_decision_closed_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.csv"; first=make_row()
            first["event_type"]="DECISION_CLOSED"; first["event_sha256"]=event_digest(first)
            second=make_row(); second["event_id"]="EV-2"; second["sequence"]="2"
            second["event_type"]="EVIDENCE_ATTACHED"
            second["previous_event_sha256"]=first["event_sha256"]
            second["event_sha256"]=event_digest(second)
            write_ledger(p,[first,second])
            self.assertFalse(audit_recovery(p)["valid"])

if __name__=="__main__": unittest.main(verbosity=2)
