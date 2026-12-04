# Approval policy reference evaluator

**Status: source implemented and unit-tested as a reference model; not integrated into a product runtime or tool gateway.**

## Purpose

`scripts/approval_policy.py` is a deterministic, fail-closed evaluator for the approval rules proposed in the Molido governance model. It returns an allow/deny decision; it never invokes a tool, changes a customer record, issues a refund, sends a message or persists an approval.

## Enforced by this reference module

- Risk levels L0–L4 are checked explicitly.
- L0–L2 require no human approval under this reference policy.
- L3 requires one valid human approver distinct from the requesting actor.
- L4 requires two distinct human approvers: one `owner_approver` and one `security_approver`.
- Approval is bound to a SHA-256 digest of action ID, actor, risk level, action, target, exact parameters, version and tool ID.
- Any change to a bound field invalidates the approval.
- Reuse of the same approval-record identifier within one evaluation is rejected, even when two different approver identities are supplied.
- Approval expiry and evaluation time must be timezone-aware.
- System, actor and tool kill-switch identifiers deny the request.
- An optional actor-to-tool capability map can deny tools outside the actor's allowlist.
- Invalid or non-canonical JSON parameters fail closed.

## Required integration work

This is not yet a security boundary. A future application runtime must:
1. Authenticate the human approver independently; the `is_human` field here is only input data.
2. Store approval records in a protected, auditable store and prevent replay.
3. Enforce the decision immediately before the tool executes, not only when the request is drafted.
4. Bind the approval to the actual tool payload and re-check the digest at execution time.
5. Protect kill-switch state against unauthorized modification and define authorized recovery.
6. Enforce identity, tenant isolation, tool permissions, rate limits and audit retention outside this module.
7. Add integration, concurrency, replay, tampering and penetration tests in an isolated runtime.

## Verification

Run:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The approval-policy unit tests cover L2 no-approval behavior, L3 approval requirements, self-approval denial, parameter/target/tool/version drift invalidation, expiry, L4 dual approval, duplicate approver and approval-record identities, system/actor/tool emergency stops, tool capability, human-identity flag, timezone handling, invalid risk levels and non-finite parameters.

Passing these unit tests proves only the reference function's behavior. It does not mark acceptance cases T-06 through T-17 as passed and does not authorize production actions.
