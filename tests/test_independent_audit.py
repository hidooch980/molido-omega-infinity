import csv, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from independent_audit import audit_decisions
from validate_decision_ledger import FIELDS, ZERO_HASH, canonical_json, event_digest, sha256_text

class IndependentAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.ledger, self.authority, self.roles = (self.root / n for n in ("events.csv", "authority.csv", "roles.csv"))
        self.write(self.authority, ["actor_id","role_id","approval_role","authority_scope","authority_status","verified_human","independent_reviewer"], [])
        self.write(self.roles, ["role_id","status"], [{"role_id":"MOL-001","status":"APPROVED"}])
        self.rows = []
    def tearDown(self): self.temp.cleanup()
    def write(self, path, fields, rows):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    def add(self, kind, seq, actor="SYS", actor_type="SYSTEM", payload=None, evidence="E-1"):
        payload = payload or {}; row = {f:"" for f in FIELDS}
        row.update({"event_id":f"EV-{seq}","decision_id":"DEC-1","sequence":str(seq),"event_type":kind,
            "recorded_at_utc":f"2026-12-04T00:0{seq}:00Z","actor_id":actor,"actor_type":actor_type,
            "payload_json":canonical_json(payload),"payload_sha256":sha256_text(canonical_json(payload)),
            "previous_event_sha256":self.rows[-1]["event_sha256"] if self.rows else ZERO_HASH,
            "evidence_refs":evidence,"approval_ref":("APR-" + str(seq)) if kind in {"APPROVAL_GRANTED","APPROVAL_DENIED"} else ""})
        row["event_sha256"] = event_digest(row); self.rows.append(row)
    def audit(self):
        self.write(self.ledger, FIELDS, self.rows)
        return audit_decisions(self.ledger, self.authority, self.roles)
    def rules(self): return {f["rule_id"] for f in self.audit()["findings"]}
    def test_empty_ledger_is_not_claimed_independent(self):
        report=self.audit(); self.assertTrue(report["ledger_valid"]); self.assertEqual(report["event_count"],0)
        self.assertTrue(any("not genuinely independent" in x for x in report["limitations"]))
    def test_human_without_authority_record(self):
        self.add("HUMAN_DISPOSITION",1,actor="person-1",actor_type="HUMAN"); report=self.audit()
        self.assertIn("AUTH-002", {f["rule_id"] for f in report["findings"]}); self.assertFalse(report["valid"])
    def test_unverified_authority(self):
        self.write(self.authority,["actor_id","role_id","approval_role","authority_scope","authority_status","verified_human","independent_reviewer"],
            [{"actor_id":"person-1","role_id":"MOL-001","approval_role":"","authority_scope":"decision:DEC-1","authority_status":"PENDING","verified_human":"false","independent_reviewer":"false"}])
        self.add("HUMAN_DISPOSITION",1,actor="person-1",actor_type="HUMAN"); self.assertIn("AUTH-003",self.rules())
    def test_approval_role_must_match_registered_role(self):
        self.write(self.authority,["actor_id","role_id","approval_role","authority_scope","authority_status","verified_human","independent_reviewer"],
            [{"actor_id":"approver","role_id":"MOL-001","approval_role":"security_approver","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"}])
        self.add("APPROVAL_GRANTED",1,actor="approver",actor_type="HUMAN",payload={"approver_role":"owner_approver"})
        self.assertIn("AUTH-006",self.rules())
    def test_authority_scope_must_cover_decision(self):
        self.write(self.authority,["actor_id","role_id","approval_role","authority_scope","authority_status","verified_human","independent_reviewer"],
            [{"actor_id":"person-1","role_id":"MOL-001","approval_role":"","authority_scope":"decision:OTHER","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"}])
        self.add("HUMAN_DISPOSITION",1,actor="person-1",actor_type="HUMAN")
        self.assertIn("AUTH-005",self.rules())
    def test_approval_without_requester_fails_closed(self):
        self.add("APPROVAL_GRANTED",1,actor="approver",actor_type="HUMAN",payload={"approver_role":"owner_approver"})
        self.assertIn("APPROVAL-007",self.rules())
    def test_approval_digest_must_match_proposal(self):
        self.add("PROPOSAL_RECORDED",1,payload={"risk_level":"L3","action_digest":"a"*64})
        self.add("APPROVAL_GRANTED",2,actor="approver",actor_type="HUMAN",payload={"request_actor_id":"requester","approver_role":"owner_approver","action_digest":"b"*64})
        self.add("DECISION_CLOSED",3)
        self.assertIn("APPROVAL-005",self.rules())
    def test_valid_l4_decision_requires_two_verified_distinct_approvers(self):
        self.write(self.roles,["role_id","status"],[{"role_id":"MOL-001","status":"APPROVED"},{"role_id":"MOL-002","status":"APPROVED"}])
        self.write(self.authority,["actor_id","role_id","approval_role","authority_scope","authority_status","verified_human","independent_reviewer"],[
            {"actor_id":"owner","role_id":"MOL-001","approval_role":"owner_approver","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"},
            {"actor_id":"security","role_id":"MOL-002","approval_role":"security_approver","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"}])
        digest="a"*64
        self.add("PROPOSAL_RECORDED",1,payload={"risk_level":"L4","action_digest":digest})
        self.add("APPROVAL_GRANTED",2,actor="owner",actor_type="HUMAN",payload={"request_actor_id":"requester","approver_role":"owner_approver","action_digest":digest})
        self.add("APPROVAL_GRANTED",3,actor="security",actor_type="HUMAN",payload={"request_actor_id":"requester","approver_role":"security_approver","action_digest":digest})
        self.add("DECISION_CLOSED",4)
        report=self.audit()
        self.assertTrue(report["valid"], report["findings"])
    def test_self_approval(self):
        self.add("APPROVAL_GRANTED",1,actor="requester",actor_type="HUMAN",payload={"request_actor_id":"requester","approver_role":"owner_approver"})
        self.assertIn("APPROVAL-001",self.rules())
    def test_invalid_approver_role(self):
        self.add("APPROVAL_GRANTED",1,actor="approver",actor_type="HUMAN",payload={"request_actor_id":"requester","approver_role":"observer"})
        self.assertIn("APPROVAL-002",self.rules())
    def test_unresolved_dissent(self):
        self.add("DISSENT_RECORDED",1); self.assertIn("DISSENT-001",self.rules())
    def test_unresolved_oversight_stop(self):
        self.add("OVERSIGHT_STOP",1); self.assertIn("OVERSIGHT-001",self.rules())
    def test_missing_evidence(self):
        self.add("HUMAN_DISPOSITION",1,actor="person-1",actor_type="HUMAN",evidence="")
        self.assertIn("EVIDENCE-001",self.rules())
    def test_l4_close_requires_two_roles_and_people(self):
        self.add("PROPOSAL_RECORDED",1,payload={"risk_level":"L4"})
        self.add("APPROVAL_GRANTED",2,actor="person-1",actor_type="HUMAN",payload={"approver_role":"owner_approver"})
        self.add("DECISION_CLOSED",3); self.assertIn("APPROVAL-004",self.rules())
    def test_l3_close_without_grant(self):
        self.add("PROPOSAL_RECORDED",1,payload={"risk_level":"L3"})
        self.add("DECISION_CLOSED",2); self.assertIn("APPROVAL-003",self.rules())

if __name__ == "__main__": unittest.main()
