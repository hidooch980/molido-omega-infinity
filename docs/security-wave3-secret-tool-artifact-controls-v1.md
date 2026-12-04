# Security Wave 3 — secret handling, tool capabilities and artifact integrity

Snapshot: 2026-12-04. These modules are deterministic, pure reference helpers. They do not form a production security boundary.

## 1. Secret guard reference

`scripts/secret_guard_reference.py` scans only text explicitly supplied by its caller. It detects a small set of common token/key formats and generic high-confidence secret assignments. The report contains finding categories and offsets, not matched values; the returned text replaces matches with `[REDACTED]`.

Limitations:
- This is not a secrets vault, repository-wide secret scanner, push protection, log scrubber, or guarantee of detecting every credential format.
- It does not read process environments, files, GitHub Actions secrets, network traffic or runtime memory.
- A production integration must redact before persistence/logging, protect the original input, avoid sending secrets to models/tools, and add provider-specific detectors with controlled false-positive handling.
- Only synthetic fixtures are used in tests; no real credential is stored in this repository.

## 2. Tool broker capability reference

`scripts/tool_broker_reference.py` checks exact principal, tenant, registered tool, operation and resource equality against an unexpired capability grant. It rejects wildcard scopes, duplicate grant IDs, malformed/naive expiry timestamps and active emergency-stop scopes.

`ALLOW_REFERENCE_ONLY` means only that the supplied in-memory declarations match. It is not a dispatch permit. No callback, subprocess, network request, plugin, payment, trade, publication or other side effect is invoked.

Production prerequisites include authenticated principals, server-owned grant issuance/revocation, persistent atomic consumption, resource-level authorization at the data boundary, approval-gateway integration for sensitive actions, trusted time, concurrency controls, and independent audit evidence.

## 3. Update artifact integrity reference

`scripts/artifact_integrity_reference.py` computes SHA-256 over caller-supplied bytes and compares it in constant time with a canonical lowercase 64-character digest.

The expected digest must arrive through an independently trusted channel. A checksum stored beside an artifact can be replaced alongside the artifact and therefore does not prove authenticity. This helper does not verify publisher identity, a digital signature, build provenance, certificate chain, release authorization or anti-rollback policy.

Production prerequisites: signed provenance/attestation, an independently managed trust root, key rotation/revocation, reproducible or verifiable build provenance, version/rollback policy, and verification before installation.

## Validation

- Unit tests use synthetic tokens, grants and byte strings only.
- The full Python suite is discovered by the existing control-plane workflow.
- Documentation/registry workflow requires all Wave 3 source, tests and this document.
- T-13 (secret disclosure), T-14 (tool allowlist bypass) and T-15 (tampered update artifact) remain `NOT_RUN`. Unit tests of helpers are not acceptance-level threat exercises.
- No production gateway, secret vault, signature verifier, trusted timestamp service or external runtime was introduced.
