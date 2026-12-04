"""Deterministic risk register scoring reference; no automatic risk acceptance."""
SEVERITY={"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}
LIKELIHOOD={"RARE":1,"UNLIKELY":2,"POSSIBLE":3,"LIKELY":4}
def score_risk(item):
    if not isinstance(item,dict): return {"valid":False,"findings":["risk item must be a mapping"]}
    findings=[]
    for key in ("risk_id","description","owner","mitigation","status","severity","likelihood"):
        if not str(item.get(key,"")).strip(): findings.append(f"{key}: missing")
    sev=SEVERITY.get(item.get("severity")); like=LIKELIHOOD.get(item.get("likelihood"))
    if sev is None: findings.append("severity: invalid")
    if like is None: findings.append("likelihood: invalid")
    if item.get("status") not in ("OPEN","MITIGATING","ACCEPTED","CLOSED"): findings.append("status: invalid")
    score=sev*like if sev is not None and like is not None else None
    if item.get("status")=="ACCEPTED" and not str(item.get("acceptance_approver","")).strip():
        findings.append("acceptance_approver: required for accepted risk")
    if item.get("status")=="CLOSED" and not str(item.get("closure_evidence","")).strip():
        findings.append("closure_evidence: required for closed risk")
    return {"valid":not findings,"risk_score":score,
            "band":("CRITICAL" if score>=12 else "HIGH" if score>=8 else "MEDIUM" if score>=4 else "LOW") if score else None,
            "findings":findings,"auto_accepted":False}
