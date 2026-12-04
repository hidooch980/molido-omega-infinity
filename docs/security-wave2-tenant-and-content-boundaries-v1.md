# Security Wave 2 — Tenant and Content Trust Boundaries

Date: 2026-12-04  
Status: REFERENCE IMPLEMENTATION / SYNTHETIC TESTS ONLY. T-11 and T-12 remain NOT_RUN.

## Scope delivered

- `scripts/security_boundary_reference.py`: pure fail-closed tenant-scope and content-source partition reference.
- `tests/test_security_boundary_reference.py`: negative tests for cross-tenant access, unauthenticated/inactive principals, missing permissions, wildcard grants, malformed identity/action, and untrusted content classification.
- These tests are synthetic and do not alter the acceptance register.

## Tenant-scope reference

The evaluator denies missing identities/resources, unauthenticated or inactive principals, tenant mismatch, missing exact permissions, wildcard permissions and malformed action strings. An exact match returns `ALLOW_REFERENCE`, deliberately not an execution permit.

Critical limitation: `Principal.authenticated` is caller-supplied data in this pure Python reference. There is no identity provider, signed token validation, tenant-aware database, row-level security, API middleware, object storage policy or runtime enforcement. A caller could fabricate a Principal object. Therefore this code does not establish tenant isolation.

Production prerequisites:
1. Authenticate subject and tenant claims from a trusted issuer.
2. Bind tenant identity to the authenticated session; never trust a request-body tenant selector.
3. Enforce tenant scope in every repository/data query and object access path.
4. Add database-level row/object isolation as defense in depth.
5. Test reads, writes, search, exports, caches, background jobs and indirect object references.
6. Verify denial leaks no content, metadata, timing-sensitive identifiers or side effects.

## Content trust partition

The reference partitions trusted policy text from user input, retrieved content and tool output. Untrusted sources are never capability authorities; unknown labels are rejected. This is a data-classification boundary only.

Critical limitation: this module does not construct an LLM prompt, enforce model instruction hierarchy, inspect model behavior, or intercept tool calls. Prompt injection cannot be solved by labelling alone.

Production prerequisites:
1. Keep policy and capability grants in code/config controlled by trusted operators, not retrieved text.
2. Treat user input, retrieved documents, web pages, tool output and memory as untrusted data.
3. Have the tool broker independently authorize every proposed call against authenticated actor, task, exact tool and operation scope.
4. Minimize tools and data exposed to each model turn.
5. Require human approval for sensitive actions and bind approval to immutable action parameters.
6. Test indirect prompt injection, multi-hop retrieval, encoded payloads, multilingual content and tool-output injection.
7. Record denied calls and prove no side effect occurred.

## Security invariants

- Tenant equality and exact permission are necessary for the reference allow result.
- Missing or ambiguous identity/scope fails closed.
- Wildcard permissions are rejected.
- Untrusted content never grants capabilities.
- A reference allow result must never directly trigger an external action.
- T-11 and T-12 remain NOT_RUN until runtime enforcement and independent evidence exist.

## CI

The repository's control-plane workflow discovers `tests/test_*.py`; these tests are included automatically. A successful CI run proves only these deterministic Python tests and repository checks passed. It is not penetration testing or production acceptance.
