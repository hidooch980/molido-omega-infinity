"""Reference-only decision conflict evaluator for Molido governance.

This module classifies conflicting recommendations. It never approves, executes,
publishes, spends, deploys, or changes a governance record.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


RISK_LEVELS = {"L0", "L1", "L2", "L3", "L4"}


@dataclass(frozen=True)
class Proposal:
    proposal_id: str
    decision_key: str
    authority_scope: str
    authority_rank: int
    recommendation: str
    risk_level: str
    evidence_ids: tuple[str, ...] = ()
    dissent_recorded: bool = False
    oversight_stop: bool = False


@dataclass(frozen=True)
class ConflictDecision:
    status: str
    selected_recommendation: str | None
    proposal_ids: tuple[str, ...]
    reasons: tuple[str, ...]
    requires_human_approval: bool


def evaluate_conflict(proposals: Iterable[Proposal]) -> ConflictDecision:
    """Return a fail-closed classification; never authorizes or invokes actions."""
    try:
        items = tuple(proposals)
    except (TypeError, ValueError):
        items = ()

    ids = tuple(p.proposal_id if isinstance(p, Proposal) and isinstance(p.proposal_id, str) else "" for p in items)

    def result(status, selected=None, reasons=(), human=False):
        return ConflictDecision(status, selected, ids, tuple(reasons), human)

    if not items:
        return result("INVALID_INPUT", reasons=("at least one proposal is required",), human=True)

    for p in items:
        if not isinstance(p, Proposal):
            return result("INVALID_INPUT", reasons=("every item must be a Proposal record",), human=True)
        if not all(isinstance(value, str) and value.strip() for value in
                   (p.proposal_id, p.decision_key, p.authority_scope, p.recommendation, p.risk_level)):
            return result("INVALID_INPUT", reasons=("required proposal identity or scope is blank or malformed",), human=True)
        if not isinstance(p.evidence_ids, (tuple, list)) or any(
            not isinstance(e, str) or not e.strip() for e in p.evidence_ids
        ):
            return result("INVALID_INPUT", reasons=("evidence references must be a list of non-blank strings",), human=True)
        if not isinstance(p.dissent_recorded, bool) or not isinstance(p.oversight_stop, bool):
            return result("INVALID_INPUT", reasons=("dissent and oversight-stop flags must be boolean",), human=True)

    if len(set(ids)) != len(ids):
        return result("INVALID_INPUT", reasons=("proposal IDs must be unique",), human=True)
    if len({p.decision_key for p in items}) != 1:
        return result("INVALID_INPUT", reasons=("all proposals must address the same decision key",), human=True)
    if any(p.risk_level not in RISK_LEVELS for p in items):
        return result("INVALID_INPUT", reasons=("unknown risk level",), human=True)
    if any(not isinstance(p.authority_rank, int) or isinstance(p.authority_rank, bool)
           or p.authority_rank < 0 for p in items):
        return result("INVALID_INPUT", reasons=("authority rank must be a non-negative integer",), human=True)

    if any(p.oversight_stop for p in items):
        return result("BLOCKED_OVERSIGHT_STOP",
                      reasons=("an oversight stop is active; only independent authorized human review may clear it",),
                      human=True)

    missing = [p.proposal_id for p in items if not p.evidence_ids]
    if missing:
        return result("HOLD_INSUFFICIENT_EVIDENCE",
                      reasons=("evidence is missing for: " + ", ".join(missing),),
                      human=True)

    recommendations = {p.recommendation for p in items}
    if len(recommendations) == 1:
        if any(p.dissent_recorded for p in items):
            return result("HUMAN_ESCALATION", reasons=("recorded dissent requires disposition before decision closure",), human=True)
        return result("CONSISTENT_RECOMMENDATION", next(iter(recommendations)),
                      ("recommendations agree; this is not an approval or execution authorization",), False)

    if any(p.risk_level in {"L3", "L4"} for p in items):
        return result("HUMAN_ESCALATION",
                      reasons=("high-risk disagreement cannot be resolved by automated authority ranking",),
                      human=True)
    if any(p.dissent_recorded for p in items):
        return result("HUMAN_ESCALATION",
                      reasons=("recorded dissent must be reviewed and dispositioned by an authorized human",),
                      human=True)

    scopes = {p.authority_scope for p in items}
    if len(scopes) == 1:
        highest = max(p.authority_rank for p in items)
        leaders = [p for p in items if p.authority_rank == highest]
        leader_recommendations = {p.recommendation for p in leaders}
        if len(leader_recommendations) == 1:
            return result("PRECEDENCE_RECOMMENDATION_ONLY",
                          next(iter(leader_recommendations)),
                          ("strictly higher authority scope rank identifies a recommendation only; human approval remains required before consequential action",),
                          True)

    return result("HUMAN_ESCALATION",
                  reasons=("no unambiguous in-scope authority precedence; preserve all positions and escalate",),
                  human=True)
