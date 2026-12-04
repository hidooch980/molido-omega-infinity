# Resilience & Disaster Recovery Reference v1

## Purpose
Provide fail-closed detection for decision-ledger corruption and a bounded recovery-copy validation exercise. This is a read-only reference module.

## Checks
- Missing source ledger blocks the audit.
- Existing ledger is validated using the canonical ledger validator (schema, row shape, event IDs, per-decision sequence, timestamps, payload JSON and hashes, event hash links).
- A temporary byte-for-byte copy is created and independently revalidated.
- Source digest is compared before and after the exercise to detect unexpected mutation.
- Corruption, missing data, copy mismatch, or an incomplete audit produces a failed report.

## Safety behavior
- No automatic repair, truncation, reconstruction, or overwrite.
- No production ledger events or approvals are generated.
- Tests use temporary synthetic files only.
- Reports explicitly state whether the source was unchanged and whether the copy passed.

## Trust boundaries and limitations
This does not create durable backups, off-repository copies, immutable checkpoints, trusted timestamps, transactional writes, or point-in-time recovery. GitHub repository writers can replace the source, validator, and report. The temporary copy is only a local simulation of copying and validating bytes; it is not disaster-recovery infrastructure. A successful empty-ledger audit proves only that the empty schema can be copied and parsed.

## Acceptance boundary
The module's unit tests are synthetic reference tests. They do not change T-06–T-36 acceptance statuses and do not establish operational recovery readiness.


## Additional synthetic ledger-failure coverage

The recovery test suite now also exercises duplicate per-decision sequence numbers, backwards timestamps, unknown event types, non-UTC timestamps, and events recorded after a decision-close event. These are fail-closed validator tests over temporary fixtures; they are not production recovery acceptance evidence.
