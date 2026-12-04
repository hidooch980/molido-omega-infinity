"""Semantic evidence and approval replay audit; reference-only, read-only."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from validate_decision_ledger import FIELDS, validate_ledger

def audit_evidence_replay(path):
    base = validate_ledger(path)
    findings = []
    def add(rule, message, event_id=""):
        findings.append({"rule_id": rule, "event_id": event_id, "message": message})
    try:
        with Path(path).open(newline="", encoding="utf-8") as handle:
            reader=csv.DictReader(handle)
            if reader.fieldnames != FIELDS:
                return {"valid":False,"event_count":0,"findings":[{"rule_id":"ER-001","event_id":"","message":"Ledger schema mismatch."}]}
            rows=list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"valid":False,"event_count":0,"findings":[{"rule_id":"ER-002","event_id":"","message":f"Cannot read ledger: {exc}"}]}
    if not base.get("valid"):
        for error in base.get("errors", []):
            add("ER-003", "Underlying ledger integrity failure: "+error)
    event_by_id={}
    for row in rows:
        event_by_id.setdefault(row.get("event_id",""), row)
    grants={}
    consumed={}
    revoked=set()
    for row in rows:
        eid=row.get("event_id","")
        typ=row.get("event_type","")
        approval=row.get("approval_ref","").strip()
        if typ in {"APPROVAL_GRANTED","APPROVAL_DENIED","APPROVAL_REVOKED","APPROVAL_CONSUMED"} and not approval:
            add("ER-004","Approval lifecycle event requires approval_ref.",eid)
        if typ=="APPROVAL_GRANTED" and approval:
            if approval in grants:
                add("ER-005","Approval reference is granted more than once (replay/ID reuse).",eid)
            else:
                grants[approval]=row
        elif typ=="APPROVAL_REVOKED" and approval:
            if approval not in grants:
                add("ER-006","Cannot revoke an approval that has no prior grant.",eid)
            if approval in consumed:
                add("ER-007","Revocation occurs after approval consumption.",eid)
            revoked.add(approval)
        elif typ=="APPROVAL_CONSUMED" and approval:
            if approval not in grants:
                add("ER-008","Approval consumption has no prior grant.",eid)
            if approval in revoked:
                add("ER-009","Revoked approval cannot be consumed.",eid)
            if approval in consumed:
                add("ER-010","Approval reference is consumed more than once (replay).",eid)
            consumed[approval]=row
            if approval in grants and grants[approval].get("decision_id") != row.get("decision_id"):
                add("ER-011","Approval consumed by a different decision.",eid)
        refs=[x.strip() for x in row.get("evidence_refs","").split(";") if x.strip()]
        for ref in refs:
            source=event_by_id.get(ref)
            if source is None:
                add("ER-012",f"Evidence reference {ref} does not resolve to a ledger event.",eid)
            elif source.get("decision_id") != row.get("decision_id"):
                add("ER-013",f"Evidence reference {ref} belongs to another decision.",eid)
            else:
                try:
                    if int(source.get("sequence","0")) >= int(row.get("sequence","0")):
                        add("ER-014",f"Evidence reference {ref} is not earlier than the referencing event.",eid)
                except ValueError:
                    add("ER-015","Cannot compare evidence reference sequence.",eid)
    return {"valid":not findings,"event_count":len(rows),"approval_grants":len(grants),
            "approval_consumptions":len(consumed),"revoked_approvals":len(revoked),
            "findings":findings,
            "limitations":[
                "Read-only semantic audit of supplied CSV; it does not atomically consume approvals.",
                "Replay detection only covers events present in this ledger; it cannot prevent concurrent or external replay.",
                "A repository writer can rewrite the ledger and recompute hashes; no independent immutable checkpoint exists.",
                "Actor declarations are not authenticated human identities."
            ]}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--ledger",default="registries/decision_events.csv")
    parser.add_argument("--report",default="molido-evidence-replay-audit.json")
    args=parser.parse_args()
    report=audit_evidence_replay(args.ledger)
    Path(args.report).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)
if __name__=="__main__": main()
