# Wave 8 — Signed evidence and replay-aware batch verification

## Delivered reference controls
- `scripts/signed_evidence_reference.py` creates and verifies canonical JSON HMAC-SHA256 evidence envelopes.
- The verifier binds evidence to an expected test ID and configured issuer label, validates commit/digest/timestamp shape, and compares MACs with constant-time comparison.
- Batch verification rejects duplicate evidence IDs and nonces in the supplied batch.
- `tests/test_signed_evidence_reference.py` covers valid signatures, payload tampering, wrong/short keys, scenario and issuer binding, malformed fields, duplicate IDs/nonces and canonical key ordering.

## Security semantics and limits
HMAC is a shared-secret message authentication code, **not** a public-key digital signature and not proof of a named human identity. Anyone holding the shared key can create valid tags. The module does not provision, store, rotate or revoke keys. A deployment would need a protected secret source and a narrowly scoped issuer process; no secret is committed here.

Nonce replay detection is limited to one supplied batch. It cannot stop concurrent, cross-run or distributed replay without a trusted persistent transactional store. The digest is syntax-checked only; this module does not open artifact bytes or independently anchor the expected digest. It does not provide trusted timestamps, immutable storage, key transparency, or an identity provider.

The verifier is a deterministic reference helper. It does not grant authority, approve risks, change acceptance status, dispatch tools, activate agents or authorize a pilot. Synthetic tests are not acceptance evidence.

## Exit gates
- Add a protected key-management and issuer-identity design before any real evidence signing.
- Bind the digest to actual artifact bytes and an independently trusted commit/run identity.
- Add durable nonce consumption and independently retained audit checkpoints.
- Obtain independent human review and execute the relevant acceptance scenarios.
