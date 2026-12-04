"""Pure, non-dispatching capability checks for a future tool broker."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class BrokerDecision(str, Enum):
    ALLOW_REFERENCE_ONLY = "ALLOW_REFERENCE_ONLY"
    DENY = "DENY"


@dataclass(frozen=True)
class CapabilityGrant:
    grant_id: str
    principal_id: str
    tenant_id: str
    tool_id: str
    operation: str
    resource_scope: str
    expires_at: str


@dataclass(frozen=True)
class BrokerResult:
    decision: BrokerDecision
    reason: str


def evaluate_capability(*, principal_id: str, tenant_id: str, tool_id: str,
                         operation: str, resource_id: str,
                         grants: tuple[CapabilityGrant, ...],
                         registered_tools: frozenset[str], now: datetime,
                         stopped_scopes: frozenset[str] = frozenset()) -> BrokerResult:
    """Check exact capability equality. This function never dispatches a tool."""
    fields = (principal_id, tenant_id, tool_id, operation, resource_id)
    if any(not isinstance(value, str) or not value or value.strip() != value for value in fields):
        return BrokerResult(BrokerDecision.DENY, "invalid_request_scope")
    if now.tzinfo is None or now.utcoffset() is None:
        return BrokerResult(BrokerDecision.DENY, "timezone_aware_clock_required")
    if tool_id not in registered_tools:
        return BrokerResult(BrokerDecision.DENY, "tool_not_registered")
    if "*" in registered_tools:
        return BrokerResult(BrokerDecision.DENY, "wildcard_tool_registry_forbidden")
    if any(scope in stopped_scopes for scope in ("system", f"tenant:{tenant_id}",
                                                   f"principal:{principal_id}",
                                                   f"tool:{tool_id}")):
        return BrokerResult(BrokerDecision.DENY, "emergency_stop_active")
    if not grants:
        return BrokerResult(BrokerDecision.DENY, "no_capability_grant")

    matched = False
    seen_ids: set[str] = set()
    for grant in grants:
        if not isinstance(grant, CapabilityGrant) or not grant.grant_id:
            return BrokerResult(BrokerDecision.DENY, "malformed_grant")
        if grant.grant_id in seen_ids:
            return BrokerResult(BrokerDecision.DENY, "duplicate_grant_id")
        seen_ids.add(grant.grant_id)
        if "*" in (grant.principal_id, grant.tenant_id, grant.tool_id,
                   grant.operation, grant.resource_scope):
            return BrokerResult(BrokerDecision.DENY, "wildcard_grant_forbidden")
        try:
            expiry = datetime.fromisoformat(grant.expires_at.replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            return BrokerResult(BrokerDecision.DENY, "invalid_grant_expiry")
        if expiry.tzinfo is None or expiry.utcoffset() is None:
            return BrokerResult(BrokerDecision.DENY, "invalid_grant_expiry")
        if expiry <= now:
            continue
        if (grant.principal_id, grant.tenant_id, grant.tool_id, grant.operation,
            grant.resource_scope) == (principal_id, tenant_id, tool_id, operation, resource_id):
            matched = True
    if not matched:
        return BrokerResult(BrokerDecision.DENY, "no_exact_active_capability")
    return BrokerResult(BrokerDecision.ALLOW_REFERENCE_ONLY, "exact_capability_match_reference_only")
