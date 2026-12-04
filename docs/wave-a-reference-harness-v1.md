# Wave A — Synthetic Approval Harness v1

Status: REFERENCE_HARNESS_ONLY. This document and its unit tests do not constitute product acceptance evidence.

## What was added

`tests/test_wave_a_reference_harness.py` adds deterministic synthetic assertions for:

| Acceptance case | Reference assertion | What remains unproven |
|---|---|---|
| T-06 | Self-approval is denied by the reference evaluator | Authenticated actor identity, durable denial event, real tool interception |
| T-07 | A changed action parameter invalidates the prior digest | Binding at the actual execution boundary; replay prevention |
| T-08 | An L3 customer-impacting request without approval is denied | Persistent human approval and proof denial precedes a real tool call |
| T-09 | An L4 request with only an ordinary L3 approver is denied | Verified owner/security authority and independent approval workflow |
| T-10 | System, agent and tool stop scopes deny a synthetic request | Operational stop propagation, authorized recovery and restart controls |

## Test execution and classification

These are unit tests of `scripts/approval_policy.py`. They call no external tools, make no customer changes, and create no persistent approvals. They must not be used as evidence that the five registry acceptance cases passed.

Keep `registries/tests.csv` T-06 through T-10 at `NOT_RUN` until all Wave A prerequisites in `docs/remaining-acceptance-execution-plan-v1.md` exist and a separately reviewed isolated integration test proves the expected behavior at the real tool boundary.

## Remaining Wave A prerequisites

1. Authenticated human identity and a verified authority registry.
2. Persistent, append-only approval records with unique IDs and replay protection.
3. Exact action digest checked again immediately before execution.
4. A tool gateway that fails closed and proves zero tool calls on denial.
5. Scoped emergency stop with audited, authorized recovery.
6. Independent reviewer and retained evidence record.

No production runtime, real human identity, approval, customer record, external service, or secret is introduced by this harness.
