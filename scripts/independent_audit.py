"""Reference-only independent audit findings over the Molido decision ledger.

This module reports evidence gaps; it never approves, clears, closes, or executes.
It cannot provide genuine independence while repository writers control inputs
and outputs. Human identity and authority must be independently verified.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from validate_decision_ledger import validate_ledger, FIELDS

ROOT = Path(__file__).resolve().parents[1]
HUMAN_EVENTS = {"HUMAN_DISPOSITION", "APPROVAL_GRANTED", "APPROVAL_DENIED", "OVERSIGHT_CLEARANCE"}
APPROVAL_EVENTS = {"APPROVAL_GRANTED", "APPROVAL_DENIED"}
EVIDENCE_REQUIRED = {"HUMAN_DISPOSITION", "APPROVAL_GRANTED", "OVERSIGHT_CLEARANCE", "DECISION_CLOSED"}
APPROVER_ROLES = {"human_approver", "owner_approver", "security_approver"}
L4_ROLES = {"owner_approver", "security_approver"}
AUTHORITY_FIELDS = ["actor_id", "role_id", "approval_role", "authority_scope", "authority_status", "verified_human", "independent_reviewer"]

def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))

def audit_decisions(ledger_path, authority_path, roles_path):
    findings = []
    ledger_check = validate_ledger(ledger_path)
    def add(rule_id, severity, decision_id, event_id, message, evidence, remediation):
        findings.append({"finding_id": f"{rule_id}:{decision_id or 'REPOSITORY'}:{event_id or 'NONE'}",
            "rule_id": rule_id, "severity": severity, "decision_id": decision_id or "",
            "event_id": event_id or "", "message": message, "evidence_refs": evidence or [],
            "remediation": remediation, "disposition": "OPEN"})
    if not ledger_check["valid"]:
        add("LEDGER-001", "CRITICAL", "", "", "Decision ledger structural or hash-chain validation failed.",
            [], "Repair the source ledger through reviewed evidence; do not rewrite history to hide discrepancies.")
    try:
        with Path(ledger_path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader) if reader.fieldnames == FIELDS else []
        with Path(authority_path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            authority_schema_ok = reader.fieldnames == AUTHORITY_FIELDS
            authority_rows = list(reader) if authority_schema_ok else []
        roles = {r["role_id"]: r for r in read_csv(roles_path)}
    except (OSError, UnicodeError, csv.Error, KeyError) as exc:
        add("AUDIT-INPUT-001", "CRITICAL", "", "", f"Audit input could not be read: {exc}", [],
            "Restore required CSV files and exact schemas.")
        return {"valid": False, "ledger_valid": ledger_check["valid"], "finding_count": len(findings),
                "findings": findings, "limitations": ["Reference-only; no identity authentication or independent storage."]}
    if not authority_schema_ok:
        add("AUTH-001", "CRITICAL", "", "", "Audit authority registry schema is missing or invalid.", [],
            "Restore the exact authority registry schema and submit it for independent review.")
    authority_by_actor = {}
    for item in authority_rows:
        actor = item.get("actor_id", "").strip()
        if actor:
            authority_by_actor.setdefault(actor, []).append(item)
    events_by_decision = {}
    for row in rows:
        decision_id, event_id = row.get("decision_id", ""), row.get("event_id", "")
        events_by_decision.setdefault(decision_id, []).append(row)
        actor_type, actor_id = row.get("actor_type"), row.get("actor_id")
        if actor_type == "HUMAN" or row.get("event_type") in HUMAN_EVENTS:
            candidates = authority_by_actor.get(actor_id, [])
            if len(candidates) != 1:
                add("AUTH-002", "HIGH", decision_id, event_id,
                    "Human actor has no unique authority-registry record; declared actor identity is not authenticated.",
                    [event_id], "Independently verify the person, role, scope and conflict status; add one approved authority record.")
            else:
                authority = candidates[0]
                role = roles.get(authority.get("role_id", ""))
                if (authority.get("verified_human") != "true" or authority.get("authority_status") != "APPROVED"
                    or not role or role.get("status") != "APPROVED"):
                    add("AUTH-003", "HIGH", decision_id, event_id,
                        "Human actor authority or role approval is incomplete or unverified.", [event_id, authority.get("role_id", "")],
                        "Verify human identity and role independently; approve scope before relying on this event.")
                scope = authority.get("authority_scope", "").strip()
                if scope not in {"*", f"decision:{decision_id}"}:
                    add("AUTH-005", "HIGH", decision_id, event_id,
                        "Human authority scope does not cover this decision.",
                        [event_id, scope], "Grant only an explicitly reviewed wildcard or decision-specific scope.")
                if row.get("event_type") in APPROVAL_EVENTS:
                    try: event_payload = json.loads(row.get("payload_json", "{}"))
                    except (json.JSONDecodeError, TypeError): event_payload = {}
                    declared_role = event_payload.get("approver_role")
                    if authority.get("approval_role") != declared_role or declared_role not in APPROVER_ROLES:
                        add("AUTH-006", "HIGH", decision_id, event_id,
                            "Declared approval role does not match the actor's registered approval role.",
                            [event_id], "Reconcile the approver role with the reviewed authority registry.")
                if authority.get("independent_reviewer") != "true" and row.get("event_type") == "OVERSIGHT_CLEARANCE":
                    add("AUTH-004", "CRITICAL", decision_id, event_id,
                        "Oversight clearance actor is not recorded as an independent reviewer.", [event_id],
                        "Require a conflict-free reviewer independent of the decision owner and affected operator.")
        if row.get("event_type") in EVIDENCE_REQUIRED and not row.get("evidence_refs", "").strip():
            add("EVIDENCE-001", "MEDIUM", decision_id, event_id, "Decision lifecycle event has no evidence reference.",
                [event_id], "Attach verifiable source evidence before treating the event as reviewable.")
        if row.get("event_type") in APPROVAL_EVENTS:
            try: payload = json.loads(row.get("payload_json", "{}"))
            except (json.JSONDecodeError, TypeError): payload = {}
            if not isinstance(payload, dict): payload = {}
            requester = next((payload.get(k) for k in ("request_actor_id", "initiator_id", "subject_actor_id") if payload.get(k)), None)
            if not requester:
                add("APPROVAL-007", "HIGH", decision_id, event_id,
                    "Approval does not identify the requesting/initiating actor, so self-approval cannot be ruled out.",
                    [event_id], "Record request_actor_id in the approval event and verify it differs from the approver.")
            elif requester == actor_id:
                add("APPROVAL-001", "CRITICAL", decision_id, event_id,
                    "Approval actor matches the action requester/initiator (self-approval).", [event_id],
                    "Reject the approval and obtain a distinct authorized human approver.")
            if payload.get("approver_role") not in APPROVER_ROLES:
                add("APPROVAL-002", "HIGH", decision_id, event_id, "Approval event does not declare an allowed approver role.",
                    [event_id], "Verify approver role and scope; record the approved role in the event evidence.")
    for decision_id, events in events_by_decision.items():
        events = sorted(events, key=lambda e: (int(e.get("sequence", "0")) if (e.get("sequence", "").isdigit()) else 0))
        close_positions = [i for i, e in enumerate(events) if e.get("event_type") == "DECISION_CLOSED"]
        close_pos = close_positions[0] if close_positions else None
        dissent = [i for i, e in enumerate(events) if e.get("event_type") == "DISSENT_RECORDED"]
        dispositions = [i for i, e in enumerate(events) if e.get("event_type") == "HUMAN_DISPOSITION"]
        valid_dispositions = [i for i in dispositions if i > max(dissent or [-1]) and (close_pos is None or i < close_pos)]
        if dissent and not valid_dispositions:
            event = events[max(dissent)]
            add("DISSENT-001", "HIGH", decision_id, event["event_id"], "Recorded dissent has no later human disposition.",
                [event["event_id"]], "Preserve dissent and obtain documented human disposition before closure.")
        stops = [i for i, e in enumerate(events) if e.get("event_type") == "OVERSIGHT_STOP"]
        clearances = [i for i, e in enumerate(events) if e.get("event_type") == "OVERSIGHT_CLEARANCE"]
        valid_clearances = [i for i in clearances if i > max(stops or [-1]) and (close_pos is None or i < close_pos)]
        if stops and not valid_clearances:
            event = events[max(stops)]
            add("OVERSIGHT-001", "CRITICAL", decision_id, event["event_id"], "Oversight stop remains unresolved; later clearance is absent.",
                [event["event_id"]], "Keep decision blocked until independently authorized clearance is evidenced.")
        closed = [e for e in events if e.get("event_type") == "DECISION_CLOSED"]
        if closed:
            payloads = []
            for event in events:
                try: payloads.append(json.loads(event.get("payload_json", "{}")))
                except json.JSONDecodeError: payloads.append({})
            risk = next((p.get("risk_level") for p in payloads if p.get("risk_level") in {"L3", "L4"}), None)
            grants = []
            for event in events:
                if event.get("event_type") == "APPROVAL_GRANTED":
                    try: grants.append((event, json.loads(event.get("payload_json", "{}"))))
                    except json.JSONDecodeError: pass
            proposal = next((e for e in events if e.get("event_type") == "PROPOSAL_RECORDED"), None)
            def event_payload(event):
                try: value = json.loads(event.get("payload_json", "{}"))
                except (json.JSONDecodeError, TypeError): return {}
                return value if isinstance(value, dict) else {}
            proposal_digest = event_payload(proposal).get("action_digest") if proposal else None
            prior_grants = [(e,p) for e,p in grants if int(e.get("sequence","0")) < int(closed[-1].get("sequence","0"))]
            for grant, payload in prior_grants:
                digest = payload.get("action_digest")
                if not isinstance(digest,str) or len(digest)!=64 or any(ch not in "0123456789abcdef" for ch in digest) or (proposal_digest and digest != proposal_digest):
                    add("APPROVAL-005", "CRITICAL", decision_id, grant["event_id"],
                        "Approval is not bound to the proposal's exact action digest.",
                        [grant["event_id"], proposal["event_id"] if proposal else ""],
                        "Bind approval to the canonical proposal digest and reject changed parameters.")
            if risk in {"L3","L4"} and (not isinstance(proposal_digest,str) or len(proposal_digest)!=64 or any(ch not in "0123456789abcdef" for ch in proposal_digest)):
                add("APPROVAL-006", "CRITICAL", decision_id, closed[-1]["event_id"],
                    "High-risk proposal lacks a canonical SHA-256 action digest.",
                    [proposal["event_id"] if proposal else closed[-1]["event_id"]],
                    "Record the exact canonical action digest before collecting approvals.")
            if risk == "L3" and not prior_grants:
                add("APPROVAL-003", "CRITICAL", decision_id, closed[-1]["event_id"],
                    "High-risk L3 decision was closed without a recorded approval grant.", [closed[-1]["event_id"]],
                    "Reopen review state and obtain valid human approval with evidence.")
            if risk == "L4":
                actors = {e.get("actor_id") for e, _ in prior_grants}
                grant_roles = {p.get("approver_role") for _, p in prior_grants}
                if len(actors) < 2 or not L4_ROLES.issubset(grant_roles):
                    add("APPROVAL-004", "CRITICAL", decision_id, closed[-1]["event_id"],
                        "High-risk L4 decision lacks two distinct approvers with owner and security roles.",
                        [e["event_id"] for e, _ in grants] + [closed[-1]["event_id"]],
                        "Require two distinct, independently verified human approvers: owner and security.")
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    findings.sort(key=lambda f: (order.get(f["severity"], 9), f["rule_id"], f["decision_id"], f["event_id"]))
    return {"valid": ledger_check["valid"] and not any(f["severity"] in {"CRITICAL", "HIGH"} for f in findings),
        "ledger_valid": ledger_check["valid"], "event_count": ledger_check["event_count"],
        "finding_count": len(findings),
        "severity_counts": {level: sum(f["severity"] == level for f in findings) for level in ("CRITICAL", "HIGH", "MEDIUM", "LOW")},
        "findings": findings,
        "limitations": ["Reference audit only; it does not approve, clear, close or execute decisions.",
            "Actor IDs and authority records are declarations, not authenticated identities.",
            "The same repository writer can alter inputs and reports; this is not genuinely independent or immutable.",
            "Independent checkpoints, signed identity, protected retention and a production approval gateway are not implemented."]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, default=ROOT / "registries/decision_events.csv")
    parser.add_argument("--authority", type=Path, default=ROOT / "registries/audit_authority.csv")
    parser.add_argument("--roles", type=Path, default=ROOT / "registries/roles.csv")
    parser.add_argument("--report", type=Path, default=ROOT / "molido-independent-audit.json")
    args = parser.parse_args()
    report = audit_decisions(args.ledger, args.authority, args.roles)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "findings"}, ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)

if __name__ == "__main__":
    main()
