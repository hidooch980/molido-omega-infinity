import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from tool_broker_reference import CapabilityGrant, BrokerDecision, evaluate_capability


NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


def grant(**overrides):
    values = dict(grant_id="g-1", principal_id="user-1", tenant_id="tenant-a",
                  tool_id="crm.read", operation="read", resource_scope="customer-7",
                  expires_at="2027-01-01T00:00:00+00:00")
    values.update(overrides)
    return CapabilityGrant(**values)


class ToolBrokerTests(unittest.TestCase):
    def evaluate(self, **kwargs):
        base = dict(principal_id="user-1", tenant_id="tenant-a", tool_id="crm.read",
                    operation="read", resource_id="customer-7", grants=(grant(),),
                    registered_tools=frozenset({"crm.read"}), now=NOW)
        base.update(kwargs)
        return evaluate_capability(**base)

    def test_exact_grant_is_reference_only(self):
        self.assertEqual(self.evaluate().decision, BrokerDecision.ALLOW_REFERENCE_ONLY)

    def test_wrong_tenant_denied(self):
        self.assertEqual(self.evaluate(tenant_id="tenant-b").decision, BrokerDecision.DENY)

    def test_wrong_principal_denied(self):
        self.assertEqual(self.evaluate(principal_id="user-2").decision, BrokerDecision.DENY)

    def test_wrong_tool_denied(self):
        self.assertEqual(self.evaluate(tool_id="crm.write").decision, BrokerDecision.DENY)

    def test_wrong_operation_denied(self):
        self.assertEqual(self.evaluate(operation="delete").decision, BrokerDecision.DENY)

    def test_wrong_resource_denied(self):
        self.assertEqual(self.evaluate(resource_id="customer-8").decision, BrokerDecision.DENY)

    def test_unregistered_tool_denied(self):
        self.assertEqual(self.evaluate(registered_tools=frozenset()).decision, BrokerDecision.DENY)

    def test_expired_grant_denied(self):
        self.assertEqual(self.evaluate(grants=(grant(expires_at="2026-12-01T00:00:00+00:00"),)).decision,
                         BrokerDecision.DENY)

    def test_wildcard_grant_denied(self):
        self.assertEqual(self.evaluate(grants=(grant(resource_scope="*"),)).decision,
                         BrokerDecision.DENY)

    def test_duplicate_grant_id_denied(self):
        self.assertEqual(self.evaluate(grants=(grant(), grant())).decision, BrokerDecision.DENY)

    def test_stop_switch_denies(self):
        self.assertEqual(self.evaluate(stopped_scopes=frozenset({"tool:crm.read"})).decision,
                         BrokerDecision.DENY)

    def test_naive_clock_denied(self):
        self.assertEqual(self.evaluate(now=datetime(2026, 12, 4, 12)).decision, BrokerDecision.DENY)

    def test_blank_request_denied(self):
        self.assertEqual(self.evaluate(resource_id=" ").decision, BrokerDecision.DENY)

    def test_no_grant_denied(self):
        self.assertEqual(self.evaluate(grants=()).decision, BrokerDecision.DENY)


if __name__ == "__main__":
    unittest.main()
