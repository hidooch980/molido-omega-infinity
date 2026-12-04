import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from resource_guard_reference import ResourceLimits, UsageSnapshot, ResourceDecision, evaluate_resource_request


LIMITS = ResourceLimits(10, 4096, 8192, 4, 100)
USAGE = UsageSnapshot(2, 1, 20)


class ResourceGuardTests(unittest.TestCase):
    def evaluate(self, **kwargs):
        args = dict(limits=LIMITS, usage=USAGE, input_bytes=100,
                    requested_output_bytes=200, estimated_cost_units=5)
        args.update(kwargs)
        return evaluate_resource_request(**args)

    def test_within_limits_is_reference_only(self):
        self.assertEqual(self.evaluate().decision, ResourceDecision.ALLOW_REFERENCE_ONLY)

    def test_request_rate_ceiling(self):
        self.assertEqual(self.evaluate(usage=UsageSnapshot(10, 0, 0)).reason, "rate_limit_exceeded")

    def test_concurrency_ceiling(self):
        self.assertEqual(self.evaluate(usage=UsageSnapshot(0, 4, 0)).reason, "concurrency_limit_exceeded")

    def test_input_size_ceiling(self):
        self.assertEqual(self.evaluate(input_bytes=4097).decision, ResourceDecision.DENY)

    def test_output_size_ceiling(self):
        self.assertEqual(self.evaluate(requested_output_bytes=8193).decision, ResourceDecision.DENY)

    def test_cost_budget_ceiling(self):
        self.assertEqual(self.evaluate(usage=UsageSnapshot(0, 0, 98), estimated_cost_units=3).reason,
                         "cost_budget_exceeded")

    def test_negative_measurement_denied(self):
        self.assertEqual(self.evaluate(input_bytes=-1).decision, ResourceDecision.DENY)

    def test_boolean_measurement_denied(self):
        self.assertEqual(self.evaluate(input_bytes=True).decision, ResourceDecision.DENY)

    def test_negative_usage_denied(self):
        self.assertEqual(self.evaluate(usage=UsageSnapshot(-1, 0, 0)).decision, ResourceDecision.DENY)

    def test_zero_limit_disables_request(self):
        self.assertEqual(self.evaluate(limits=ResourceLimits(0, 1, 1, 1, 1)).decision,
                         ResourceDecision.DENY)

    def test_invalid_policy_type_denied(self):
        self.assertEqual(self.evaluate(limits=None).decision, ResourceDecision.DENY)

    def test_limit_boundary_is_allowed(self):
        self.assertEqual(self.evaluate(input_bytes=4096, requested_output_bytes=8192,
                         estimated_cost_units=80).decision, ResourceDecision.ALLOW_REFERENCE_ONLY)


if __name__ == "__main__":
    unittest.main()
