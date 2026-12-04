# Security baseline

## Threat model
Prompt injection, tool abuse, excessive agent permissions, cross-tenant leakage, secrets exposure, RAG/data poisoning, model hallucination, unsafe code execution, supply-chain compromise, dependency vulnerabilities, malicious updates, insider misuse, denial of service and audit tampering.

## Required controls
1. Unique identity per actor/service and short-lived credentials.
2. Least privilege, scoped tools and explicit delegation.
3. Tool gateway for external side effects; agents do not call sensitive tools directly.
4. Human approval for G3/G4 and exact approval binding.
5. Tenant isolation enforced server-side, never only in prompts.
6. Data classification, minimization and encryption in transit/at rest where supported.
7. Secrets stored outside prompts, source code and logs.
8. Sandboxed execution for untrusted code and artifacts.
9. Input/output validation and policy checks before tool execution.
10. Tamper-evident audit trail for material actions.
11. Dependency pinning, provenance, SBOM and artifact integrity checks.
12. Backups, restore tests, incident response and kill switch.
13. Model and retrieval source provenance; poisoning resistance.
14. Rate, budget and resource limits.
15. Security review independent from the producer.

## GitHub Actions workflow source guardrails

`scripts/audit_workflow_security.py` statically checks the repository workflow YAML for explicit read-only permissions, prohibited `pull_request_target`, immutable 40-character action commit pins, disabled checkout credential persistence, pull-request secret references, concurrency groups, job timeouts and bounded artifact retention. It runs in both repository validation workflows and its JSON report is preserved by the control-plane workflow.

This is a narrow static policy linter. It does not parse every YAML semantic, verify effective GitHub repository/ruleset settings, inspect third-party action internals, scan dependencies, or replace SAST, secret scanning, provenance verification, fuzzing or penetration testing.

## Hard stops
Confirmed unauthorized access, cross-tenant exposure, secret leak, unapproved external side effect, integrity failure or critical exploitable vulnerability blocks the affected release.

## Incident process
Detect → contain → preserve evidence → assess scope → notify authorized stakeholders → eradicate → recover → validate → post-incident review. Legal notification duties require jurisdiction-specific counsel.

This is a baseline specification, not a penetration-test result, certification or proof of deployed controls.
