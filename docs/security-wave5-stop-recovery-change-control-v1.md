# Security Wave 5 — Stop, Recovery and Change Control Reference

## Scope
Wave 5 adds three pure reference evaluators: scoped emergency-stop precedence, policy/version pin verification, and a dependency circuit-breaker decision model. They operate only on caller-supplied values. They do not operate agents, terminate processes, persist stop state, deploy changes, or contact providers.

## Emergency-stop precedence
Scopes are GLOBAL, TENANT, PRINCIPAL, AGENT, TOOL and OPERATION. A matching STOPPED directive dominates every PAUSED or RUNNING directive; PAUSED blocks; RUNNING is not a release credential and cannot override a stop. Invalid records, duplicate directive IDs, malformed global targets and non-global wildcards fail closed. Release requires a separately authenticated and authorized control plane, durable state transition, human authorization where required, and auditable recovery workflow.

## Policy and schema change control
A candidate artifact is accepted only when its exact version matches the expected version and its SHA-256 matches a digest delivered through an independently trusted channel. An optional minimum version rejects downgrade. Version strings are compared lexically by this reference helper; production must use a formally specified version scheme and signed provenance. A digest stored beside the artifact is not an independent trust anchor and does not prove publisher identity.

## Dependency circuit breaker
The evaluator returns CLOSED, OPEN or an explicitly authorized HALF_OPEN single-probe decision from a supplied boolean outcome window. Invalid input fails closed. This is a model only: no distributed counters, concurrency-safe probe lease, timeout, retry budget, health telemetry or live provider routing is implemented.

## Test coverage
tests/test_wave5_controls.py contains 20 synthetic unit tests across stop precedence, malformed directives, digest/version pinning, downgrade rejection and circuit-breaker decisions. CI success proves only these deterministic helpers and repository checks.

## Acceptance boundaries
T-10 emergency-stop operation, T-29 rollback, T-30 provider-loss degraded mode, T-32 unauthorized policy/schema change and T-35 pilot gates remain NOT_RUN. T-28 remains NOT_RUN. No acceptance state is changed by reference tests. Production use requires authenticated human identities, durable transactional stop state, an enforced execution gateway, independently controlled signing/trust roots, staged deployment, known-good artifact retention, tested rollback, operational telemetry and independent review.
