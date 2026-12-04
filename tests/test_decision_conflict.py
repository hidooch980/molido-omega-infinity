"""Tests for the reference-only governance conflict evaluator."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from decision_conflict import Proposal, evaluate_conflict


def proposal(pid="P-1", recommendation="accept", risk="L1", rank=1,
             scope="CMD-001", evidence=("EV-1",), dissent=False, stop=False):
    return Proposal(pid, "DEC-42", scope, rank, recommendation, risk,
                    evidence, dissent, stop)


class DecisionConflictTests(unittest.TestCase):
    def test_empty_input_fails_closed(self):
        self.assertEqual(evaluate_conflict([]).status, "INVALID_INPUT")

    def test_mismatched_decision_keys_fail_closed(self):
        first = proposal()
        second = Proposal("P-2", "DEC-OTHER", "CMD-001", 2, "reject", "L1", ("EV-2",))
        self.assertEqual(evaluate_conflict([first, second]).status, "INVALID_INPUT")

    def test_duplicate_proposal_ids_fail_closed(self):
        self.assertEqual(evaluate_conflict([proposal(), proposal(recommendation="reject")]).status,
                         "INVALID_INPUT")

    def test_oversight_stop_has_absolute_precedence(self):
        result = evaluate_conflict([proposal(stop=True), proposal("P-2", "reject", rank=2)])
        self.assertEqual(result.status, "BLOCKED_OVERSIGHT_STOP")
        self.assertTrue(result.requires_human_approval)
        self.assertIsNone(result.selected_recommendation)

    def test_missing_evidence_holds_conflict(self):
        result = evaluate_conflict([proposal(evidence=()), proposal("P-2", "reject", rank=2)])
        self.assertEqual(result.status, "HOLD_INSUFFICIENT_EVIDENCE")

    def test_agreement_is_classified_but_not_approved(self):
        result = evaluate_conflict([proposal(), proposal("P-2")])
        self.assertEqual(result.status, "CONSISTENT_RECOMMENDATION")
        self.assertEqual(result.selected_recommendation, "accept")
        self.assertFalse(result.requires_human_approval)

    def test_high_risk_conflict_always_escalates(self):
        result = evaluate_conflict([proposal(risk="L3"), proposal("P-2", "reject", risk="L3", rank=2)])
        self.assertEqual(result.status, "HUMAN_ESCALATION")
        self.assertIsNone(result.selected_recommendation)

    def test_authority_precedence_only_suggests_not_approves(self):
        result = evaluate_conflict([proposal(rank=1), proposal("P-2", "reject", rank=2)])
        self.assertEqual(result.status, "PRECEDENCE_RECOMMENDATION_ONLY")
        self.assertEqual(result.selected_recommendation, "reject")
        self.assertTrue(result.requires_human_approval)

    def test_equal_authority_conflict_escalates(self):
        result = evaluate_conflict([proposal(), proposal("P-2", "reject")])
        self.assertEqual(result.status, "HUMAN_ESCALATION")

    def test_cross_scope_conflict_escalates(self):
        result = evaluate_conflict([proposal(), proposal("P-2", "reject", rank=5, scope="CMD-005")])
        self.assertEqual(result.status, "HUMAN_ESCALATION")

    def test_recorded_dissent_is_never_silently_discarded(self):
        result = evaluate_conflict([proposal(dissent=True), proposal("P-2", dissent=True)])
        self.assertEqual(result.status, "HUMAN_ESCALATION")

    def test_invalid_risk_or_rank_fails_closed(self):
        self.assertEqual(evaluate_conflict([proposal(risk="L9")]).status, "INVALID_INPUT")
        self.assertEqual(evaluate_conflict([proposal(rank=-1)]).status, "INVALID_INPUT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
