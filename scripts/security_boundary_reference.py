"""Fail-closed reference checks for tenant and content trust boundaries.

This module is a pure policy reference. It is not authentication, storage,
network middleware, an LLM prompt firewall, or a production authorization
boundary. Callers must not treat a returned ALLOW as permission to execute.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Decision(str, Enum):
    ALLOW_REFERENCE = "ALLOW_REFERENCE"
    DENY = "DENY"


@dataclass(frozen=True)
class Principal:
    subject_id: str
    tenant_id: str
    authenticated: bool
    active: bool
    permissions: frozenset[str]


@dataclass(frozen=True)
class Resource:
    resource_id: str
    tenant_id: str
    resource_type: str


@dataclass(frozen=True)
class AccessResult:
    decision: Decision
    reason: str


def evaluate_tenant_access(
    principal: Principal | None,
    resource: Resource | None,
    action: str,
) -> AccessResult:
    """Evaluate exact tenant and permission equality; deny on ambiguity."""
    if principal is None or resource is None:
        return AccessResult(Decision.DENY, "missing_principal_or_resource")
    if not principal.subject_id.strip() or not principal.tenant_id.strip():
        return AccessResult(Decision.DENY, "missing_principal_identity")
    if not resource.resource_id.strip() or not resource.tenant_id.strip():
        return AccessResult(Decision.DENY, "missing_resource_identity")
    if not isinstance(action, str) or not action.strip() or action.strip() != action:
        return AccessResult(Decision.DENY, "invalid_action")
    if not principal.authenticated:
        return AccessResult(Decision.DENY, "principal_not_authenticated")
    if not principal.active:
        return AccessResult(Decision.DENY, "principal_inactive")
    if principal.tenant_id != resource.tenant_id:
        return AccessResult(Decision.DENY, "tenant_mismatch")
    if action not in principal.permissions:
        return AccessResult(Decision.DENY, "permission_not_granted")
    if "*" in principal.permissions:
        return AccessResult(Decision.DENY, "wildcard_permission_forbidden")
    return AccessResult(Decision.ALLOW_REFERENCE, "exact_scope_match_reference_only")


class ContentSource(str, Enum):
    TRUSTED_POLICY = "TRUSTED_POLICY"
    USER_INPUT = "USER_INPUT"
    RETRIEVED_CONTENT = "RETRIEVED_CONTENT"
    TOOL_OUTPUT = "TOOL_OUTPUT"


@dataclass(frozen=True)
class ContentSegment:
    source: ContentSource
    text: str


@dataclass(frozen=True)
class ContextPartition:
    trusted_policy: tuple[str, ...]
    untrusted_content: tuple[tuple[str, str], ...]


def partition_context(segments: list[ContentSegment]) -> ContextPartition:
    """Keep policy and untrusted content in separate typed collections."""
    trusted: list[str] = []
    untrusted: list[tuple[str, str]] = []
    for segment in segments:
        if not isinstance(segment, ContentSegment) or not isinstance(segment.source, ContentSource):
            raise ValueError("unknown_content_source")
        if not isinstance(segment.text, str) or not segment.text.strip():
            raise ValueError("empty_or_invalid_content")
        if segment.source is ContentSource.TRUSTED_POLICY:
            trusted.append(segment.text)
        else:
            untrusted.append((segment.source.value, segment.text))
    return ContextPartition(tuple(trusted), tuple(untrusted))


def content_can_grant_capability(source: ContentSource | str) -> bool:
    """Content is never an authority source; unknown labels fail closed."""
    try:
        ContentSource(source)
    except (ValueError, TypeError):
        return False
    return False
