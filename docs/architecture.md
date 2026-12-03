# Logical architecture

## Planes
- Experience: human interface, request intake and approval UX.
- Intelligence: research, planning, retrieval, model routing and synthesis.
- Orchestration: task decomposition, workflow state, delegation and budgets.
- Policy: identity, authorization, risk scoring, approval binding and stop controls.
- Execution: isolated tools and bounded workers.
- Data: tenant-scoped business data, knowledge stores and retention.
- Assurance: evaluation, audit, evidence ledger, observability and recovery.

## Mandatory flow
Request → classify data and risk → authorize → plan → execute bounded work → validate output → independent check where required → human approval for sensitive action → execute approved side effect → reconcile result → record evidence.

Model-generated text never becomes authorization by itself. Retrieved documents are untrusted data, not executable policy. Tool permissions are enforced outside the model. Separate tenant context and secrets.

No runtime, database, hosting provider, model provider or paid service is selected here. Select technology only after requirements, threat model, cost model, data residency and exit strategy are assessed.

Define service objectives only after workload baseline exists. Require backups, restore drills, idempotency, bounded retries, dead-letter handling, graceful degradation, dependency timeouts and rollback plans before production use.
