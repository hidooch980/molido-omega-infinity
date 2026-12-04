"""Validate structure and hash links of the reference decision event ledger."""
from __future__ import annotations
import argparse, csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["event_id","decision_id","sequence","event_type","recorded_at_utc","actor_id","actor_type","payload_json","payload_sha256","previous_event_sha256","event_sha256","approval_ref","evidence_refs"]
EVENT_TYPES = {"PROPOSAL_RECORDED","EVIDENCE_ATTACHED","DISSENT_RECORDED","HUMAN_DISPOSITION","APPROVAL_GRANTED","APPROVAL_DENIED","OVERSIGHT_STOP","OVERSIGHT_CLEARANCE","DECISION_CLOSED","APPROVAL_REVOKED","APPROVAL_CONSUMED","EXECUTION_ATTEMPT_REJECTED","CHECKPOINT_RECORDED"}
ACTOR_TYPES = {"HUMAN","SYSTEM","AGENT"}
ZERO_HASH = "0" * 64

def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def sha256_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def event_digest(row):
    return sha256_text(canonical_json({key: row.get(key, "") for key in FIELDS if key != "event_sha256"}))

def validate_ledger(path):
    errors = []
    try:
        with Path(path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != FIELDS:
                return {"valid": False, "event_count": 0, "errors": ["header does not exactly match the declared ledger schema"]}
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"valid": False, "event_count": 0, "errors": [f"cannot read ledger: {exc}"]}
    last_seq, last_hash, seen_ids, last_timestamp, closed = {}, {}, set(), {}, set()
    for line, row in enumerate(rows, start=2):
        prefix = f"line {line}"
        if None in row or any(row.get(field) is None for field in FIELDS):
            errors.append(f"{prefix}: row width does not match schema")
            continue
        if not row["event_id"].strip() or not row["decision_id"].strip():
            errors.append(f"{prefix}: event_id and decision_id are required")
            continue
        if row["event_id"] in seen_ids:
            errors.append(f"{prefix}: duplicate event_id {row['event_id']}")
        seen_ids.add(row["event_id"])
        decision = row["decision_id"]
        if decision in closed:
            errors.append(f"{prefix}: event occurs after DECISION_CLOSED")
        if last_seq.get(decision, 0) == 0 and row["event_type"] != "PROPOSAL_RECORDED":
            errors.append(f"{prefix}: first event must be PROPOSAL_RECORDED")
        if row["event_type"] == "DECISION_CLOSED":
            closed.add(decision)
        if row["event_type"] in {"APPROVAL_GRANTED", "APPROVAL_DENIED"} and not row["approval_ref"].strip():
            errors.append(f"{prefix}: approval event requires approval_ref")
        try:
            sequence = int(row["sequence"])
            if sequence != last_seq.get(decision, 0) + 1:
                errors.append(f"{prefix}: sequence must be contiguous per decision")
        except ValueError:
            errors.append(f"{prefix}: sequence must be an integer")
            continue
        if row["event_type"] not in EVENT_TYPES:
            errors.append(f"{prefix}: unknown event_type")
        if row["actor_type"] not in ACTOR_TYPES or not row["actor_id"].strip():
            errors.append(f"{prefix}: actor identity/type is invalid")
        if row["event_type"] in {"HUMAN_DISPOSITION","APPROVAL_GRANTED","APPROVAL_DENIED","APPROVAL_REVOKED","OVERSIGHT_CLEARANCE"} and row["actor_type"] != "HUMAN":
            errors.append(f"{prefix}: this event type requires a HUMAN actor")
        try:
            timestamp = datetime.fromisoformat(row["recorded_at_utc"].replace("Z", "+00:00"))
            if timestamp.tzinfo is None or timestamp.utcoffset() != timezone.utc.utcoffset(timestamp):
                errors.append(f"{prefix}: timestamp must be explicitly UTC")
            elif decision in last_timestamp and timestamp < last_timestamp[decision]:
                errors.append(f"{prefix}: timestamp moves backwards within decision")
            else:
                last_timestamp[decision] = timestamp
        except ValueError:
            errors.append(f"{prefix}: recorded_at_utc must be ISO-8601 UTC")
        try:
            payload = json.loads(row["payload_json"])
            if not isinstance(payload, dict):
                errors.append(f"{prefix}: payload_json must be a JSON object")
            if row["payload_sha256"] != sha256_text(canonical_json(payload)):
                errors.append(f"{prefix}: payload hash mismatch")
        except (json.JSONDecodeError, TypeError):
            errors.append(f"{prefix}: payload_json is not valid JSON")
        if row["previous_event_sha256"] != last_hash.get(decision, ZERO_HASH):
            errors.append(f"{prefix}: previous event hash mismatch")
        if row["event_sha256"] != event_digest(row):
            errors.append(f"{prefix}: event hash mismatch")
        last_seq[decision] = sequence
        last_hash[decision] = row["event_sha256"]
    return {"valid": not errors, "event_count": len(rows), "errors": errors}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", default="registries/decision_events.csv")
    parser.add_argument("--report", default="molido-decision-ledger-audit.json")
    args = parser.parse_args()
    report = validate_ledger(args.ledger)
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)

if __name__ == "__main__":
    main()
