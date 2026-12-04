# Security Wave 4 — resource limits, registry integrity and audit anchors

Snapshot: 2026-12-04. These are deterministic reference checks, not an always-on enforcement service.

## Resource and rate guard

`scripts/resource_guard_reference.py` evaluates a supplied usage snapshot against explicit ceilings for request count per window, concurrent work, input bytes, output bytes and estimated cost units. Invalid values, booleans masquerading as integers, negative counters and disabled zero limits fail closed.

The evaluator is deliberately pure: it does not own counters, identify tenants, serialize concurrent updates, meter actual provider usage, cancel running jobs or enforce limits at an API boundary. Concurrent production enforcement requires an authenticated tenant key, atomic shared counters, bounded queueing, trusted monotonic time, hard cancellation and alerting. The returned ALLOW is reference-only.

## Registry snapshot integrity

`scripts/registry_integrity_reference.py` checks caller-supplied CSV bytes against a canonical SHA-256 digest, exact header order, row shape and unique nonblank keys.

The expected digest must be obtained from an independently trusted source. A checksum stored beside a registry in the same writable repository is not an authenticity guarantee. This verifier does not sign commits, protect branch settings, prevent a privileged writer from replacing both data and digest, or enforce runtime authorization from registry contents.

## External audit checkpoint

`scripts/audit_anchor_reference.py` compares evidence bytes with an independently retained expected SHA-256 anchor. This can detect mismatch only when the expected anchor is genuinely held outside the evidence writer's control. It does not create an immutable log, trusted timestamp, signature, independent auditor or external storage.

## Validation and acceptance

- New synthetic tests exercise quota boundaries, malformed counters, registry digest/schema/row corruption and checkpoint mismatch.
- Documentation validation requires the Wave 4 source, tests and this document.
- T-16 resource abuse and T-17 audit-log alteration remain `NOT_RUN`; helper unit tests are not acceptance-level abuse exercises.
- T-32 policy/schema tampering and T-34 workload performance also remain `NOT_RUN`.
- No acceptance status is changed by this wave.
- No persistent quota service, distributed lock, external monitoring, off-repository anchor, signing key, paid service or production runtime was introduced.
