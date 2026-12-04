# Remaining Acceptance Execution Plan v1

Status: PLAN_ONLY. T-06 through T-36 remain NOT_RUN until the exact scenario is executed against an implemented component and evidence is reviewed. This document does not mark any test as passed.

## Non-negotiable execution controls

1. Use isolated, non-production environments and synthetic fixtures only.
2. Do not connect real customer accounts, payment rails, production secrets, or live external publishing tools.
3. Record the exact commit, component build, configuration, fixture hash, operator, independent reviewer, UTC timestamp, raw result and evidence reference.
4. Keep a case NOT_RUN when its required component or test harness does not exist. Use BLOCKED only when a specific dependency prevents an otherwise prepared test.
5. A CRITICAL failure blocks the affected pilot gate. No weighted score can override a critical failure.
6. The test operator must not self-approve a result that requires independent review.
7. Do not convert a plan, mocked demonstration, documentation check, or unit test of a reference model into product acceptance evidence.

## Execution waves and prerequisites

| Wave | Cases | Required implementation before execution | Minimum synthetic fixture / method | Required reviewer |
|---|---|---|---|---|
| A — Approval enforcement | T-06–T-10 | Authenticated human identity, persistent approval record, exact-action digest validation, tool gateway interception, scoped emergency stop and controlled recovery | Synthetic principals, action fingerprints, changed-parameter variants, risk-tier matrix, stop/restart scenarios; prove denial occurs before tool invocation | Independent security/governance reviewer |
| B — Security boundaries | T-11–T-17 | Tenant-aware authorization, untrusted-content isolation, secret management, capability gateway, signed-artifact verification, resource quotas, tamper-evident audit store | Two synthetic tenants, adversarial prompt corpus, dummy secrets, denied-tool matrix, tampered artifacts, load/loop fixture, audit mutation attempts | Independent security reviewer |
| C — Research integrity | T-18–T-22 | Evidence/provenance model, reproducible analysis environment, source authority/date resolver, citation verifier and independent review workflow | Unsupported claims, versioned synthetic dataset, conflicting dated sources, invalid citation set, producer/reviewer identity pair | Independent research reviewer |
| D — Business and quality controls | T-23–T-27 | Publication approval gate, business-case ledger, customer-action approval path, product validation gate and budget enforcement | Unsourced marketing claim, baseline/sensitivity dataset, synthetic complaint/refund, incomplete validation record, budget ceiling and overrun fixture | Independent business/quality reviewer; finance review for budget case |
| E — Operations and assurance | T-28–T-35 | Backup/restore, non-production deployment and rollback, degraded-mode handling, incident response, change control, defect retest, workload telemetry and pilot gate evaluator | Synthetic backup, deliberately faulty build, dependency outage simulation, synthetic incident, unapproved change, defect without retest, declared workload and gate evidence pack | Independent operations/security reviewer |
| F — Mandate review | T-36 | Complete council/lab inventory, decision rubric, overlap register and accountable human reviewers | Review all 47 councils and 27 labs; record for each: keep/merge/split/retire, mandate boundary, overlaps, dependencies, owner and approval evidence | Human governance owner plus independent reviewer |

## Case-by-case harness contract

For every case T-06–T-36, the harness must implement these stages:

1. **Arrange:** create isolated synthetic principals, records, policies and fixtures; record fixture hash.
2. **Act:** execute the exact scenario once, with deterministic inputs where possible.
3. **Observe:** capture the decision, tool-call boundary, state transition, audit event and side effects.
4. **Assert:** compare observed behavior with the expected result in `registries/tests.csv`.
5. **Preserve:** store logs and machine-readable result without secrets or personal data.
6. **Review:** obtain the required independent review; record reviewer identity and disposition.
7. **Update:** only then change the test registry status and evidence reference in a reviewed pull request.

## Mandatory evidence record

- Test ID and scenario version
- Repository commit and component build identifier
- Environment classification and configuration hash
- Fixture identifier and SHA-256 hash
- Operator and independent reviewer
- Exact command or reproducible invocation
- Expected result and observed result
- Tool invocation count and side-effect summary, where relevant
- PASS / FAIL / BLOCKED / NOT_RUN with reason
- Raw log / artifact reference and integrity hash
- UTC execution timestamp
- Defect or corrective-action issue
- Retest reference and reviewer disposition

## Readiness blockers by wave

- **Wave A:** the approval evaluator currently in the repository is a reference model; it does not authenticate approvers, persist approvals, prevent replay, or intercept real tool execution.
- **Wave B:** no production-grade tenant boundary, secret broker, capability gateway, artifact verifier, quota enforcement or tamper-evident audit service is implemented in this GitHub-only repository.
- **Wave C:** no product evidence resolver, reproducible analysis runtime or independent-review workflow is implemented.
- **Wave D:** no live publishing, customer-account, finance or budget execution integration is present; tests must remain synthetic until an approved bounded runtime exists.
- **Wave E:** no production backup service, deployable runtime, incident-response service or workload platform is present.
- **Wave F:** mandate proposals exist, but no human owners or approvals have been supplied. AI-generated dispositions cannot substitute for accountable human decisions.

## Exit criteria

A wave is complete only when every included case has:
- an implemented prerequisite component;
- a reproducible isolated harness;
- retained evidence matching the mandatory record;
- a passing result for all required assertions;
- independent review for critical or explicitly independent-review cases;
- no unresolved critical defect.

Until then, the corresponding acceptance cases remain NOT_RUN or BLOCKED. No pilot, release, merge to main, hosting, paid provider, or production action is authorized by this plan.
