"""HMAC-bound evidence reference verifier; not a human identity provider."""
import hashlib
import hmac
import json
import re
from datetime import datetime, timezone

_REQUIRED = ("evidence_id", "test_id", "commit_sha", "artifact_sha256",
             "captured_at", "issuer_id", "nonce")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_COMMIT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def canonical_evidence_bytes(record):
    """Serialize the signed fields deterministically; signature is excluded."""
    if not isinstance(record, dict):
        raise TypeError("record must be a mapping")
    payload = {key: value for key, value in record.items() if key != "signature"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _shape_findings(record, expected_test_id=None, expected_issuer_id=None):
    findings = []
    if not isinstance(record, dict):
        return ["record must be a mapping"]
    for field in _REQUIRED:
        if not isinstance(record.get(field), str) or not record[field].strip():
            findings.append(f"{field}: non-empty string required")
    if expected_test_id is not None and record.get("test_id") != expected_test_id:
        findings.append("test_id: scenario binding mismatch")
    if expected_issuer_id is not None and record.get("issuer_id") != expected_issuer_id:
        findings.append("issuer_id: trusted issuer binding mismatch")
    if not isinstance(record.get("commit_sha"), str) or not _COMMIT.fullmatch(record["commit_sha"]):
        findings.append("commit_sha: malformed")
    if not isinstance(record.get("artifact_sha256"), str) or not _HEX64.fullmatch(record["artifact_sha256"]):
        findings.append("artifact_sha256: malformed")
    try:
        stamp_value = record.get("captured_at", "")
        if not isinstance(stamp_value, str):
            raise TypeError("captured_at must be text")
        stamp = datetime.fromisoformat(stamp_value.replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() != timezone.utc.utcoffset(stamp):
            findings.append("captured_at: UTC timestamp required")
    except (ValueError, TypeError, AttributeError):
        findings.append("captured_at: invalid ISO-8601 timestamp")
    if isinstance(record.get("nonce"), str) and len(record["nonce"]) < 16:
        findings.append("nonce: minimum 16 characters required")
    if "signature" not in record:
        findings.append("signature: missing")
    return findings


def sign_evidence_record(record, key):
    """Create an HMAC-SHA256 tag using a caller-supplied external key."""
    if not isinstance(key, (bytes, bytearray)) or len(key) < 32:
        raise ValueError("key must contain at least 32 bytes")
    payload = dict(record)
    payload.pop("signature", None)
    payload["signature"] = hmac.new(bytes(key), canonical_evidence_bytes(payload),
                                    hashlib.sha256).hexdigest()
    return payload


def verify_signed_evidence(record, key, expected_test_id=None, expected_issuer_id=None):
    findings = _shape_findings(record, expected_test_id, expected_issuer_id)
    if not isinstance(key, (bytes, bytearray)) or len(key) < 32:
        findings.append("key: at least 32 bytes required")
    if not findings:
        supplied = record.get("signature")
        if not isinstance(supplied, str) or not _HEX64.fullmatch(supplied):
            findings.append("signature: malformed")
        else:
            try:
                expected = hmac.new(bytes(key), canonical_evidence_bytes(record),
                                    hashlib.sha256).hexdigest()
                if not hmac.compare_digest(supplied, expected):
                    findings.append("signature: verification failed")
            except (TypeError, ValueError, UnicodeError):
                findings.append("signature: payload is not canonicalizable JSON")
    return {
        "valid": not findings,
        "findings": findings,
        "limitations": [
            "HMAC proves possession of a shared key, not the natural-person identity of its holder.",
            "Key provisioning, rotation, revocation and protected storage are external prerequisites.",
            "Nonce uniqueness is checked only within a supplied batch; no persistent replay store exists.",
            "The artifact digest is syntax-checked, not matched to artifact bytes by this module.",
            "Repository files and GitHub artifacts are not made immutable by this reference verifier.",
        ],
    }


def verify_evidence_batch(records, key, expected_test_id=None, expected_issuer_id=None):
    if not isinstance(records, list):
        return {"valid": False, "findings": ["records must be a list"]}
    findings = []
    seen_ids, seen_nonces = set(), set()
    for index, record in enumerate(records):
        result = verify_signed_evidence(record, key, expected_test_id, expected_issuer_id)
        findings.extend(f"record[{index}]: {item}" for item in result["findings"])
        if isinstance(record, dict):
            evidence_id, nonce = record.get("evidence_id"), record.get("nonce")
            if isinstance(evidence_id, str) and evidence_id:
                if evidence_id in seen_ids:
                    findings.append(f"record[{index}]: duplicate evidence_id")
                seen_ids.add(evidence_id)
            if isinstance(nonce, str) and nonce:
                if nonce in seen_nonces:
                    findings.append(f"record[{index}]: duplicate nonce (replay)")
                seen_nonces.add(nonce)
    return {"valid": not findings, "findings": findings,
            "limitations": ["Uniqueness is batch-local; concurrent and cross-run replay require trusted persistent storage."]}
