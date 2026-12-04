"""Pure resource/rate policy evaluation; no counters or execution are persisted."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ResourceDecision(str, Enum):
    ALLOW_REFERENCE_ONLY = "ALLOW_REFERENCE_ONLY"
    DENY = "DENY"


@dataclass(frozen=True)
class ResourceLimits:
    max_requests_per_window: int
    max_input_bytes: int
    max_output_bytes: int
    max_concurrency: int
    max_cost_units_per_window: int


@dataclass(frozen=True)
class UsageSnapshot:
    requests_in_window: int
    active_requests: int
    cost_units_in_window: int


@dataclass(frozen=True)
class ResourceResult:
    decision: ResourceDecision
    reason: str


def evaluate_resource_request(*, limits: ResourceLimits, usage: UsageSnapshot,
                              input_bytes: int, requested_output_bytes: int,
                              estimated_cost_units: int) -> ResourceResult:
    """Fail closed on invalid declarations and enforce per-snapshot ceilings."""
    if not isinstance(limits, ResourceLimits) or not isinstance(usage, UsageSnapshot):
        return ResourceResult(ResourceDecision.DENY, "invalid_policy_or_usage")
    limit_values = (limits.max_requests_per_window, limits.max_input_bytes,
                    limits.max_output_bytes, limits.max_concurrency,
                    limits.max_cost_units_per_window)
    usage_values = (usage.requests_in_window, usage.active_requests,
                    usage.cost_units_in_window)
    if any(type(v) is not int or v < 0 for v in limit_values + usage_values):
        return ResourceResult(ResourceDecision.DENY, "invalid_limit_or_usage_value")
    request_values = (input_bytes, requested_output_bytes, estimated_cost_units)
    if any(type(v) is not int or v < 0 for v in request_values):
        return ResourceResult(ResourceDecision.DENY, "invalid_request_measurement")
    if any(v == 0 for v in limit_values):
        return ResourceResult(ResourceDecision.DENY, "zero_or_disabled_limit")
    if usage.requests_in_window >= limits.max_requests_per_window:
        return ResourceResult(ResourceDecision.DENY, "rate_limit_exceeded")
    if usage.active_requests >= limits.max_concurrency:
        return ResourceResult(ResourceDecision.DENY, "concurrency_limit_exceeded")
    if input_bytes > limits.max_input_bytes:
        return ResourceResult(ResourceDecision.DENY, "input_size_limit_exceeded")
    if requested_output_bytes > limits.max_output_bytes:
        return ResourceResult(ResourceDecision.DENY, "output_size_limit_exceeded")
    if usage.cost_units_in_window + estimated_cost_units > limits.max_cost_units_per_window:
        return ResourceResult(ResourceDecision.DENY, "cost_budget_exceeded")
    return ResourceResult(ResourceDecision.ALLOW_REFERENCE_ONLY, "within_declared_limits_reference_only")
