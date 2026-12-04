"""Evidence provenance reference validator; does not authenticate the submitter."""
import hashlib
from datetime import datetime, timezone

REQUIRED = ("evidence_id","test_id","commit_sha","artifact_sha256","captured_at","reviewer_id","independent_review")
def validate_evidence_record(record, expected_test_id=None):
    findings=[]
    if not isinstance(record,dict): return {"valid":False,"findings":["record must be a mapping"]}
    for key in REQUIRED:
        if key not in record or record[key] in (None,""):
            findings.append(f"{key}: missing")
    if expected_test_id and record.get("test_id") != expected_test_id:
        findings.append("test_id: does not match expected scenario")
    sha=record.get("artifact_sha256")
    if not isinstance(sha,str) or len(sha)!=64 or any(c not in "0123456789abcdef" for c in sha):
        findings.append("artifact_sha256: must be 64 lowercase hexadecimal characters")
    commit=record.get("commit_sha")
    if not isinstance(commit,str) or len(commit) not in (40,64) or any(c not in "0123456789abcdef" for c in commit):
        findings.append("commit_sha: malformed")
    try:
        stamp=datetime.fromisoformat(record.get("captured_at","").replace("Z","+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() != timezone.utc.utcoffset(stamp):
            findings.append("captured_at: timezone-aware UTC timestamp required")
    except (ValueError,TypeError):
        findings.append("captured_at: invalid ISO-8601 timestamp")
    if record.get("independent_review") is not True:
        findings.append("independent_review: must be explicitly true")
    if record.get("reviewer_id") == record.get("submitter_id"):
        findings.append("reviewer_id: reviewer must differ from submitter")
    return {"valid":not findings,"findings":findings,
            "limitations":["Identity and reviewer independence are declarations, not authenticated.",
            "The artifact bytes are not available here; digest existence is syntax-checked only.",
            "This validator does not create immutable storage or trusted timestamps."]}

def sha256_hex(data):
    if not isinstance(data,(bytes,bytearray)): raise TypeError("data must be bytes")
    return hashlib.sha256(data).hexdigest()
