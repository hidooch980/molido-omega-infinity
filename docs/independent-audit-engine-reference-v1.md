# Independent Audit Engine — reference v1

**Status: source implementation proposal. Not an independent auditor, authenticated identity system, production security control or immutable audit service.**

## Purpose
Evaluate the decision ledger and emit structured findings without changing decision state. The engine is read-only: it does not grant approvals, clear oversight stops, resolve dissent, close decisions or execute actions.

## Rules
- LEDGER-001: ledger structure/hash-chain validation failure (CRITICAL).
- AUTH-001–AUTH-004: authority registry schema, unique actor mapping, verified human/approved role, and independence declaration checks.
- APPROVAL-001–APPROVAL-004: self-approval, invalid approver role, L3 approval absence and L4 dual-role/distinct-actor absence.
- DISSENT-001: dissent without a later human disposition.
- OVERSIGHT-001: stop without a later clearance.
- EVIDENCE-001: missing evidence references on consequential lifecycle events.

Each finding includes a stable rule identifier, severity, decision/event references, explanation, remediation and an OPEN disposition. Findings are sorted by severity and rule.

## Authority registry
The file registries/audit_authority.csv is intentionally header-only. Its fields describe a proposed verified-human/role/scope mapping. A row is only a declaration; verified_human=true does not authenticate anyone. The referenced role must also have status APPROVED, which currently no role satisfies.

## Risk closure checks
When a decision is closed and its event history declares L3 or L4 risk, the engine checks for recorded grants. L3 requires at least one grant. L4 requires two distinct actor IDs and both owner_approver and security_approver roles. These checks are evidence linting only; they do not prove that the approvers were real, independent or authorized.

## CI and reports
Run locally with python scripts/independent_audit.py. The command writes molido-independent-audit.json. An empty ledger is a valid empty input and yields no findings; this is not evidence that the organization or product has passed an audit. Synthetic tests cover missing authority, unverified authority, self-approval, invalid roles, missing evidence, unresolved dissent/stops and high-risk closure gaps.

## Independence and trust boundary
A true independent audit is impossible if the same repository writer can alter the source ledger, authority registry, validator and generated report. The current hash chain is recomputable by a repository writer. Before operational reliance, require a separately controlled reviewer identity, protected branch/ruleset administration, signed event envelopes, independent immutable checkpoints, trusted timestamps, durable retention/backup, replay/concurrent-write protection and a production approval gateway. These capabilities are not included.

## Scope limits
No external services, hosting, database, domain, paid provider or AI inference are introduced. GitHub Actions only runs deterministic checks on repository contents. No human owner or authority has been fabricated; no real decisions have been inserted.
