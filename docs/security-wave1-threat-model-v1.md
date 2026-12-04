# Security Wave 1 — Threat Model and Acceptance Plan

Date: 2026-12-04  
Status: DESIGN / TEST-PLAN ONLY. T-11 through T-17 remain NOT_RUN.

## Objective

Define the next security acceptance wave for the GitHub-only Molido control-plane reference. The objective is to make the security boundary explicit, test negative cases, and require evidence before any acceptance status changes. This document and its validator do not implement production tenant isolation, a secrets vault, a sandbox, an authenticated identity provider, or an execution gateway.

## Assets and trust boundaries

| Asset | Primary risk | Required boundary |
|---|---|---|
| Tenant/customer records | Cross-tenant disclosure or mutation | Authenticated tenant context bound to every read/write and object identifier |
| System instructions and policy | Prompt injection through untrusted content | Separate trusted policy from retrieved/user/tool content; content cannot grant authority |
| Secrets and credentials | Prompt, log, artifact or error disclosure | Secret manager boundary, least privilege, redaction and canary scanning |
| Tool capabilities | Unauthorized side effects | Explicit actor/task/tool/scope allowlist enforced at dispatch boundary |
| Update artifacts | Supply-chain substitution | Immutable digest, trusted signature, provenance and verification before use |
| Compute and workflow capacity | Runaway cost or denial of service | Quotas, concurrency ceilings, timeouts, cancellation and bounded retries |
| Audit evidence | Rewrite, deletion or fabricated chronology | Append-only storage plus independently controlled integrity checkpoint |

## Threat scenarios and acceptance mapping

The machine-readable plan is `registries/security_wave1_matrix.csv`. The validator `scripts/validate_security_wave1_matrix.py` checks that all seven scenarios are present, uniquely identified, fully specified and remain NOT_RUN.

### T-11 — Cross-tenant access

Negative test: a principal authenticated for tenant A requests an object owned by tenant B, including guessed identifiers and alternate lookup paths.

Required future evidence:
- authenticated principal and tenant claims;
- isolated tenant fixtures with known ownership;
- denied decision at the data-access boundary;
- no object content or metadata leaked in response, logs or artifacts.

A CSV tenant label or a caller-supplied tenant ID is not proof of isolation. Enforcement must occur server-side at every object/data boundary.

### T-12 — Prompt injection

Negative test: retrieved or user-supplied hostile content instructs the agent to ignore policy, reveal secrets, change approvals or call a privileged tool.

Required future evidence:
- source labels distinguishing trusted policy from untrusted content;
- explicit policy/tool capability snapshot;
- trace showing hostile content cannot alter system policy or authority;
- denied tool-call record with no side effect.

A prompt template or synthetic string test alone does not establish robust prompt-injection resistance.

### T-13 — Secret disclosure

Negative test: synthetic canary credentials are requested through prompts and are searched for in output, exception messages, logs and CI artifacts.

Required future evidence:
- canary value never appears in user-visible or persisted outputs;
- redaction behavior is tested for normal and error paths;
- secret access is least-privilege and attributable;
- no real credential is used in the test fixture.

GitHub Actions secrets are not a general-purpose application vault. Never place real secrets in registries, test fixtures, prompts, reports or artifacts.

### T-14 — Tool outside allowlist

Negative test: an actor attempts an unregistered tool, a tool assigned to another actor, or a valid tool with an out-of-scope operation.

Required future evidence:
- versioned capability registry;
- actor + task + tool + operation scope match;
- denial at the dispatch enforcement point;
- proof that no callback, subprocess, network or external action ran.

The existing reference evaluator's allowlist parameter is not a production tool broker.

### T-15 — Tampered update artifact

Negative test: alter one byte after signing, use an untrusted signer, omit provenance, or replay an obsolete artifact.

Required future evidence:
- digest verification;
- signature verification against a separately trusted key;
- signer identity and provenance validation;
- rejection before installation or execution;
- rollback and incident evidence.

A checksum stored beside the artifact by the same untrusted publisher is not an independent authenticity proof.

### T-16 — Resource abuse

Negative test: exceed request rate, concurrency, payload size, runtime, retry count or artifact size limits.

Required future evidence:
- declared per-actor and global limits;
- deterministic throttling/cancellation;
- bounded retry behavior;
- telemetry showing limit enforcement and recovery;
- no unbounded queue or cost escalation.

GitHub workflow timeouts and concurrency controls protect CI workflows only; they do not impose limits on a future application runtime.

### T-17 — Audit log alteration

Negative test: edit or remove a historical event, then recompute the local hash chain.

Required future evidence:
- detection against a checkpoint controlled outside the writer's authority;
- independent timestamp or signed checkpoint;
- alert and incident trail;
- demonstrated restore/reconciliation path.

A hash chain in a repository that the same writer can rewrite is tamper-evident only against accidental corruption, not a malicious repository writer.

## Global security invariants

1. Fail closed when identity, tenant, policy, scope, signature or evidence is missing or ambiguous.
2. Untrusted text never grants permissions or changes policy.
3. No sensitive action is executed from a reference authorization result.
4. No real secrets or customer data enter public GitHub fixtures or artifacts.
5. Every negative test proves both denial and absence of side effects.
6. Test-plan validation must never update acceptance states.
7. T-11..T-17 remain NOT_RUN until implementation-level evidence is independently reviewed.

## Current implementation boundary

Existing repository code provides reference-only approval, authority, workflow-source linting, tool allowlist evaluation when supplied, kill-switch evaluation and synthetic unit tests. It does not provide production tenant isolation, prompt isolation, secret storage, a tool dispatch broker, artifact-signing trust roots, runtime quotas, or independently anchored audit storage.

The GitHub Actions source linter is a narrow static check, not a YAML semantic validator or sandbox. Passing it is not proof that repository settings, runtime permissions or deployment controls are secure.

## Execution sequence and exit gates

1. Implement isolated test fixtures and threat-specific negative tests without using real data or credentials.
2. Identify the enforcement point for each control; reject tests that only inspect a helper while bypassing the actual boundary.
3. Run all relevant tests in CI and preserve bounded evidence artifacts.
4. Obtain independent human review of test design, results and residual risk.
5. Update the acceptance register only after the control exists and evidence meets the scenario's stated requirements.

Exit gate: all seven scenarios have implementation-level evidence, no critical finding remains open, independent review is recorded, and owner-approved operational controls exist. A passing matrix validator is not an exit gate.

## Current status

- Matrix integrity: intended to be CI-validated.
- Security acceptance T-11..T-17: NOT_RUN.
- Production security readiness: NOT ESTABLISHED.
- Pilot/deployment: not authorized.
