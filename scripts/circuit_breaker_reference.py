"""Deterministic circuit-breaker evaluator; no network calls or live dependency control."""
from __future__ import annotations
def evaluate_circuit(*, recent_outcomes, failure_threshold: int, half_open_probe_allowed: bool = False) -> dict:
    if (not isinstance(recent_outcomes, (list, tuple)) or not recent_outcomes or any(type(x) is not bool for x in recent_outcomes) or type(failure_threshold) is not int or failure_threshold < 1):
        return {"state": "OPEN", "allow_request": False, "reason": "INVALID_INPUT"}
    failures = sum(not x for x in recent_outcomes)
    if failures >= failure_threshold:
        if half_open_probe_allowed and failures == failure_threshold and all(not x for x in recent_outcomes[-failure_threshold:]):
            return {"state": "HALF_OPEN", "allow_request": True, "reason": "ONE_CONTROLLED_PROBE"}
        return {"state": "OPEN", "allow_request": False, "reason": "FAILURE_THRESHOLD_REACHED"}
    return {"state": "CLOSED", "allow_request": True, "reason": "WITHIN_FAILURE_BUDGET"}
