# Wave 6 — Final audit and pilot-readiness gate

## Scope
A deterministic fail-closed evaluator checks 16 critical acceptance IDs, per-case evidence references, both CI outcomes, exact tested commit, six governance gates, explicit human pilot-scope approval and independent approver declaration.

## Safety
Missing, malformed, duplicate or incomplete evidence blocks review. Critical scenarios require explicit PASS plus evidence. The evaluator never edits registries, creates approvals, activates agents, deploys services or authorizes execution. A positive result means eligible for human pilot review only.

## Required governance gates
Human owners assigned; independent security review; branch protection verified; production runtime controls verified; rollback rehearsal passed; incident response rehearsed; explicit pilot-scope approval; independent approver.

## Limitations
Inputs are caller-supplied and unauthenticated. This is a reference policy gate, not a production boundary. CI tests only this evaluator and repository checks; it does not execute operational acceptance scenarios or verify runtime controls. Synthetic tests must never change acceptance status.

## Exit criteria
Obtain independently verifiable evidence for every critical case, all governance gates, exact tested commit and human approvals. Existing narrow T-01..T-05 evidence is not a substitute. Keep the PR Draft until human review and branch governance are verified.
