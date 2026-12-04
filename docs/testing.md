# Verification plan

## Test families
Registry integrity; governance and approval binding; security and tenant isolation; scientific provenance and reproducibility; business validation and unit economics; software quality and regression; operational backup, restore, incident containment and cost limits.

## Acceptance catalogue
The authoritative 36-case catalogue, with explicit scenarios, pass criteria, severity and execution safeguards, is maintained in [acceptance-test-catalog.md](acceptance-test-catalog.md). The machine-readable register is [../registries/tests.csv](../registries/tests.csv).

## Execution policy
- Use isolated non-production environments and synthetic data only.
- Record commit, artifact version, configuration, operator, independent reviewer, inputs, expected and actual results, logs and evidence references.
- Use PASS, FAIL, BLOCKED or NOT_RUN. A test is not PASS until executed and supported by evidence.
- Any CRITICAL failure blocks the affected pilot gate. A weighted score cannot override a critical security, privacy, legal or approval failure.
- Never use live payments, production secrets, real customer records or irreversible actions in test fixtures.

## Current execution state
The register contains 36 cases. T-01 through T-05 have CI-backed evidence for registry parsing and synthetic rule helpers only; T-06 through T-36 remain NOT_RUN. Static registry/documentation CI does not execute product acceptance scenarios. Components not yet implemented must remain BLOCKED or NOT_RUN rather than being represented as successful simulations.
