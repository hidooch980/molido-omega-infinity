# Implementation completion register

Snapshot: 2026-12-04. This register distinguishes repository checks from product acceptance. A row is complete only when its exit evidence is linked and independently reviewable.

## Completion gates

| Gate | Exit condition | Current state |
|---|---|---|
| G0 — Repository integrity | All nine registries parse; expected counts, headers, row widths and primary IDs validate | PASS in CI on current reviewed PR branch; see STATUS.md for the exact latest run and commit |
| G1 — Design catalogue integrity | Every role, council, motor, lab and control has a non-placeholder title, mandate, owner, dependencies and measurable outcome where applicable | BLOCKED — see backlog |
| G2 — Executable specifications | Every critical capability has input/output contracts, permissions, failure behavior, cost boundary and rollback | BLOCKED — 128 motor slots remain unspecified; 20 named motors have unapproved draft contracts |
| G3 — Runtime implementation | Bounded implementation exists with least-privilege controls and auditable state transitions | NOT IMPLEMENTED |
| G4 — Acceptance and independent assurance | Acceptance cases run against implementation, evidence retained, independent reviewer signs off | PARTIAL — 5 of 36 registry/governance cases have CI evidence; 31 remain NOT_RUN; independent assurance not performed |
| G5 — Pilot / production | Human authorization, operational readiness, recovery and release criteria satisfied | NOT APPROVED |

## Verified repository baseline

- 500 role IDs across 20 command areas, 25 slots per area.
- 493 role titles are fresh business-first proposals marked PROPOSED_DRAFT_UNAPPROVED; seven named role mappings are preserved but still require identity reconciliation. The original historical title list was not recoverable.
- All 500 role records currently lack a named accountable owner; the read-only audit counts 798 blank ownership fields across roles, councils, motors, labs, commands, governance and acceptance tests.
- Eight command group and fifteen oversight office charters are drafted in `docs/command-oversight-charters-v1.md`; none is staffed, approved or active.
- 47 council records remain in DRAFT_OVERLAP_REVIEW; draft mandate/non-goal proposals and 12 overlap clusters are documented in `docs/council-lab-mandate-proposal-v1.md`, but no human review or approval has occurred.
- 27 lab/centre records include 25 draft entries and two reserved placeholders.
- 148 motor records include 128 SLOT_UNSPECIFIED slots and 20 SPECIFICATION_DRAFT_UNAPPROVED contracts. The 20 drafts are inactive and have no owner or linked acceptance test.
- 36 acceptance-test definitions: T-01 through T-05 have evidence-backed PASS; T-06 through T-36 remain NOT_RUN. The first five cover registry integrity and synthetic governance-rule validators only, not product runtime acceptance.
- The 47 council and 27 lab records now reference T-36, the dedicated mandate-overlap review case. The audit enforces that all test_id references resolve to the acceptance register; this does not mean the mandate reviews themselves have been performed.
- The 75 Python unit tests check repository structure, referential integrity, synthetic rule helpers, reference-only approval/conflict/ledger/audit logic and assignment metrics. They do not execute product-runtime acceptance scenarios. They do not execute the remaining 31 product acceptance scenarios or prove enforcement at a tool gateway.

## Approval policy reference

- `scripts/approval_policy.py` provides a deterministic, fail-closed decision evaluator with exact-action digest binding, L3 human approval, L4 dual approval, expiry, tool allowlist and emergency-stop checks.
- Eleven unit tests pass for this reference model. It does not authenticate approvers, persist approvals, prevent replay or intercept tool execution; production integration and security review remain NOT IMPLEMENTED.

## Prioritized backlog

### P0 — Evidence and catalogue integrity
1. Review and approve or revise the 493 newly proposed role titles. They are not represented as the historical source or as approved decisions.
2. Reconcile the seven named role IDs against the canonical role-to-ID decision record; preserve the unresolved mapping for any role without an approved ID.
3. Assign accountable human owners to roles, commands, oversight and test cases. Do not populate owner fields with AI role names as if they were human approvals.
4. Verify T-36 remains linked and execute the council/lab mandate review with accountable human reviewers.
5. Review the 47 council mandates and 27 lab/centre missions for duplication, scope conflict and missing boundaries.

### P1 — Motor specifications
For each of the 148 motor entries, define unique purpose and non-goals; trigger and input schema; output schema and evidence requirements; allowed tools, data classification and permission ceiling; dependencies and failure behavior; latency/resource/cost budget; test cases, owner and rollback behavior.

The 128 unspecified slots should not be activated. The 20 proposed contracts remain SPECIFICATION_DRAFT_UNAPPROVED and inactive until reviewed, assigned owners and linked to acceptance tests.

### P2 — Executable governance and security
Implement only after a bounded runtime is selected and approved: approval binding to exact action parameters and expiry; self-approval denial; tool gateway and least-privilege capability checks; tenant/data isolation; immutable or tamper-evident audit records; secret isolation; kill switch and authorized recovery; resource ceilings and budget enforcement.

The current GitHub-only repository has no always-on agent runtime or transactional application database. GitHub Actions jobs are ephemeral and are not a substitute for that runtime.

### P3 — Acceptance and assurance
1. Build fixtures and executable harnesses for each acceptance case.
2. Record command, commit, environment, result, raw evidence and reviewer.
3. Run security and failure-mode tests only in isolated, non-production conditions.
4. Keep NOT_RUN until the exact scenario has passed with evidence.
5. Require independent review for critical security, financial, privacy and production gates.

### P4 — Governance hardening
- Verify branch protection and required review settings using repository owner access.
- Add named CODEOWNERS only after real reviewers are designated.
- Pin every third-party workflow action to a verified immutable commit SHA.
- Keep secrets out of public repository files, logs, artifacts and untrusted pull-request workflows.

## Completion policy

- PASS is evidence-backed, never inferred from a green documentation workflow.
- DESIGNED means a written design exists; it does not mean implemented.
- SOURCE_IMPLEMENTED means code exists; it does not mean CI built or tested it.
- CI_TESTED means the exact workflow and commit passed the named checks.
- INDEPENDENTLY_AUDITED requires a reviewer independent from the producer and traceable evidence.
- PILOT_APPROVED and PRODUCTION_APPROVED require explicit human authorization.

No merge to main, public release, hosting, domain, VPS, external provider, paid service or irreversible operation is authorized by this document.
