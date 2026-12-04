"""Reference-only secret detection and safe redaction helpers.

Scans only caller-supplied text. Never reads environment variables, files,
process memory, or GitHub secrets. Findings expose categories and offsets,
never matched secret values.
"""
from __future__ import annotations

from dataclasses import dataclass
import re


_PATTERNS = (
    ("PRIVATE_KEY", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("GITHUB_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("AWS_ACCESS_KEY_ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("GENERIC_SECRET_ASSIGNMENT", re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*['\"]?[^\s,'\";]{8,}"
    )),
)


@dataclass(frozen=True)
class SecretFinding:
    category: str
    start: int
    end: int


@dataclass(frozen=True)
class ScanReport:
    findings: tuple[SecretFinding, ...]
    redacted_text: str

    @property
    def has_findings(self) -> bool:
        return bool(self.findings)


def scan_and_redact(text: str) -> ScanReport:
    """Return redacted text and metadata only; reject non-text input."""
    if not isinstance(text, str):
        raise TypeError("text_must_be_string")
    matches: list[tuple[int, int, str]] = []
    for category, pattern in _PATTERNS:
        for match in pattern.finditer(text):
            matches.append((match.start(), match.end(), category))
    matches.sort(key=lambda item: (item[0], -(item[1] - item[0]), item[2]))

    # Merge overlaps so nested patterns cannot leak a suffix.
    merged: list[tuple[int, int, set[str]]] = []
    for start, end, category in matches:
        if merged and start < merged[-1][1]:
            old_start, old_end, categories = merged[-1]
            merged[-1] = (old_start, max(old_end, end), categories | {category})
        else:
            merged.append((start, end, {category}))

    output: list[str] = []
    findings: list[SecretFinding] = []
    cursor = 0
    for start, end, categories in merged:
        output.append(text[cursor:start])
        output.append("[REDACTED]")
        findings.extend(SecretFinding(category, start, end) for category in sorted(categories))
        cursor = end
    output.append(text[cursor:])
    return ScanReport(tuple(findings), "".join(output))
