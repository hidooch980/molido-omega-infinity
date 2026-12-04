# Responsibility assignment register — v1

## Purpose
This register provides one explicit RACI decision slot for every council, lab, motor, command group, oversight office and governance layer currently in the catalogues.

## Current state
- 277 governed entities are listed.
- Every row is `PENDING_HUMAN_REVIEW`.
- All role assignment fields are intentionally blank.
- No person, role, owner, approval or authority is inferred or fabricated.
- This is a decision worksheet, not an active org chart or delegation of authority.

## Assignment rules
1. Exactly one accountable role (A) must be selected for each entity before approval.
2. One or more responsible roles (R) may be selected; the accountable role must not be silently substituted for execution capacity.
3. Consulted (C) and informed (I) roles are optional but must have a documented reason when used for sensitive decisions.
4. Role IDs must exist in `registries/roles.csv`; free-text names are not accepted as identity proof.
5. The role itself must be approved and its human owner separately reconciled before activation.
6. An oversight office cannot be accountable for the operational activity it independently audits; independence conflicts require explicit review.
7. No row may become approved or active through a CSV status edit alone. Human review and evidence are required.

## Risk boundary
This register does not grant tool permissions, approve spending, authorize publishing, deploy agents, or enable customer-impacting actions. L3/L4 actions remain subject to the separate human-approval policy and its currently unimplemented production gateway.

## Next review
Review in dependency order: governance layers and command groups; oversight independence; councils and labs; motor specifications. Then reconcile role identities and human owners. Keep every unresolved row pending.
