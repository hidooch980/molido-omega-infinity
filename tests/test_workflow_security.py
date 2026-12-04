"""Tests for static GitHub Actions workflow security guardrails."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_workflow_security import audit_workflow_text


SHA = "a" * 40


def workflow(extra=""):
    return f"""name: Test
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: test-${{{{ github.ref }}}}
  cancel-in-progress: false
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Checkout
        uses: actions/checkout@{SHA}
        with:
          persist-credentials: false
{extra}"""


class WorkflowSecurityAuditTests(unittest.TestCase):
    def rules(self, source):
        return {finding["rule_id"] for finding in audit_workflow_text(source, ".github/workflows/test.yml")}

    def test_valid_read_only_pinned_workflow_passes(self):
        self.assertEqual(self.rules(workflow()), set())

    def test_write_permission_is_rejected(self):
        source = workflow().replace("contents: read", "contents: write")
        self.assertIn("WF-003", self.rules(source))

    def test_unpinned_action_is_rejected(self):
        source = workflow().replace(f"actions/checkout@{SHA}", "actions/checkout@v5")
        self.assertIn("WF-004", self.rules(source))

    def test_pull_request_target_is_rejected(self):
        source = workflow().replace("  pull_request:", "  pull_request_target:")
        self.assertIn("WF-001", self.rules(source))

    def test_checkout_credentials_must_be_disabled(self):
        source = workflow().replace("persist-credentials: false", "persist-credentials: true")
        self.assertIn("WF-006", self.rules(source))

    def test_pull_request_workflow_cannot_reference_secrets(self):
        source = workflow().replace("concurrency:", "env:\n  TOKEN: ${{ secrets.TEST_TOKEN }}\nconcurrency:")
        self.assertIn("WF-007", self.rules(source))

    def test_concurrency_is_required(self):
        source = workflow().replace("concurrency:\n  group: test-${{ github.ref }}\n  cancel-in-progress: false\n", "")
        self.assertIn("WF-008", self.rules(source))

    def test_job_timeout_is_required(self):
        source = workflow().replace("    timeout-minutes: 5\n", "")
        self.assertIn("WF-009", self.rules(source))

    def test_artifact_retention_is_bounded(self):
        source = workflow() + "      - name: Upload\n        uses: actions/upload-artifact@" + SHA + "\n        with:\n          retention-days: 90\n"
        self.assertIn("WF-010", self.rules(source))

    def test_every_job_requires_its_own_timeout(self):
        source = workflow() + "  second:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n"
        self.assertIn("WF-009", self.rules(source))

    def test_artifact_upload_requires_explicit_retention(self):
        source = workflow() + "      - name: Upload\n        uses: actions/upload-artifact@" + SHA + "\n        with:\n          name: report\n"
        self.assertIn("WF-010", self.rules(source))

    def test_explicit_permissions_are_required(self):
        source = workflow().replace("permissions:\n  contents: read\n", "")
        self.assertIn("WF-002", self.rules(source))


if __name__ == "__main__":
    unittest.main(verbosity=2)
