# Decision conflict resolution protocol — reference v1

**Status: design/reference implementation only. Not an approved delegation of authority and not a production decision service.**

## Purpose

Provide a repeatable way to classify contradictory council, command, laboratory or oversight recommendations without inventing authority, erasing dissent, or allowing an AI process to approve consequential actions.

## Required proposal record

Each proposal must identify:
- a unique proposal ID and shared decision key;
- the explicit authority scope and non-negative precedence rank;
- a recommendation (not an executable command);
- risk level L0–L4;
- one or more evidence references;
- whether dissent has been recorded;
- whether an oversight stop is active.

The evaluator accepts structured proposals only. It does not infer a council's authority from its title or assume that a higher numeric rank is legitimate. Authority scopes and ranks must be approved and maintained by human governance before this model can be used operationally.

## Deterministic resolution order

1. **Validate input.** Missing identity, duplicate proposal IDs, mixed decision keys, unknown risk levels or invalid ranks fail closed.
2. **Respect oversight stops.** Any active oversight stop blocks the decision. Only an independent, authorized human review can clear it.
3. **Require evidence.** Missing or malformed evidence holds the decision; confidence scores or popularity cannot substitute for evidence.
4. **Preserve agreement and dissent.** Matching recommendations are classified as consistent, but recorded dissent still requires human disposition.
5. **Escalate high risk.** Any disagreement involving L3 or L4 goes to authorized human decision-makers. No automated rank can settle it.
6. **Apply narrow precedence only where safe.** For L0–L2 disagreements, a strictly higher rank may identify a *recommendation only* when all proposals share the same explicitly approved authority scope, evidence is present, and no dissent or stop remains.
7. **Escalate ambiguity.** Equal rank, cross-scope disagreement, unresolved dissent or unclear authority is escalated with all positions retained.

## Output states

| State | Meaning | Permitted next step |
|---|---|---|
| INVALID_INPUT | Proposal set is malformed or inconsistent | Correct source record; no decision |
| BLOCKED_OVERSIGHT_STOP | Independent stop is active | Independent human review and documented clearance |
| HOLD_INSUFFICIENT_EVIDENCE | At least one proposal lacks evidence | Collect/verify evidence and rerun |
| CONSISTENT_RECOMMENDATION | Recommendations agree | Record agreement; separate approval gates still apply |
| PRECEDENCE_RECOMMENDATION_ONLY | Narrow L0–L2 precedence identifies a lead recommendation | Human review; never auto-approve or execute |
| HUMAN_ESCALATION | Authority, risk, dissent or recommendations conflict | Authorized human decision with reasons and dissent record |

## Human decision record

A human disposition, stored separately from this reference evaluator, should record:
- decision ID, exact proposal set and immutable evidence references;
- decision-maker identity, verified authority and conflict-of-interest declaration;
- chosen outcome, rationale, rejected alternatives and dissent disposition;
- risk level, approval requirements, expiry/review date and rollback conditions;
- independent oversight clearance where a stop was raised.

L3 actions require the existing human approval gate; L4 requires the defined dual-human approval roles. The current approval evaluator is itself reference-only and is not connected to a production gateway.

## Prohibitions and limitations

- No automatic merge, deployment, publication, payment, trade, purchase, deletion, external communication or customer-impacting action.
- No rank may override a security, privacy, legal, safety or independent oversight stop.
- No council, lab, command or oversight office is considered staffed, approved or active by this document.
- This module has no identity authentication, persistence, immutable audit log, authorization gateway or anti-replay protection.
- Unit tests validate deterministic classification only; they do not prove governance legitimacy, independence, legal compliance or production security.

## Acceptance checks

The reference tests cover malformed input, duplicate IDs, missing evidence, oversight stops, consistent recommendations, high-risk escalation, strict precedence, equal-rank and cross-scope ambiguity, and dissent preservation. Production acceptance remains blocked pending human authority mapping, persistence/authentication design, independent review and the applicable unrun acceptance scenarios.
