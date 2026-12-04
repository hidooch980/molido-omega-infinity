import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from governance_authority import evaluate_authority

NOW = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
DIGEST = "a" * 64
DECISION = {"decision_id": "DEC-1", "requester_id": "agent-1", "risk_level": "L3", "action_digest": DIGEST}


def fixtures():
    authorities = [
        {"actor_id": "owner", "role_id": "R-OWNER", "approval_role": "owner_approver",
         "authority_scope": "decision:DEC-1", "authority_status": "APPROVED",
         "verified_human": "true", "independent_reviewer": "false"},
        {"actor_id": "security", "role_id": "R-SEC", "approval_role": "security_approver",
         "authority_scope": "decision:DEC-1", "authority_status": "APPROVED",
         "verified_human": "true", "independent_reviewer": "false"},
        {"actor_id": "reviewer", "role_id": "R-REVIEW", "approval_role": "",
         "authority_scope": "decision:DEC-1", "authority_status": "APPROVED",
         "verified_human": "true", "independent_reviewer": "true"},
    ]
    roles = [{"role_id": x, "status": "APPROVED"} for x in ("R-OWNER", "R-SEC", "R-REVIEW")]
    approvals = [{"approval_id": "APR-1", "actor_id": "owner", "approval_role": "owner_approver",
                  "action_digest": DIGEST, "expires_at": "2026-12-04T13:00:00Z"}]
    conflicts = [{"decision_id": "DEC-1", "approver_id": "owner", "reviewer_id": "reviewer",
                  "status": "CLEARED", "evidence_ref": "EVID-1", "reviewed_at_utc": "2026-12-04T11:00:00Z"}]
    return authorities, roles, approvals, conflicts


class GovernanceAuthorityTests(unittest.TestCase):
    def evaluate(self, decision=DECISION, approvals=None, authorities=None, roles=None, conflicts=None, now=NOW):
        a, r, p, c = fixtures()
        return evaluate_authority(decision, p if approvals is None else approvals,
            a if authorities is None else authorities, r if roles is None else roles,
            c if conflicts is None else conflicts, now=now)

    def test_valid_l3_requires_approved_authority_and_independent_clearance(self):
        result = self.evaluate()
        self.assertTrue(result["allowed"], result["findings"])

    def test_missing_approval_denied(self):
        result = self.evaluate(approvals=[])
        self.assertFalse(result["allowed"])
        self.assertIn("GA-008", {x["rule_id"] for x in result["findings"]})

    def test_unverified_human_denied(self):
        a, _, _, _ = fixtures(); a[0]["verified_human"] = "false"
        self.assertIn("GA-017", {x["rule_id"] for x in self.evaluate(authorities=a)["findings"]})

    def test_unapproved_role_denied(self):
        _, r, _, _ = fixtures(); r[0]["status"] = "PROPOSED_DRAFT_UNAPPROVED"
        self.assertIn("GA-017", {x["rule_id"] for x in self.evaluate(roles=r)["findings"]})

    def test_wrong_decision_scope_denied(self):
        a, _, _, _ = fixtures(); a[0]["authority_scope"] = "decision:OTHER"
        self.assertIn("GA-019", {x["rule_id"] for x in self.evaluate(authorities=a)["findings"]})

    def test_wildcard_scope_denied(self):
        a, _, _, _ = fixtures(); a[0]["authority_scope"] = "*"
        self.assertIn("GA-019", {x["rule_id"] for x in self.evaluate(authorities=a)["findings"]})

    def test_digest_mutation_denied(self):
        _, _, p, _ = fixtures(); p[0]["action_digest"] = "b" * 64
        self.assertIn("GA-013", {x["rule_id"] for x in self.evaluate(approvals=p)["findings"]})

    def test_expired_approval_denied(self):
        _, _, p, _ = fixtures(); p[0]["expires_at"] = "2026-12-04T11:00:00Z"
        self.assertIn("GA-014", {x["rule_id"] for x in self.evaluate(approvals=p)["findings"]})

    def test_naive_expiry_denied(self):
        _, _, p, _ = fixtures(); p[0]["expires_at"] = "2026-12-04T13:00:00"
        self.assertIn("GA-015", {x["rule_id"] for x in self.evaluate(approvals=p)["findings"]})

    def test_requester_self_approval_denied(self):
        _, _, p, _ = fixtures(); p[0]["actor_id"] = "agent-1"
        self.assertIn("GA-011", {x["rule_id"] for x in self.evaluate(approvals=p)["findings"]})

    def test_missing_conflict_clearance_denied(self):
        self.assertIn("GA-020", {x["rule_id"] for x in self.evaluate(conflicts=[])["findings"]})

    def test_conflicted_clearance_denied(self):
        _, _, _, c = fixtures(); c[0]["status"] = "CONFLICT"
        self.assertIn("GA-021", {x["rule_id"] for x in self.evaluate(conflicts=c)["findings"]})

    def test_non_independent_reviewer_denied(self):
        a, _, _, _ = fixtures(); a[2]["independent_reviewer"] = "false"
        self.assertIn("GA-025", {x["rule_id"] for x in self.evaluate(authorities=a)["findings"]})

    def test_duplicate_authority_denied(self):
        a, _, _, _ = fixtures(); a.append(dict(a[0]))
        self.assertIn("GA-005", {x["rule_id"] for x in self.evaluate(authorities=a)["findings"]})

    def test_duplicate_approval_id_denied(self):
        _, _, p, _ = fixtures(); p.append(dict(p[0]))
        self.assertIn("GA-009", {x["rule_id"] for x in self.evaluate(approvals=p)["findings"]})

    def test_l4_requires_two_distinct_owner_and_security_approvers(self):
        d = dict(DECISION, risk_level="L4")
        a, r, p, c = fixtures()
        p[0]["approval_id"] = "APR-OWNER"
        p.append({"approval_id": "APR-SEC", "actor_id": "security", "approval_role": "security_approver",
                  "action_digest": DIGEST, "expires_at": "2026-12-04T13:00:00Z"})
        c.append({"decision_id": "DEC-1", "approver_id": "security", "reviewer_id": "reviewer",
                  "status": "CLEARED", "evidence_ref": "EVID-2", "reviewed_at_utc": "2026-12-04T11:00:00Z"})
        self.assertTrue(self.evaluate(decision=d, approvals=p, authorities=a, roles=r, conflicts=c)["allowed"])

    def test_l4_missing_security_role_denied(self):
        d = dict(DECISION, risk_level="L4")
        result = self.evaluate(decision=d)
        self.assertIn("GA-027", {x["rule_id"] for x in result["findings"]})

    def test_low_risk_needs_no_approval(self):
        d = dict(DECISION, risk_level="L2")
        result = self.evaluate(decision=d, approvals=[])
        self.assertTrue(result["allowed"])

    def test_timezone_naive_evaluation_clock_denied(self):
        result = self.evaluate(now=datetime(2026, 12, 4, 12, 0))
        self.assertIn("GA-003", {x["rule_id"] for x in result["findings"]})


if __name__ == "__main__":
    unittest.main()
