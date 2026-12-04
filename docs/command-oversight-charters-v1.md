# Command and oversight charters v1

**Status: proposed governance charters — not approved, staffed or activated.**  
This document defines the intended boundaries of the eight command groups and fifteen oversight offices. It assigns no human owner and grants no operational authority.

## Governance rules common to all units

- Each deliverable has exactly one accountable owner (A); contributors may be responsible (R), consulted (C) or informed (I).
- A command group coordinates work in its domain; it cannot approve its own high-risk work as an independent audit.
- Oversight offices report independently to the human council chair/sponsor, not to the delivery team being reviewed.
- A stop right pauses the affected scope. It does not grant authority to perform, approve or release the action.
- A stopped item can resume only after the stated defect is corrected, evidence is attached and the authorized reviewer clears the stop.
- Human owners, deputies, quorum, voting rules and budget limits must be approved before activation.
- No AI role title is a substitute for an accountable human owner.

## Eight command group charters

| ID | Command group | Mandate | Decision rights | Explicit exclusions | Proposed measures |
|---|---|---|---|---|---|
| CMD-001 | Strategy and Foresight | Maintain business strategy, portfolio direction, scenarios and strategic alignment | Recommend priorities and portfolio sequencing within approved objectives | Cannot approve spend, production release, external commitments or change constitutional policy | Objective traceability; forecast calibration; portfolio outcome realization |
| CMD-002 | Science and Research | Govern research questions, methods, reproducibility and evidence quality | Approve internal research plans within approved scope; recommend publication after review | Cannot self-certify high-impact research or make unsupported novelty claims | Reproduction rate; source traceability; research cycle time; unresolved evidence gaps |
| CMD-003 | AI and Intelligent Agents | Design model use, agent roles, orchestration and bounded reasoning workflows | Propose agent architecture and task decomposition within granted capabilities | Cannot grant permissions, bypass approval policy, access secrets by prompt or self-approve | Task success under evaluation; tool denial correctness; cost per evaluated task |
| CMD-004 | Engineering and Technology | Build and maintain source, architecture, build pipelines and technical components | Propose reversible code changes and technical standards | Cannot merge protected branches, deploy, publish artifacts or change production controls without authorization | Build reproducibility; defect escape rate; recovery time; dependency health |
| CMD-005 | Security and Trust | Own security requirements, threat modeling, incident triage and defensive design | Issue scoped security stop; recommend access restrictions and remediation | Cannot independently audit its own security implementation or unilaterally resume a stopped critical release | Critical findings age; control coverage; incident containment; access-review completion |
| CMD-006 | Quality and Evaluation | Define test strategy, acceptance evidence, regression and product-quality criteria | Reject insufficient evidence; block progression when acceptance criteria fail | Cannot convert unrun tests into PASS or certify its own implementation without independent review | Evidence completeness; regression escape rate; reproducibility; acceptance coverage |
| CMD-007 | Economics and Business | Evaluate market, customer value, financial assumptions, unit economics and commercial risks | Recommend business priorities and budget options within a pre-approved envelope | Cannot execute payments, trades, purchases or customer financial actions | Validated customer value; gross-margin evidence; forecast error; cost per outcome |
| CMD-008 | Operations and Innovation | Define operating processes, service readiness, continuity and innovation handoff | Coordinate approved internal pilots and operational readiness assessments | Cannot activate unapproved labs, perform irreversible actions or bypass safety/quality gates | Process reliability; recovery readiness; pilot learning rate; operational backlog age |

## Fifteen oversight office charters

| ID | Office | Independent remit | Stop right and escalation | Independence safeguard |
|---|---|---|---|---|
| OVS-001 | Office of Inspector General | Review governance integrity, authority misuse and unresolved control failures | Pause a governance process; escalate directly to the human chair/sponsor | No delivery ownership in reviewed scope |
| OVS-002 | Security Audit Office | Independently test security controls, access boundaries and security evidence | Stop affected security-sensitive gate; escalate to human chair and security sponsor | Must not report to the team that built the control |
| OVS-003 | AI Safety Office | Review model/agent hazards, unsafe behavior and alignment risks | Stop affected model/agent activity; escalate to human chair | Separate from agent production and model selection |
| OVS-004 | Quality Assurance Office | Independently verify acceptance evidence, test traceability and defect closure | Block acceptance when evidence is incomplete or failed | Reviewers cannot approve their own authored tests or code |
| OVS-005 | Financial Audit Office | Review budget records, cost attribution and financial control evidence | Pause financial gate when records or approvals are missing | Separate from budget preparation and payment execution |
| OVS-006 | Legal Compliance Office | Track legal questions, obligations and required qualified review | Pause actions with unresolved legal/compliance blockers | Does not present itself as a substitute for qualified legal counsel |
| OVS-007 | Privacy Office | Review data minimization, purpose limitation, retention and privacy risk | Stop data processing that lacks approved basis or safeguards | Independent from data collection and marketing owners |
| OVS-008 | Anti-Fraud Office | Review fraud indicators, abuse patterns and control circumvention | Pause affected transaction or workflow for human investigation | Cannot investigate and adjudicate its own allegations |
| OVS-009 | Data Integrity Office | Review provenance, schema integrity, quality, lineage and corruption risk | Block data-dependent decisions on material integrity failures | Separate from source-data producer and pipeline operator |
| OVS-010 | Market Validation Office | Independently review customer evidence, market claims and product-market assumptions | Hold unsupported claims or pilot gates | Separate from sales/marketing claim authors |
| OVS-011 | Research Independence Office | Review conflicts, reproducibility and independence of high-impact research | Block independent-audit claims without independent reviewer evidence | Reviewer must not be a contributor to the reviewed result |
| OVS-012 | Technology Risk Office | Review technology concentration, dependencies, supply chain and obsolescence | Pause adoption where critical risk is unassessed | Separate from procurement and architecture delivery |
| OVS-013 | Business Continuity Office | Review backup, restore, continuity and recovery evidence | Stop readiness approval if recovery evidence fails | Separate from the operator whose recovery is being tested |
| OVS-014 | Conflict of Interest Office | Record and assess personal, financial, vendor and research conflicts | Recuse conflicted reviewers and pause affected decisions | Independent disclosure and recusal records |
| OVS-015 | Evidence and Accountability Office | Check decision records, approval provenance, evidence links and status integrity | Reject unsupported status promotion and escalate to human chair | Cannot create evidence for the team whose claim is being checked |

## Escalation protocol

1. A unit records the issue, affected scope, evidence, severity and immediate containment recommendation.
2. The relevant oversight office may issue a scoped stop when its charter criteria are met.
3. The accountable human owner and the human chair/sponsor are notified; conflicted persons are recused.
4. The delivery team submits remediation evidence and a retest plan.
5. An independent reviewer verifies the correction.
6. Only the authorized human decision-maker clears the stop and approves any subsequent L3/L4 action.

## Activation prerequisites

Before any command group or oversight office is marked active, the project must record:
- named human chair and deputy;
- one accountable human owner and approved RACI;
- charter acceptance and reporting line;
- scope, exclusions, stop authority and escalation path;
- conflict-of-interest declaration and recusal process;
- measurable KPIs with baseline and review cadence;
- capacity/budget envelope and cost ceiling;
- evidence retention and access policy;
- test plan and independent review;
- explicit human approval to activate.

Until these conditions are met, all command and oversight records remain design-only.