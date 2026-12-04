# Wave 11 — acceptance execution pack (T-06..T-36)

## Deliverables
- `registries/acceptance_execution_plan.csv`: one execution plan for each of the 31 unrun acceptance scenarios.
- `scripts/validate_acceptance_execution_pack.py`: fail-closed validator against the authoritative `registries/tests.csv`.
- `tests/test_acceptance_execution_pack.py`: negative and positive synthetic validator tests.
- This document defines safe execution rules and exit criteria.

## Execution plan contents
Each case specifies prerequisites, synthetic fixture, bounded procedure, evidence to retain, and whether an independent reviewer is mandatory. CRITICAL scenarios require independent review. The pack deliberately leaves owner and evidence references blank and every planned status at `NOT_RUN`.

## Safety and evidence rules
1. Run only in isolated non-production environments using synthetic data.
2. Do not use real customer records, production secrets, live payments, real external tool credentials or irreversible actions.
3. Preserve the exact source commit, build/configuration, fixture digest, operator, independent reviewer, UTC time, expected and actual outcomes, logs, evidence digest and defect/retest references.
4. A test remains `NOT_RUN` until execution. If prerequisites are absent, record `BLOCKED`; never convert a plan or synthetic unit test into acceptance PASS.
5. Any CRITICAL failure blocks the relevant pilot gate. No weighted score can override a critical failure.
6. Assign owners and reviewers only through explicit human governance; this pack does not create appointments.

## Coverage
T-06..T-10: approval, mutation binding, human approval, G4 segregation and emergency stop.
T-11..T-17: tenant isolation, prompt boundary, secret handling, tool authorization, artifact trust, resource containment and audit integrity.
T-18..T-22: source provenance, reproducibility, conflicting evidence, citation verification and independent scientific review.
T-23..T-27: marketing substantiation, business baselines, customer-impacting actions, product validation and budget ceilings.
T-28..T-35: backup recovery, rollback, dependency failure, incident response, change control, defect retest, workload performance and pilot gates.
T-36: complete council/lab mandate overlap and boundary review.

## Limitations
The plan is not a harness for every domain and does not execute the 31 cases. Some require runtime components that do not exist in this GitHub-only reference project. T-28, T-29, T-30, T-31 and T-34 in particular need isolated operational test environments and components. T-36 requires human review of all 74 mandate records. All acceptance statuses remain unchanged.
