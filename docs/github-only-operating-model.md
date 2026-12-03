# GitHub-only operating model

## Decision
Molido is operated from this repository and GitHub-managed services only. No VPS, rented server, external hosting account, custom domain, or separately managed database is required for repository-native operation.

## What runs on GitHub
- Git is the source of truth for code, policies, registries and version history.
- Issues are the work-intake and defect queue.
- Pull requests are the change-review and approval boundary.
- GitHub Actions provides bounded, event-driven or scheduled automation on ephemeral runners.
- Workflow artifacts hold short-lived reports and test outputs; durable records must be committed through reviewed pull requests.
- Releases and tags identify reviewed source snapshots and downloadable build artifacts.
- CODEOWNERS, branch rules/rulesets and required checks are the intended protection layer; they must be enabled and verified in repository settings.

## Operating modes
1. Repository-only control plane (no hosting): supported as the target architecture. Actions start on a GitHub event, run for a bounded period, then stop. No always-on process is implied.
2. Static web interface: optional GitHub Pages deployment, served by GitHub at a github.io address. This is GitHub-provided hosting even without a custom domain; it is deliberately not enabled by this plan.
3. AI inference: GitHub does not provide general-purpose hosted LLM inference for arbitrary agents. Real model reasoning requires a user-operated local model or an explicitly approved model/API provider and credentials. Without that dependency, workflows can validate, route, score and report using deterministic logic, but must not claim autonomous AI reasoning.
4. Persistent application data: Git history, Issues, Projects and artifacts can hold project records, but they are not a transactional application database. Do not store live customer records, secrets or high-volume mutable state in CSV files or workflow artifacts.

## Native capability map
| Capability | GitHub-native mechanism | Boundary |
|---|---|---|
| Source and configuration | Git repository | Versioned files only |
| Work/task intake | Issues, labels, milestones | Human-managed queue |
| Review and approval | Pull requests, CODEOWNERS, rulesets | Human approval remains mandatory for sensitive changes |
| Scheduled jobs | Actions cron | Best-effort scheduling; runners are ephemeral |
| On-demand operations | Actions workflow_dispatch | Bounded jobs, not daemons |
| Validation and CI | Actions | Only tests actually executed may be marked PASS |
| Reports | Job summary and artifacts | Artifacts expire; important evidence must be committed |
| Versioning | Tags and Releases | Release only after explicit approval |
| Project planning | Projects | Not a substitute for runtime state |
| AI agents | Not supplied by GitHub alone | Requires a model runtime/provider and controlled tool gateway |

## Security invariants
- No secrets, private customer data or personal data in this public repository.
- No workflow may publish, merge, spend money, delete production data or perform customer-impacting actions automatically.
- Default workflow permissions are read-only.
- Pin third-party Actions to reviewed immutable commit SHAs before production hardening.
- Use minimal GITHUB_TOKEN permissions and environment protection for any future sensitive job.
- Never expose secrets to untrusted pull-request code.
- A green documentation workflow is not a security audit or product acceptance result.

## Delivery sequence
1. Harden repository settings: protect main, require pull-request review and required CI, block force pushes/deletion, and define CODEOWNERS.
2. Build repository-native control workflows with read-only permissions.
3. Recover and reconcile the authoritative 500-role catalogue; do not fabricate missing titles.
4. Complete council/lab boundary reviews, ownership and RACI.
5. Implement deterministic, testable services as code and run them only as bounded Actions jobs.
6. Add AI inference only after an explicit model/runtime decision, threat review and cost approval.
7. Run synthetic security, governance, recovery and business tests before any pilot.

## Current status
This document describes the intended GitHub-only architecture. It does not claim that repository settings, always-on agents, an AI model runtime, a database, a hosted UI or production services are active.
