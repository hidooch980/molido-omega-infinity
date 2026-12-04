# Wave 7 — Evidence provenance and risk register controls

## Added controls
- `scripts/evidence_provenance_reference.py`: checks required evidence metadata, test-ID binding, commit SHA syntax, artifact digest syntax, UTC timestamp and distinct reviewer declaration.
- `scripts/risk_register_reference.py`: deterministic severity × likelihood scoring, mandatory owner/mitigation, closure evidence and explicit approver for accepted risks.
- Unit tests cover malformed/missing evidence, mismatched scenario binding, invalid timestamps/digests, owner gaps, scoring and prohibited implicit risk acceptance.

## Limitations
Evidence identity, reviewer independence, digest-to-artifact matching and timestamp authenticity are not cryptographically authenticated. No immutable evidence store, signature verification, trusted timestamp authority or risk-acceptance workflow is provided. Scores support prioritization only; they do not decide whether a risk is acceptable.

## Governance
Critical risks remain open until an accountable human owner records mitigation and independent review. Risk acceptance requires explicit approver evidence. Closed status requires traceable closure evidence. Never convert synthetic tests into acceptance PASS.
