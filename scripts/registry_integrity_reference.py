"""Verify caller-supplied registry snapshots against an external trusted digest."""
from __future__ import annotations

import csv
import hashlib
import hmac
import io
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RegistryIntegrityResult:
    valid: bool
    code: str
    row_count: int
    actual_sha256: str


def verify_registry_snapshot(data: bytes, expected_sha256: str,
                             required_headers: tuple[str, ...],
                             unique_key: str) -> RegistryIntegrityResult:
    if not isinstance(data, bytes):
        return RegistryIntegrityResult(False, "INVALID_DATA_TYPE", 0, "")
    actual = hashlib.sha256(data).hexdigest()
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        return RegistryIntegrityResult(False, "INVALID_EXPECTED_DIGEST", 0, actual)
    if not hmac.compare_digest(actual, expected_sha256):
        return RegistryIntegrityResult(False, "DIGEST_MISMATCH", 0, actual)
    if not required_headers or any(not isinstance(h, str) or not h for h in required_headers):
        return RegistryIntegrityResult(False, "INVALID_REQUIRED_HEADERS", 0, actual)
    if len(set(required_headers)) != len(required_headers) or unique_key not in required_headers:
        return RegistryIntegrityResult(False, "INVALID_SCHEMA_POLICY", 0, actual)
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
        if tuple(reader.fieldnames or ()) != required_headers:
            return RegistryIntegrityResult(False, "HEADER_MISMATCH", 0, actual)
        seen: set[str] = set()
        count = 0
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                return RegistryIntegrityResult(False, "MALFORMED_ROW", count, actual)
            key = (row.get(unique_key) or "").strip()
            if not key:
                return RegistryIntegrityResult(False, "BLANK_UNIQUE_KEY", count, actual)
            if key in seen:
                return RegistryIntegrityResult(False, "DUPLICATE_UNIQUE_KEY", count, actual)
            seen.add(key)
            count += 1
    except (UnicodeError, csv.Error):
        return RegistryIntegrityResult(False, "CSV_PARSE_ERROR", 0, actual)
    return RegistryIntegrityResult(True, "SNAPSHOT_VALID_REFERENCE_ONLY", count, actual)
