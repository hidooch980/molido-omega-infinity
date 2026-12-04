# Decision Execution Gateway — reference v1

## Purpose
Compose the action-policy and governance-authority evaluators into one final fail-closed pre-dispatch check.

## Ordered checks
1. Canonicalize and hash the exact action request, including actor, risk, target, parameters, version and tool.
2. Reject malformed requests, invalid risk, naive evaluation clocks and non-canonical parameters.
3. Enforce system, agent and tool emergency stops.
4. Enforce actor-to-tool allowlists when supplied.
5. For L3/L4, validate approval count, distinct human declarations, expiry and exact action digest.
6. Revalidate authority, approved role, decision scope, requester separation and independent conflict clearance.
7. Return an explicit reference-only result. No dispatch follows from this result.

## Security invariants
- Deny by default; missing, malformed, ambiguous or mismatched evidence denies.
- Any change to the action request invalidates its approval digest.
- L3 requires one approved distinct approver; L4 requires separate owner and security approvers.
- Emergency stops take precedence.
- No weaker-policy fallback, automatic retry or inferred approval.
- A reference authorization is not an execution permit.

## Production blockers
- No authenticated identity provider or cryptographic actor binding.
- No durable atomic approval consumption or replay protection.
- No external policy enforcement point or tool broker. The code has no callback, subprocess, network or dispatch API.
- No immutable append-only audit store or independent timestamp/checkpoint service.
- No production kill-switch service or tested recovery protocol.
- Public GitHub is not a suitable store for secrets, customer data or private approvals.

## Tests and status
Synthetic tests cover missing approval, action mutation, missing authority, conflict denial, system/agent/tool stops, tool allowlist, L4 dual approval and invalid clocks. These are unit tests only, not T-06..T-36 acceptance evidence.

Status: REFERENCE_ONLY. No tool execution, pilot, deployment or production security claim.
