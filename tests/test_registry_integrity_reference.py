import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from registry_integrity_reference import verify_registry_snapshot


HEADERS = ("id", "name")
GOOD = b"id,name\n1,alpha\n2,beta\n"


def verify(data=GOOD, headers=HEADERS, key="id"):
    return verify_registry_snapshot(data, hashlib.sha256(data).hexdigest(), headers, key)


class RegistryIntegrityTests(unittest.TestCase):
    def test_valid_snapshot(self):
        result = verify()
        self.assertTrue(result.valid)
        self.assertEqual(result.row_count, 2)

    def test_digest_mismatch(self):
        result = verify_registry_snapshot(GOOD, "0" * 64, HEADERS, "id")
        self.assertEqual(result.code, "DIGEST_MISMATCH")

    def test_header_order_mismatch(self):
        self.assertEqual(verify(headers=("name", "id")).code, "HEADER_MISMATCH")

    def test_blank_unique_key(self):
        data = b"id,name\n,alpha\n"
        self.assertEqual(verify(data).code, "BLANK_UNIQUE_KEY")

    def test_duplicate_unique_key(self):
        data = b"id,name\n1,alpha\n1,beta\n"
        self.assertEqual(verify(data).code, "DUPLICATE_UNIQUE_KEY")

    def test_malformed_row(self):
        data = b"id,name\n1,alpha,extra\n"
        self.assertEqual(verify(data).code, "MALFORMED_ROW")

    def test_invalid_utf8(self):
        data = b"id,name\n\xff,alpha\n"
        self.assertEqual(verify(data).code, "CSV_PARSE_ERROR")

    def test_duplicate_header_policy_rejected(self):
        self.assertEqual(verify(headers=("id", "id")).code, "INVALID_SCHEMA_POLICY")

    def test_missing_unique_header_policy_rejected(self):
        self.assertEqual(verify(key="missing").code, "INVALID_SCHEMA_POLICY")

    def test_non_bytes_rejected(self):
        result = verify_registry_snapshot("id,name".encode("utf-8").decode(), "0" * 64, HEADERS, "id")
        self.assertEqual(result.code, "INVALID_DATA_TYPE")


if __name__ == "__main__":
    unittest.main()
