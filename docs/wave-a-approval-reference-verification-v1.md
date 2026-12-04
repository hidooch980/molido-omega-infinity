# Wave A — approval reference verification v1

**Disposition: REFERENCE-ONLY UNIT COVERAGE; T-06–T-10 remain NOT_RUN.**

## Scope completed

The approval-policy reference evaluator received an additional defensive check: one approval-record identifier cannot be reused for two distinct approvers within the same evaluation. This closes a record-identity ambiguity in the in-memory reference evaluator.

Additional synthetic unit coverage exercises:

- duplicate approval-record ID reuse in an L4 dual-approval request;
- action target, tool ID and request version drift after approval;
- system, actor and tool emergency-stop scopes;
- unsupported risk level;
- non-finite numeric parameters rejected during canonical action hashing.

The existing reference tests also cover L2 no-approval behavior, L3 human approval, self-approval denial, parameter drift, expiry, L4 owner/security approvals, duplicate approver identity, tool allowlist and timezone validation.

## What this does not prove

These are deterministic unit tests of a Python reference function. They do not authenticate a human, persist approval state, prevent replay across requests or processes, intercept a real tool invocation, verify that a tool executes the exact approved payload, or validate emergency-stop recovery in a running system.

Therefore:

- T-06 is NOT_RUN: no product agent approval path or auditable denial event exists.
- T-07 is NOT_RUN: digest drift is tested in the reference function only, not at a live execution boundary.
- T-08 is NOT_RUN: no real tool gateway exists to prove pre-execution blocking.
- T-09 is NOT_RUN: no authenticated special-approval authority or production enforcement exists.
- T-10 is NOT_RUN: no durable stop service or authorized recovery workflow exists.

## Reproducible command

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The exact tested commit and CI evidence are recorded in `STATUS.md` only after the relevant GitHub Actions run completes successfully. Do not copy a prior run's result onto a later commit.

## Exit gate for actual Wave A acceptance

Before any T-06–T-10 status can change, the repository must contain or integrate an approved, isolated runtime with authenticated principals, persistent approval records, exact-payload digest revalidation at the tool gateway, scoped emergency-stop enforcement, protected recovery, and independent security review. A passing reference-model unit test is not a substitute.
