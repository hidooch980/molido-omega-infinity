# Audit Evidence & Replay Protection Engine — reference v1

## Scope
Read-only semantic audit layered over the hash-linked decision event ledger. It does not write, consume, revoke or execute approvals.

## Lifecycle rules
- Approval grants require a unique approval_ref.
- A revoke requires a prior grant.
- A consumed approval requires a prior grant, must belong to the same decision, and may be consumed only once.
- Revoked approvals cannot be consumed.
- Evidence references must resolve to an earlier event in the same decision chain.
- Structural/hash-chain failures are surfaced as semantic audit failures.

## Added event types
APPROVAL_REVOKED, APPROVAL_CONSUMED, EXECUTION_ATTEMPT_REJECTED, CHECKPOINT_RECORDED. Human actor declaration is required for approval revocation. These are schema event types, not proof of actual actions.

## Important limits
This detects replay represented in the supplied ledger; it does not prevent concurrent or external replay. Atomic one-time consumption requires a transactional persistent store and a trusted enforcement gateway, neither of which exists in this GitHub-only reference. A repository writer can rewrite the CSV and recompute hashes; independent immutable anchoring and trusted timestamps are absent. Human actor IDs remain declarations, not authenticated identities.

## Validation
Synthetic tests cover duplicate grant, consume without grant, double consume, revoked approval use, invalid revocation, missing/future/cross-decision evidence and cross-decision replay. Unit tests are not product acceptance evidence. Acceptance scenarios T-06..T-36 remain unchanged.
