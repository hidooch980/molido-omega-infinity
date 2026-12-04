"""Reference-only SHA-256 integrity check for supplied update artifacts.

The expected digest must come from an independently trusted channel. A digest
stored beside an artifact is not proof of authenticity or publisher identity.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import re


@dataclass(frozen=True)
class IntegrityResult:
    valid: bool
    code: str
    actual_sha256: str


def verify_artifact_digest(artifact: bytes, expected_sha256: str) -> IntegrityResult:
    if not isinstance(artifact, bytes):
        return IntegrityResult(False, "INVALID_ARTIFACT_TYPE", "")
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        return IntegrityResult(False, "INVALID_EXPECTED_DIGEST", hashlib.sha256(artifact).hexdigest())
    actual = hashlib.sha256(artifact).hexdigest()
    if not hmac.compare_digest(actual, expected_sha256):
        return IntegrityResult(False, "DIGEST_MISMATCH", actual)
    return IntegrityResult(True, "DIGEST_MATCH_REFERENCE_ONLY", actual)
