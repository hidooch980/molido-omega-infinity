import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from secret_guard_reference import scan_and_redact


class SecretGuardTests(unittest.TestCase):
    def test_github_token_is_redacted_without_echo(self):
        token = "ghp_" + "A" * 36
        report = scan_and_redact("Authorization: " + token)
        self.assertTrue(report.has_findings)
        self.assertNotIn(token, report.redacted_text)
        self.assertIn("[REDACTED]", report.redacted_text)
        self.assertEqual(report.findings[0].category, "GITHUB_TOKEN")

    def test_private_key_header_is_redacted(self):
        report = scan_and_redact("-----BEGIN PRIVATE KEY-----\nfixture")
        self.assertTrue(report.has_findings)
        self.assertNotIn("PRIVATE KEY-----", report.redacted_text)

    def test_aws_key_is_redacted(self):
        report = scan_and_redact("AKIA" + "A" * 16)
        self.assertEqual(report.findings[0].category, "AWS_ACCESS_KEY_ID")

    def test_generic_secret_assignment_is_redacted(self):
        report = scan_and_redact("api_key=synthetic-secret-value")
        self.assertTrue(report.has_findings)
        self.assertNotIn("synthetic-secret-value", report.redacted_text)

    def test_plain_text_is_unchanged(self):
        text = "ordinary public status"
        report = scan_and_redact(text)
        self.assertFalse(report.has_findings)
        self.assertEqual(report.redacted_text, text)

    def test_multiple_findings_are_redacted(self):
        report = scan_and_redact("password=synthetic-password token ghp_" + "B" * 36)
        self.assertGreaterEqual(len(report.findings), 2)
        self.assertNotIn("synthetic-password", report.redacted_text)
        self.assertNotIn("ghp_", report.redacted_text)

    def test_non_string_rejected(self):
        with self.assertRaises(TypeError):
            scan_and_redact(None)


if __name__ == "__main__":
    unittest.main()
