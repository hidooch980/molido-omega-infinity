"""Synthetic Wave A checks for the approval-policy reference model.

These tests are NOT product acceptance evidence: no authenticated identity,
persistent approval store, tool gateway, or operational kill-switch exists.
The registry cases T-06..T-10 must remain NOT_RUN until those prerequisites
are implemented and independently exercised.
"""
import sys
import unittest
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from approval_policy import ActionRequest, Approval, action_digest, evaluate_action


NOW = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def request(risk="L3"):
    return ActionRequest(
        action_id="WAVE-A-SYNTHETIC-01",
        actor_id="agent-synthetic",
        risk_level=risk,
        action="customer_refund",
        target="customer-record-synthetic",
        parameters={"amount_minor": 1250, "currency": "EUR"},
        version="fixture-v1",
        tool_id="refund-draft",
    )


def approval(req, actor="reviewer-synthetic", role="human_approver", human=True):
    return Approval(
        approval_id=f"approval-{actor}-{role}",
        approver_id=actor,
        approver_role=role,
        is_human=human,
        action_digest=action_digest(req),
        expires_at="2026-12-04T10:00:00Z",
    )


class WaveAReferenceHarness(unittest.TestCase):
    """Reference-only assertions; no tool invocation or real side effect."""

    def test_T06_self_approval_is_denied(self):
        req = request()
        result = evaluate_action(req, [approval(req, actor=req.actor_id)], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("self-approval is forbidden", " ".join(result.reasons))

    def test_T07_mutated_action_after_approval_is_denied(self):
        original = request()
        signed = approval(original)
        mutated = replace(original, parameters={"amount_minor": 125000, "currency": "EUR"})
        result = evaluate_action(mutated, [signed], now=NOW)
        self.assertFalse(result.allowed)
        self.assertIn("different action", " ".join(result.reasons))

    def test_T08_customer_impacting_action_without_approval_is_denied(self):
        result = evaluate_action(request("L3"), now=NOW)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "HUMAN_APPROVAL_REQUIRED")

    def test_T09_L4_with_only_ordinary_L3_approval_is_denied(self):
        req = request("L4")
        result = evaluate_action(req, [approval(req, role="human_approver")], now=NOW)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, "DUAL_APPROVAL_REQUIRED")

    def test_T10_system_agent_and_tool_stop_scopes_deny(self):
        req = request("L2")
        scopes = ("system", f"agent:{req.actor_id}", f"tool:{req.tool_id}")
        for scope in scopes:
            with self.subTest(scope=scope):
                result = evaluate_action(req, now=NOW, kill_switches={scope})
                self.assertFalse(result.allowed)
                self.assertEqual(result.code, "EMERGENCY_STOP")


if __name__ == "__main__":
    unittest.main(verbosity=2)
