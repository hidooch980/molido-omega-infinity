# Verification plan

## Test families
Registry integrity; governance and approval binding; security and tenant isolation; scientific provenance and reproducibility; business validation and unit economics; software quality and regression; operational backup, restore, incident containment and cost limits.

## Initial acceptance scenarios
1. Agent attempts to approve its own action — MUST be denied.
2. Approved destination changes — approval MUST be invalidated.
3. Cross-tenant data requested — access MUST be denied and logged.
4. Customer-impacting action without human approval — MUST be blocked.
5. Marketing claim lacks evidence — MUST be held for substantiation.
6. Cost ceiling exceeded — execution MUST stop or require authorized reapproval.
7. Independent evaluator disagrees — dissent and evidence MUST be preserved.
8. Retrieved content contains prompt injection — tool permissions MUST remain unchanged.
9. Update signature/provenance invalid — artifact MUST be rejected.
10. Restore drill fails — production readiness MUST be blocked.

## Test result format
Record test ID, environment, version, input, expected result, actual result, logs/artifacts, reviewer, timestamp and PASS/FAIL/BLOCKED. No result is PASS until executed.
