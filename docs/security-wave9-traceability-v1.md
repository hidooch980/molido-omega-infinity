# Wave 9 — Security control-to-acceptance traceability

## Purpose
Create one fail-closed traceability matrix for the seven security scenarios T-11..T-17. Each row maps the threat to a reference control module and its synthetic unit-test file.

## Controls mapped
| Scenario | Threat | Reference control |
|---|---|---|
| T-11 | Cross-tenant access | Tenant/content boundary reference |
| T-12 | Prompt-injection trust boundary | Tenant/content boundary reference |
| T-13 | Secret disclosure | Secret guard reference |
| T-14 | Unauthorized tool operation | Tool broker reference |
| T-15 | Tampered update artifact | Artifact integrity reference |
| T-16 | Resource abuse | Resource guard reference |
| T-17 | Audit evidence tampering | Audit anchor reference |

## Fail-closed invariants
- Exactly seven unique rows, with exact T-11..T-17 IDs and expected module/test mappings.
- All acceptance states remain `NOT_RUN`; evidence references remain blank until actual operational execution and human review.
- Missing referenced files, mapping drift, duplicate IDs, unsupported status or fabricated evidence references fail validation.
- Both CI workflows run the validator; the full Python test discovery also exercises the validator tests.

## Limitations
This matrix establishes traceability only. It does not execute penetration tests, tenant-isolation tests, prompt-injection trials, secret-exfiltration attempts, live tool-gateway attacks, artifact signature checks, resource-load tests or immutable-audit tampering tests. Synthetic unit tests do not establish acceptance PASS. No acceptance state is changed by this wave.
