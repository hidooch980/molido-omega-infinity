"""Unit tests for the reference-only approval policy evaluator."""
import sys
import unittest
from datetime import datetime, timezone
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from approval_policy import ActionRequest, Approval, action_digest, evaluate_action


NOW = datetime(2026, 12, 4, 8, 0, tzinfo=timezone.utc)


def request(risk="L3"):
    return ActionRequest(
        action_id="ACT-100",
        actor_id="agent-sales",
        risk_level=risk,
        action="issue_refund",
        target="order-synthetic-7",
        parameters={"amount_minor": 2500, "currency": "EUR"},
        version="request-v1",
        tool_id="refund-draft",
    )


def approval(req, approver="human-1", role="human_approver", expiry="2026-12-04T09:00:00Z", human=True):
    return Approval(
        approval_id=f"APR-{approver}",
        approver_id=approver,
        approver_role=role,
        is_human=human,
        action_digest=action_digest(req),
        expires_at=expiry,
    )


class ApprovalPolicyReferenceTests(unittest.TestCase):
    def test_L2_is_allowed_without_human_approval(self):
        result = evaluate_action(request("L2"), now=NOW)
        self.assertTrue(result.allowed)
        self.assertEqual(result.code, "APPROVAL_NOT_REQUIRED")

    def test_L3_is_denied_without_approval(self):
        result = evaluate_action(request("L3"), now=NOW)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "HUMAN_APPROVAL_REQUIRED")

    def test_L3_accepts_one_valid_distinct_human_approver(self):
        req = request("L3")
        result = evaluate_action(req, [approval(req)], now=NOW)
        self.assertTrue(result.allowed)
        self.assertEqual(result.code, "HUMAN_APPROVED")

    def test_self_approval_is_rejected(self):
        req = request("L3")
        result = evaluate_action(req, [approval(req, approver=req.actor_id)], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("self-approval is forbidden", " ".join(result.reasons))

    def test_parameter_change_invalidates_prior_approval(self):
        original = request("L3")
        signed = approval(original)
        changed = replace(original, parameters={"amount_minor": 25000, "currency": "EUR"})
        result = evaluate_action(changed, [signed], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("different action", " ".join(result.reasons))

    def test_expired_approval_is_rejected(self):
        req = request("L3")
        expired = approval(req, expiry="2026-12-04T07:59:59Z")
        result = evaluate_action(req, [expired], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("expired", " ".join(result.reasons))

    def test_L4_requires_two_distinct_humans_with_required_roles(self):
        req = request("L4")
        owner = approval(req, approver="owner-1", role="owner_approver")
        security = approval(req, approver="security-1", role="security_approver")
        result = evaluate_action(req, [owner, security], now=NOW)
        self.assertTrue(result.allowed)
        self.assertEqual(result.code, "DUAL_HUMAN_APPROVED")

    def test_L4_rejects_two_approvals_from_same_person(self):
        req = request("L4")
        first = approval(req, approver="human-1", role="owner_approver")
        second = replace(first, approval_id="APR-duplicate", approver_role="security_approver")
        result = evaluate_action(req, [first, second], now=NOW)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "DUAL_APPROVAL_REQUIRED")

    def test_emergency_stop_blocks_action_before_approval(self):
        req = request("L2")
        result = evaluate_action(req, now=NOW, kill_switches={"tool:refund-draft"})
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "EMERGENCY_STOP")

    def test_tool_capability_and_human_identity_are_enforced(self):
        req = request("L3")
        unauthorized = evaluate_action(
            req, [approval(req)], now=NOW,
            allowed_tools={"agent-sales": {"read-only-search"}},
        )
        self.assertFalse(unauthorized.allowed)
        self.assertEqual(unauthorized.code, "TOOL_NOT_ALLOWED")

        nonhuman = evaluate_action(req, [approval(req, approver="agent-a", human=False)], now=NOW)
        self.assertFalse(nonhuman.allowed)
        self.assertIn("not human", " ".join(nonhuman.reasons))

    def test_naive_expiry_and_naive_evaluation_clock_fail_closed(self):
        req = request("L3")
        bad_expiry = approval(req, expiry="2026-12-04T09:00:00")
        result = evaluate_action(req, [bad_expiry], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("no timezone", " ".join(result.reasons))

        invalid_clock = evaluate_action(req, [approval(req)], now=datetime(2026, 12, 4, 8, 0))
        self.assertFalse(invalid_clock.allowed)
        self.assertEqual(invalid_clock.code, "INVALID_CLOCK")


    def test_L4_rejects_reused_approval_record_id(self):
        req = request("L4")
        owner = approval(req, approver="owner-1", role="owner_approver")
        security = replace(approval(req, approver="security-1", role="security_approver"), approval_id=owner.approval_id)
        result = evaluate_action(req, [owner, security], now=NOW)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "DUAL_APPROVAL_REQUIRED")
        self.assertIn("duplicate approval record identity", " ".join(result.reasons))

    def test_target_tool_and_version_changes_invalidate_approval(self):
        original = request("L3")
        signed = approval(original)
        variants = [
            replace(original, target="order-synthetic-8"),
            replace(original, tool_id="refund-live"),
            replace(original, version="request-v2"),
        ]
        for changed in variants:
            with self.subTest(changed=changed):
                result = evaluate_action(changed, [signed], now=NOW)
                self.assertFalse(result.allowed)
                self.assertIn("different action", " ".join(result.reasons))

    def test_each_emergency_stop_scope_blocks_action(self):
        req = request("L2")
        for stop in ("system", f"agent:{req.actor_id}", f"tool:{req.tool_id}"):
            with self.subTest(stop=stop):
                result = evaluate_action(req, now=NOW, kill_switches={stop})
                self.assertFalse(result.allowed)
                self.assertEqual(result.code, "EMERGENCY_STOP")

    def test_invalid_risk_and_non_finite_parameters_fail_closed(self):
        invalid_risk = evaluate_action(replace(request("L3"), risk_level="L5"), now=NOW)
        self.assertFalse(invalid_risk.allowed)
        self.assertEqual(invalid_risk.code, "INVALID_RISK_LEVEL")
        non_finite = replace(request("L3"), parameters={"amount": float("nan")})
        invalid_payload = evaluate_action(non_finite, now=NOW)
        self.assertFalse(invalid_payload.allowed)
        self.assertEqual(invalid_payload.code, "INVALID_REQUEST")

if __name__ == "__main__":
    unittest.main(verbosity=2)
