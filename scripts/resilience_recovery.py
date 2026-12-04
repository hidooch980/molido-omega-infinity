"""Fail-closed resilience and recovery audit for the reference decision ledger.

This module detects corruption and validates recovery copies. It never repairs,
rewrites, truncates, or restores the source ledger automatically.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, tempfile
from pathlib import Path
from validate_decision_ledger import validate_ledger

def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def audit_recovery(ledger_path):
    source = Path(ledger_path)
    findings = []
    if not source.is_file():
        return {"valid": False, "source_exists": False, "findings": [
            {"rule_id": "DR-001", "message": "Source ledger is missing; recovery is blocked."}
        ]}
    try:
        before = file_sha256(source)
        base = validate_ledger(source)
        with tempfile.TemporaryDirectory(prefix="molido-dr-") as temp_dir:
            copy = Path(temp_dir) / "ledger-recovery-copy.csv"
            shutil.copyfile(source, copy)
            copied = file_sha256(copy)
            restored = validate_ledger(copy)
            after = file_sha256(source)
            if copied != before:
                findings.append({"rule_id": "DR-002", "message": "Recovery copy digest differs from source."})
            if not restored.get("valid"):
                findings.append({"rule_id": "DR-003", "message": "Recovery copy failed integrity validation."})
            if after != before:
                findings.append({"rule_id": "DR-004", "message": "Source ledger changed during read-only recovery audit."})
        if not base.get("valid"):
            for error in base.get("errors", []):
                findings.append({"rule_id": "DR-005", "message": "Source ledger integrity failure: " + error})
    except (OSError, UnicodeError) as exc:
        findings.append({"rule_id": "DR-006", "message": f"Recovery audit could not complete safely: {exc}"})
        before = None
    return {
        "valid": not findings,
        "source_exists": True,
        "source_sha256": before,
        "source_event_count": base.get("event_count", 0) if "base" in locals() else 0,
        "findings": findings,
        "recovery_mode": "TEMPORARY_COPY_VALIDATION_ONLY",
        "automatic_repair": False,
        "limitations": [
            "The temporary copy test is a synthetic local read/restore simulation, not durable backup storage.",
            "No independent immutable checkpoint, trusted timestamp, transactional store, or off-repository backup exists.",
            "A repository writer can replace both ledger and validator; this audit is not tamper-proof.",
            "No automatic repair is attempted because reconstructing missing or corrupted decisions would be unsafe."
        ]
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", default="registries/decision_events.csv")
    parser.add_argument("--report", default="molido-resilience-recovery-audit.json")
    args = parser.parse_args()
    report = audit_recovery(args.ledger)
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report["valid"] else 1)

if __name__ == "__main__":
    main()
