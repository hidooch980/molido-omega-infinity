"""Static security guardrails for GitHub Actions workflow source.

This is a narrow source linter, not a workflow sandbox, SAST engine or proof
that GitHub repository settings enforce the declared policy.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
STEP_RE = re.compile(r"^\s{6}- name:", re.MULTILINE)


def audit_workflow_text(source: str, path: str = "<memory>") -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []

    def add(rule: str, message: str) -> None:
        findings.append({"path": path, "rule_id": rule, "message": message})

    if re.search(r"(?im)^\s*pull_request_target\s*:", source):
        add("WF-001", "pull_request_target trigger is prohibited by this repository policy.")

    lines = source.splitlines()
    permission_index = next((i for i, line in enumerate(lines) if line.strip() == "permissions:" and not line.startswith(" ")), None)
    if permission_index is None:
        add("WF-002", "Explicit top-level permissions block is required.")
    else:
        permission_lines = []
        for line in lines[permission_index + 1:]:
            if line and not line.startswith(" "):
                break
            if re.match(r"^  [A-Za-z0-9_-]+\s*:", line):
                permission_lines.append(line.strip())
        if not permission_lines:
            add("WF-002", "Top-level permissions block must declare explicit scopes.")
        for item in permission_lines:
            match = re.match(r"^[A-Za-z0-9_-]+\s*:\s*([A-Za-z]+)\s*$", item)
            if not match or match.group(1).lower() not in {"read", "none"}:
                add("WF-003", f"Non-read-only or ambiguous permission declaration: {item}")

    for match in re.finditer(r"(?m)^\s*uses:\s*([^\s#]+)", source):
        reference = match.group(1)
        if reference.startswith("./"):
            continue
        if "@" not in reference:
            add("WF-004", f"External action is not pinned to an immutable SHA: {reference}")
            continue
        action, revision = reference.rsplit("@", 1)
        if not SHA_RE.fullmatch(revision):
            add("WF-004", f"External action revision is not a 40-character commit SHA: {reference}")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", action):
            add("WF-005", f"External action reference has an unexpected form: {reference}")

    step_starts = [m.start() for m in STEP_RE.finditer(source)]
    for index, start in enumerate(step_starts):
        end = step_starts[index + 1] if index + 1 < len(step_starts) else len(source)
        step = source[start:end]
        if re.search(r"(?m)^\s*uses:\s*actions/checkout@", step):
            if not re.search(r"(?m)^\s{10}persist-credentials:\s*false\s*$", step):
                add("WF-006", "actions/checkout must set persist-credentials: false.")

    if re.search(r"(?im)^\s*pull_request\s*:", source) and re.search(r"\$\{\{\s*secrets\.", source):
        add("WF-007", "Workflow triggered by pull_request must not reference repository secrets.")

    if not re.search(r"(?m)^concurrency:\s*$", source):
        add("WF-008", "A concurrency group is required to avoid overlapping workflow runs.")
    jobs_match = re.search(r"(?m)^jobs:\s*$", source)
    if jobs_match is None:
        add("WF-009", "A jobs block is required.")
        job_blocks = []
    else:
        job_source = source[jobs_match.end():]
        headers = list(re.finditer(r"(?m)^  [A-Za-z0-9_-]+:\s*$", job_source))
        job_blocks = [
            job_source[item.end():(headers[index + 1].start() if index + 1 < len(headers) else len(job_source))]
            for index, item in enumerate(headers)
        ]
        if not job_blocks:
            add("WF-009", "At least one workflow job is required.")
        for index, block in enumerate(job_blocks, start=1):
            if not re.search(r"(?m)^    timeout-minutes:\s*[1-9][0-9]*\s*$", block):
                add("WF-009", f"Workflow job #{index} must define a positive timeout-minutes value.")

    uploads_artifact = re.search(r"(?m)^\s*uses:\s*actions/upload-artifact@", source)
    retention_matches = list(re.finditer(r"(?m)^\s*retention-days:\s*(\d+)\s*$", source))
    if uploads_artifact and not retention_matches:
        add("WF-010", "Artifact upload must declare bounded retention-days.")
    for match in retention_matches:
        days = int(match.group(1))
        if not 1 <= days <= 30:
            add("WF-010", f"Artifact retention must be between 1 and 30 days, got {days}.")

    return findings


def audit_workflow_directory(root: Path) -> dict:
    paths = sorted(root.glob("*.yml")) + sorted(root.glob("*.yaml"))
    findings = []
    for path in paths:
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            findings.append({"path": str(path), "rule_id": "WF-000", "message": f"Cannot read workflow: {exc}"})
            continue
        findings.extend(audit_workflow_text(source, str(path)))
    if not paths:
        findings.append({"path": str(root), "rule_id": "WF-000", "message": "No workflow YAML files found."})
    return {"valid": not findings, "workflow_count": len(paths), "finding_count": len(findings), "findings": findings}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", default=".github/workflows")
    parser.add_argument("--report", default="molido-workflow-security-audit.json")
    args = parser.parse_args()
    report = audit_workflow_directory(Path(args.directory))
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
