"""Compare audit evidence with a trusted, independently retained checkpoint."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import re


@dataclass(frozen=True)
class AnchorResult:
    valid: bool
    code: str
    actual_sha256: str


def verify_external_anchor(evidence: bytes, trusted_anchor_sha256: str) -> AnchorResult:
    if not isinstance(evidence, bytes):
        return AnchorResult(False, "INVALID_EVIDENCE_TYPE", "")
    actual = hashlib.sha256(evidence).hexdigest()
    if not isinstance(trusted_anchor_sha256, str) or not re.fullmatch(
        r"[0-9a-f]{64}", trusted_anchor_sha256
    ):
        return AnchorResult(False, "INVALID_TRUSTED_ANCHOR", actual)
    if not hmac.compare_digest(actual, trusted_anchor_sha256):
        return AnchorResult(False, "ANCHOR_MISMATCH", actual)
    return AnchorResult(True, "ANCHOR_MATCH_REFERENCE_ONLY", actual)
