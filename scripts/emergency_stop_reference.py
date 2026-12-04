"""Fail-closed scoped emergency-stop state evaluator (reference only)."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
SCOPES = ("GLOBAL", "TENANT", "PRINCIPAL", "AGENT", "TOOL", "OPERATION")
class StopState(str, Enum):
    STOPPED = "STOPPED"
    PAUSED = "PAUSED"
    RUNNING = "RUNNING"
@dataclass(frozen=True)
class StopDirective:
    scope: str
    target_id: str
    state: StopState
    directive_id: str
def evaluate_stop(directives, *, tenant_id: str, principal_id: str, agent_id: str, tool_id: str, operation_id: str) -> dict:
    """Stop dominates pause; RUNNING never overrides a matching stop."""
    targets = {"GLOBAL": "*", "TENANT": tenant_id, "PRINCIPAL": principal_id, "AGENT": agent_id, "TOOL": tool_id, "OPERATION": operation_id}
    matched, seen = [], set()
    for item in directives:
        if not isinstance(item, StopDirective):
            return {"allowed": False, "state": "STOPPED", "reason": "INVALID_DIRECTIVE"}
        if item.scope not in SCOPES or not item.directive_id or item.directive_id in seen or not isinstance(item.state, StopState) or not isinstance(item.target_id, str) or not item.target_id.strip():
            return {"allowed": False, "state": "STOPPED", "reason": "MALFORMED_OR_DUPLICATE_DIRECTIVE"}
        seen.add(item.directive_id)
        if item.scope == "GLOBAL":
            if item.target_id != "*":
                return {"allowed": False, "state": "STOPPED", "reason": "INVALID_GLOBAL_TARGET"}
        elif item.target_id == "*":
            return {"allowed": False, "state": "STOPPED", "reason": "WILDCARD_SCOPE_REJECTED"}
        if item.target_id == targets[item.scope]:
            matched.append(item)
    if any(x.state == StopState.STOPPED for x in matched):
        state = StopState.STOPPED
    elif any(x.state == StopState.PAUSED for x in matched):
        state = StopState.PAUSED
    else:
        state = StopState.RUNNING
    return {"allowed": state == StopState.RUNNING, "state": state.value, "matched_directive_ids": sorted(x.directive_id for x in matched), "reason": "NO_ACTIVE_STOP" if state == StopState.RUNNING else "STOP_SCOPE_ACTIVE"}
