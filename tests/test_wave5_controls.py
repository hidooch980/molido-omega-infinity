import hashlib, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from emergency_stop_reference import StopDirective, StopState, evaluate_stop
from policy_version_reference import evaluate_policy_pin
from circuit_breaker_reference import evaluate_circuit
class EmergencyStopTests(unittest.TestCase):
    def call(self, ds): return evaluate_stop(ds, tenant_id="t1", principal_id="p1", agent_id="a1", tool_id="tool1", operation_id="op1")
    def test_no_directive_allows(self): self.assertTrue(self.call([])["allowed"])
    def test_global_stop_dominates(self): self.assertEqual(self.call([StopDirective("GLOBAL","*",StopState.STOPPED,"g"),StopDirective("TOOL","tool1",StopState.RUNNING,"r")])["state"],"STOPPED")
    def test_tenant_pause_blocks(self): self.assertFalse(self.call([StopDirective("TENANT","t1",StopState.PAUSED,"p")])["allowed"])
    def test_agent_stop_blocks(self): self.assertFalse(self.call([StopDirective("AGENT","a1",StopState.STOPPED,"s")])["allowed"])
    def test_nonmatching_scope_ignored(self): self.assertTrue(self.call([StopDirective("AGENT","a2",StopState.STOPPED,"s")])["allowed"])
    def test_wildcard_non_global_rejected(self): self.assertFalse(self.call([StopDirective("TOOL","*",StopState.STOPPED,"s")])["allowed"])
    def test_duplicate_directive_id_rejected(self):
        d=StopDirective("TOOL","tool1",StopState.STOPPED,"x"); self.assertEqual(self.call([d,d])["reason"],"MALFORMED_OR_DUPLICATE_DIRECTIVE")
    def test_invalid_directive_type_fails_closed(self): self.assertFalse(self.call([{"scope":"GLOBAL"}])["allowed"])
    def test_stop_not_overridden_by_running(self):
        ds=[StopDirective("OPERATION","op1",StopState.STOPPED,"s"),StopDirective("OPERATION","op1",StopState.RUNNING,"r")]; self.assertFalse(self.call(ds)["allowed"])
class PolicyPinTests(unittest.TestCase):
    def test_exact_version_and_digest_pass(self):
        b=b"policy-v1"; self.assertTrue(evaluate_policy_pin(artifact=b,actual_version="1.2.0",expected_version="1.2.0",trusted_sha256=hashlib.sha256(b).hexdigest())["valid"])
    def test_version_mismatch_fails(self): self.assertIn("VERSION_MISMATCH",evaluate_policy_pin(artifact=b"x",actual_version="1",expected_version="2",trusted_sha256=hashlib.sha256(b"x").hexdigest())["errors"])
    def test_digest_mismatch_fails(self): self.assertIn("DIGEST_MISMATCH",evaluate_policy_pin(artifact=b"x",actual_version="1",expected_version="1",trusted_sha256="0"*64)["errors"])
    def test_bad_trusted_digest_fails(self): self.assertFalse(evaluate_policy_pin(artifact=b"x",actual_version="1",expected_version="1",trusted_sha256="bad")["valid"])
    def test_downgrade_fails(self): self.assertIn("VERSION_DOWNGRADE",evaluate_policy_pin(artifact=b"x",actual_version="1.0",expected_version="1.0",minimum_version="2.0",trusted_sha256=hashlib.sha256(b"x").hexdigest())["errors"])
    def test_non_bytes_fails(self): self.assertFalse(evaluate_policy_pin(artifact="x",actual_version="1",expected_version="1",trusted_sha256="0"*64)["valid"])
class CircuitBreakerTests(unittest.TestCase):
    def test_below_threshold_closed(self): self.assertEqual(evaluate_circuit(recent_outcomes=[True,False,True],failure_threshold=2)["state"],"CLOSED")
    def test_threshold_opens(self): self.assertEqual(evaluate_circuit(recent_outcomes=[False,False],failure_threshold=2)["state"],"OPEN")
    def test_half_open_probe_explicit(self): self.assertEqual(evaluate_circuit(recent_outcomes=[False,False],failure_threshold=2,half_open_probe_allowed=True)["state"],"HALF_OPEN")
    def test_invalid_empty_window_fails_closed(self): self.assertFalse(evaluate_circuit(recent_outcomes=[],failure_threshold=2)["allow_request"])
    def test_bool_threshold_rejected(self): self.assertFalse(evaluate_circuit(recent_outcomes=[True],failure_threshold=True)["allow_request"])
    def test_non_boolean_outcome_rejected(self): self.assertFalse(evaluate_circuit(recent_outcomes=[1],failure_threshold=1)["allow_request"])
if __name__ == "__main__": unittest.main()
