import sys, unittest
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from approval_policy import ActionRequest, Approval, action_digest
from decision_execution_gateway import evaluate_gateway
NOW=datetime(2026,12,4,12,0,tzinfo=timezone.utc)

def bundle(risk="L3"):
    req=ActionRequest("ACT-1","agent-1",risk,"propose_change","repo:demo",
        {"change":"synthetic"},"v1","mock-tool")
    digest=action_digest(req)
    auth=[
      {"actor_id":"owner","role_id":"R-OWNER","approval_role":"owner_approver","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"},
      {"actor_id":"security","role_id":"R-SEC","approval_role":"security_approver","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"false"},
      {"actor_id":"reviewer","role_id":"R-REV","approval_role":"","authority_scope":"decision:DEC-1","authority_status":"APPROVED","verified_human":"true","independent_reviewer":"true"}]
    roles=[{"role_id":x,"status":"APPROVED"} for x in ("R-OWNER","R-SEC","R-REV")]
    approvals=[Approval("APR-1","owner","owner_approver",True,digest,"2026-12-04T13:00:00Z")]
    conflicts=[{"decision_id":"DEC-1","approver_id":"owner","reviewer_id":"reviewer","status":"CLEARED","evidence_ref":"SYNTH-EVID-1","reviewed_at_utc":"2026-12-04T11:00:00Z"}]
    return [req,approvals,auth,roles,conflicts]

class GatewayTests(unittest.TestCase):
    def run_gate(self,b=None,**kw):
        b=b or bundle()
        return evaluate_gateway(b[0],decision_id="DEC-1",approvals=b[1],authority_rows=b[2],
            role_rows=b[3],conflict_clearances=b[4],now=NOW,**kw)
    def test_valid_l3_is_reference_only(self):
        r=self.run_gate(); self.assertTrue(r.allowed_for_reference)
        self.assertEqual(r.code,"AUTHORIZED_REFERENCE_ONLY")
        self.assertIn("not an execution permit",r.limitations[0])
    def test_missing_approval_denied(self):
        b=bundle(); b[1].clear(); self.assertFalse(self.run_gate(b).allowed_for_reference)
    def test_action_mutation_denied(self):
        b=bundle(); b[0]=ActionRequest("ACT-1","agent-1","L3","different","repo:demo",{"change":"synthetic"},"v1","mock-tool")
        self.assertFalse(self.run_gate(b).allowed_for_reference)
    def test_missing_authority_denied(self):
        b=bundle(); b[2].clear(); self.assertFalse(self.run_gate(b).allowed_for_reference)
    def test_conflict_denied(self):
        b=bundle(); b[4][0]["status"]="CONFLICT"; self.assertFalse(self.run_gate(b).allowed_for_reference)
    def test_system_stop_denied(self):
        self.assertEqual(self.run_gate(kill_switches={"system"}).code,"EMERGENCY_STOP")
    def test_agent_stop_denied(self):
        self.assertEqual(self.run_gate(kill_switches={"agent:agent-1"}).code,"EMERGENCY_STOP")
    def test_tool_stop_denied(self):
        self.assertEqual(self.run_gate(kill_switches={"tool:mock-tool"}).code,"EMERGENCY_STOP")
    def test_tool_allowlist_denied(self):
        self.assertEqual(self.run_gate(allowed_tools={"agent-1":{"other"}}).code,"TOOL_NOT_ALLOWED")
    def test_l4_dual_approval(self):
        b=bundle("L4"); d=b[1][0].action_digest
        b[1].append(Approval("APR-2","security","security_approver",True,d,"2026-12-04T13:00:00Z"))
        b[4].append({"decision_id":"DEC-1","approver_id":"security","reviewer_id":"reviewer","status":"CLEARED","evidence_ref":"SYNTH-EVID-2","reviewed_at_utc":"2026-12-04T11:00:00Z"})
        self.assertTrue(self.run_gate(b).allowed_for_reference)
    def test_l4_missing_second_approver_denied(self):
        self.assertFalse(self.run_gate(bundle("L4")).allowed_for_reference)
    def test_naive_clock_denied(self):
        b=bundle(); r=evaluate_gateway(b[0],decision_id="DEC-1",approvals=b[1],authority_rows=b[2],role_rows=b[3],conflict_clearances=b[4],now=datetime(2026,12,4,12))
        self.assertFalse(r.allowed_for_reference); self.assertEqual(r.code,"INVALID_CLOCK")
if __name__=="__main__": unittest.main()
