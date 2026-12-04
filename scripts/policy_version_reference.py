"""Pinned policy/schema version checks; expected digest must come from a trusted channel."""
from __future__ import annotations
import hashlib
import re
_HEX = re.compile(r"^[0-9a-f]{64}$")
def evaluate_policy_pin(*, artifact: bytes, actual_version: str, expected_version: str, trusted_sha256: str, minimum_version: str | None = None) -> dict:
    errors = []
    if not isinstance(artifact, bytes):
        return {"valid": False, "errors": ["ARTIFACT_MUST_BE_BYTES"]}
    for name, value in (("actual_version", actual_version), ("expected_version", expected_version)):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name.upper()}_MISSING")
    if not isinstance(trusted_sha256, str) or not _HEX.fullmatch(trusted_sha256):
        errors.append("TRUSTED_DIGEST_INVALID")
    if minimum_version is not None:
        if not isinstance(minimum_version, str) or not minimum_version.strip():
            errors.append("MINIMUM_VERSION_INVALID")
        elif isinstance(actual_version, str) and actual_version < minimum_version:
            errors.append("VERSION_DOWNGRADE")
    if isinstance(actual_version, str) and isinstance(expected_version, str) and actual_version != expected_version:
        errors.append("VERSION_MISMATCH")
    if isinstance(trusted_sha256, str) and _HEX.fullmatch(trusted_sha256) and hashlib.sha256(artifact).hexdigest() != trusted_sha256:
        errors.append("DIGEST_MISMATCH")
    return {"valid": not errors, "errors": errors, "artifact_sha256": hashlib.sha256(artifact).hexdigest(), "trust_note": "Digest must be delivered independently; co-located digest is not an authenticity proof."}
