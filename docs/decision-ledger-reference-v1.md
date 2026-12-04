# Decision Ledger — reference v1

**Status: source implementation and repository validation only. Not a production audit log, trusted timestamp service, identity system, or immutable storage system.**

## Purpose
Record the lifecycle of governance decisions as ordered events, preserving proposal provenance, evidence references, dissent, oversight interventions and human disposition. A proposal or AI recommendation is never equivalent to approval or execution authorization.

## Event schema
The append-only-intent CSV schema is `registries/decision_events.csv`:

| Field | Purpose |
|---|---|
| event_id | Globally unique event identifier |
| decision_id | Decision aggregate identifier |
| sequence | Contiguous event number within that decision |
| event_type | Controlled lifecycle event |
| recorded_at_utc | ISO-8601 timestamp with explicit UTC |
| actor_id / actor_type | Claimed actor identity and HUMAN/SYSTEM/AGENT classification |
| payload_json | Canonical JSON event details |
| payload_sha256 | SHA-256 of canonical payload JSON |
| previous_event_sha256 | Previous event digest for this decision; 64 zeroes for first event |
| event_sha256 | SHA-256 over canonical event fields other than this digest |
| approval_ref | Optional reference to separate approval evidence |
| evidence_refs | References to source/evidence records |

Canonical JSON uses UTF-8, sorted keys, no insignificant whitespace, and `ensure_ascii=False`. Each decision has its own hash chain; event rows may be interleaved across decisions.

## Controlled event types
- `PROPOSAL_RECORDED`
- `EVIDENCE_ATTACHED`
- `DISSENT_RECORDED`
- `HUMAN_DISPOSITION`
- `APPROVAL_GRANTED`
- `APPROVAL_DENIED`
- `OVERSIGHT_STOP`
- `OVERSIGHT_CLEARANCE`
- `DECISION_CLOSED`

Disposition, approval and oversight-clearance events require an actor marked HUMAN in this reference validator. This validates a declared field only; it does not authenticate that person or prove their authority. A real system must verify identity, role, independence and conflicts of interest.

## Integrity checks
`scripts/validate_decision_ledger.py` checks exact schema, unique event IDs, per-decision contiguous sequence, valid event and actor types, UTC timestamp formatting, payload digest, previous-event link and event digest. GitHub Actions runs this validator and preserves its JSON report as an artifact.

## Append-only and trust boundary
A hash chain detects accidental edits and edits that do not recompute the affected chain. It does **not** prevent a repository writer from rewriting history and recomputing hashes. Git commit history alone is not a cryptographically independent audit anchor. Before operational use, add restricted branch rules and mandatory independent review, signed event envelopes and verified human identity, independently controlled immutable checkpoints, durable storage/retention/backup, replay and concurrent append controls, and an authenticated approval gateway.

No external service, database, hosting or paid provider is introduced by this reference implementation.

## Decision and execution boundary
The ledger records what happened; it does not decide what should happen. It cannot grant permissions, clear an oversight stop, approve a trade/payment/publication, execute tools, merge PRs, deploy code or close a customer-impacting workflow. High-risk approvals remain subject to the separate human approval policy and its currently unimplemented production integration.

## Acceptance and limitations
Unit tests validate synthetic ledger construction, payload and chain tampering detection, duplicate IDs, sequence gaps, timestamp format and human-only event declarations. These tests are not independent security certification or proof of authentic human actions. The event file starts header-only; no historical decision records have been fabricated.
