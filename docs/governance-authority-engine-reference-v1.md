# Governance Authority Engine — Reference v1

Status: deterministic reference implementation; NOT a production security boundary.

## Decision contract

For each high-risk decision, the evaluator requires:
- a non-empty decision ID and requester ID;
- a lowercase SHA-256 digest of the exact action;
- an authority record unique to each approver;
- `authority_status=APPROVED`, `verified_human=true`, and an approved role-registry row;
- exact scope `decision:<decision_id>` (wildcard scope is deliberately rejected);
- an approval role matching the authority record;
- an unexpired timezone-aware approval bound to the exact action digest;
- a distinct approver, never the requester;
- exactly one independent conflict clearance per approver and decision;
- a reviewer who is separately declared verified, approved, independent, and scoped to the same decision.

L3 requires exactly one valid approver. L4 requires exactly two distinct valid approvers with `owner_approver` and `security_approver`.

## Fail-closed behavior

Missing, duplicated, stale, malformed, mismatched, unscoped, unverified, or uncleared evidence produces a denial finding. The engine does not infer approval from a title, role name, or empty conflict register.

The CLI validates registry schemas and reports whether any authority declarations exist. Empty registries can pass structural integrity while reporting `NO_AUTHORITY_CONFIGURED`; that is not operational readiness.

## Conflict clearance register

`registries/authority_conflicts.csv` is a declaration format, not a proof of independence. A clearance must include the decision, approver, distinct reviewer, CLEARED status, evidence reference, and timezone-aware review time. The reviewer must also appear in the authority register with `independent_reviewer=true`.

## Explicit limitations

- `verified_human=true` is a CSV declaration, not authentication.
- Authority and conflict records can be changed by repository writers.
- No signature, trusted timestamp, append-only store, anti-replay nonce, or protected external audit anchor exists.
- No real tool gateway consumes this evaluator; no customer or external action is executed.
- The current authority and role registries contain no approved human authority. Synthetic tests do not create real approvers or pass T-06..T-10 acceptance cases.

## Test evidence

The unit tests use synthetic fixtures to check allow/deny paths, including L3, L4, identity declaration, scope, digest, expiry, self-approval, duplicate records, independent conflict review, and fail-closed missing evidence. They are unit tests of this reference model, not product acceptance tests.
