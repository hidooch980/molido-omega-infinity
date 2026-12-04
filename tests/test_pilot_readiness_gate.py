import unittest
from pilot_readiness_gate import CRITICAL_SCENARIOS, REQUIRED_GATES, evaluate_pilot_readiness
def complete_inputs():
    rows=[{"test_id":x,"status":"PASS","evidence_ref":"ci://"+x} for x in CRITICAL_SCENARIOS]
    evidence={"control_plane_ci":"SUCCESS","documentation_ci":"SUCCESS","tested_commit":"a"*40}
    governance={k:True for k in REQUIRED_GATES}
    governance.update(pilot_scope_approved=True,approver_is_independent=True)
    return rows,evidence,governance
class PilotReadinessTests(unittest.TestCase):
    def test_complete_evidence_allows_review_only(self):
        r,e,g=complete_inputs(); out=evaluate_pilot_readiness(r,e,g)
        self.assertTrue(out["eligible_for_pilot_review"]); self.assertFalse(out["pilot_activated"])
    def test_empty_inputs_block(self):
        out=evaluate_pilot_readiness([],{},{}); self.assertEqual(out["decision"],"BLOCKED")
    def test_each_critical_test_must_pass(self):
        for tid in CRITICAL_SCENARIOS:
            r,e,g=complete_inputs(); next(x for x in r if x["test_id"]==tid)["status"]="NOT_RUN"
            self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"],tid)
    def test_each_critical_test_needs_evidence(self):
        r,e,g=complete_inputs(); r[0]["evidence_ref"]=""
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_duplicate_test_id_blocks(self):
        r,e,g=complete_inputs(); r.append(dict(r[0]))
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_missing_critical_test_blocks(self):
        r,e,g=complete_inputs(); r.pop()
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_each_ci_workflow_must_succeed(self):
        for k in ("control_plane_ci","documentation_ci"):
            r,e,g=complete_inputs(); e[k]="FAILURE"
            self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_exact_commit_required(self):
        r,e,g=complete_inputs(); e["tested_commit"]=""
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_each_governance_gate_required(self):
        for k in REQUIRED_GATES:
            r,e,g=complete_inputs(); g[k]=False
            self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"],k)
    def test_explicit_scope_approval_required(self):
        r,e,g=complete_inputs(); g["pilot_scope_approved"]=False
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_independent_approver_required(self):
        r,e,g=complete_inputs(); g["approver_is_independent"]=False
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_malformed_row_blocks(self):
        r,e,g=complete_inputs(); r.append("invalid")
        self.assertFalse(evaluate_pilot_readiness(r,e,g)["eligible_for_pilot_review"])
    def test_input_registry_is_not_mutated(self):
        r,e,g=complete_inputs(); before=[dict(x) for x in r]
        evaluate_pilot_readiness(r,e,g); self.assertEqual(r,before)
    def test_result_never_activates_pilot(self):
        r,e,g=complete_inputs(); self.assertFalse(evaluate_pilot_readiness(r,e,g)["pilot_activated"])
if __name__=="__main__": unittest.main()
