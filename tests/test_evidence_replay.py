import csv, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_decision_ledger import FIELDS, ZERO_HASH, canonical_json, event_digest, sha256_text
from audit_evidence_replay import audit_evidence_replay

def event(eid,seq,typ,approval="",refs="",prev=ZERO_HASH,decision="DEC-1",actor="system",actor_type="SYSTEM"):
    payload={"event":typ}
    row={"event_id":eid,"decision_id":decision,"sequence":str(seq),"event_type":typ,
      "recorded_at_utc":f"2026-12-04T05:0{seq}:00Z","actor_id":actor,"actor_type":actor_type,
      "payload_json":canonical_json(payload),"payload_sha256":sha256_text(canonical_json(payload)),
      "previous_event_sha256":prev,"event_sha256":"","approval_ref":approval,"evidence_refs":refs}
    row["event_sha256"]=event_digest(row)
    return row

def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)

class EvidenceReplayTests(unittest.TestCase):
    def audit(self,rows):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ledger.csv"; write(p,rows); return audit_evidence_replay(p)
    def chain(self,*specs):
        rows=[]; prev=ZERO_HASH
        for i,(typ,approval,refs) in enumerate(specs,1):
            row=event(f"EV-{i}",i,typ,approval,refs,prev,
                actor="human-1" if typ in {"APPROVAL_GRANTED","APPROVAL_REVOKED"} else "system",
                actor_type="HUMAN" if typ in {"APPROVAL_GRANTED","APPROVAL_REVOKED"} else "SYSTEM")
            rows.append(row); prev=row["event_sha256"]
        return rows
    def test_empty_ledger_valid(self): self.assertTrue(self.audit([])["valid"])
    def test_grant_then_single_consume_valid(self):
        r=self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_GRANTED","APR-1",""),("APPROVAL_CONSUMED","APR-1","")))
        self.assertTrue(r["valid"]); self.assertEqual(r["approval_consumptions"],1)
    def test_duplicate_grant_rejected(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_GRANTED","APR-1",""),("APPROVAL_GRANTED","APR-1","")))["valid"])
    def test_consume_without_grant_rejected(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_CONSUMED","APR-1","")))["valid"])
    def test_double_consume_rejected(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_GRANTED","APR-1",""),("APPROVAL_CONSUMED","APR-1",""),("APPROVAL_CONSUMED","APR-1","")))["valid"])
    def test_revoked_cannot_be_consumed(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_GRANTED","APR-1",""),("APPROVAL_REVOKED","APR-1",""),("APPROVAL_CONSUMED","APR-1","")))["valid"])
    def test_revocation_requires_prior_grant(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_REVOKED","APR-1","")))["valid"])
    def test_evidence_reference_must_exist(self):
        self.assertFalse(self.audit(self.chain(("PROPOSAL_RECORDED","",""),("EVIDENCE_ATTACHED","","MISSING")))["valid"])
    def test_evidence_must_be_prior(self):
        rows=self.chain(("PROPOSAL_RECORDED","","EV-2"),("EVIDENCE_ATTACHED","",""))
        self.assertFalse(self.audit(rows)["valid"])
    def test_evidence_must_be_same_decision(self):
        rows=self.chain(("PROPOSAL_RECORDED","",""))
        extra=event("EV-X",1,"PROPOSAL_RECORDED",decision="DEC-2")
        rows.append(extra)
        rows.append(event("EV-2",2,"EVIDENCE_ATTACHED",refs="EV-X",prev=rows[0]["event_sha256"]))
        self.assertFalse(self.audit(rows)["valid"])
    def test_approval_cross_decision_replay_rejected(self):
        rows=self.chain(("PROPOSAL_RECORDED","",""),("APPROVAL_GRANTED","APR-1",""))
        rows.append(event("EV-3",1,"PROPOSAL_RECORDED",decision="DEC-2"))
        rows.append(event("EV-4",2,"APPROVAL_CONSUMED","APR-1",prev=rows[2]["event_sha256"],decision="DEC-2"))
        self.assertFalse(self.audit(rows)["valid"])

if __name__=="__main__": unittest.main()
