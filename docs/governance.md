# Adaptive governance model

## Risk levels
| Level | Meaning | Default permission |
|---|---|---|
| G0 | Research / read-only analysis | Proceed within public or authorized data |
| G1 | Draft / recommendation | Prepare artefacts; no external side effect |
| G2 | Reversible sandbox experiment | Isolated test data and approved limits |
| G3 | Sensitive or customer-impacting change | Explicit human approval bound to exact operation |
| G4 | Payment, permanent deletion, public release, security-policy change, production cutover | Specific human approval plus independent control; dual control where feasible |

## Risk dimensions
Assess impact, likelihood, data sensitivity, external exposure, privilege, reversibility, financial exposure, uncertainty and blast radius. Do not average away a critical condition. The highest applicable hard-stop governs.

## Approval binding
An approval record MUST bind unique operation and request IDs; actor and accountable approver; exact action, parameters, destination, amount and data scope; artifact/model/config version and digest where relevant; risk level, expiry, allowed execution count and rollback plan. Any material parameter, destination, amount, version or scope change invalidates approval.

## Adaptive rules
1. Increase review depth when uncertainty, novelty, customer impact or blast radius rises.
2. Reduce autonomy when evidence is weak, controls fail or incidents occur.
3. Permit bounded autonomy only for explicitly enumerated low-risk tasks.
4. Escalate unresolved disagreement to the accountable human owner.
5. Preserve dissent and minority findings.
6. Reassess risk after material changes and incidents.

## Separation of duties
Proposer prepares; policy authority checks; executor performs only approved operations; evaluator checks results; independent assurer audits high-risk work; human owner approves G3/G4 and resolves escalation.

## Emergency stop
Stop affected scope; preserve logs; revoke compromised credentials; contain customer/data impact. Restart only after containment, remediation and recovery criteria are evidenced.
