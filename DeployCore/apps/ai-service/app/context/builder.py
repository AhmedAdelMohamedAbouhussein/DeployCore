"""
A2 — Context Builder (Wave 3)
Prepares log content safely before any LLM call:
  1. Redacts JWTs, Bearer tokens, API keys, passwords, emails, and IPv4 addresses.
  2. Deduplicates repeated log lines (preserving count).
  3. Orders error/critical lines first so diagnostic signal survives truncation.
  4. Fits output inside a configurable character/token budget (~4 chars per token).
"""
import re
from typing import Dict, List, Tuple

REDACTION_PATTERNS: List[Tuple[re.Pattern, str]] = [
    # JWTs (three base64url segments)
    (re.compile(r"eyJ[a-zA-Z0-9_-]+\.eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+"), "[REDACTED]"),
    # Bearer tokens
    (re.compile(r"(?i)(bearer\s+)[a-zA-Z0-9\-._~+/]+=*"), r"\1[REDACTED]"),
    # Generic key=value / key: value secrets
    (
        re.compile(r"(?i)(password|passwd|secret|api_key|apikey|token|db_pass)(\s*[:=]\s*)([^\s,&\"']+)"),
        r"\1\2[REDACTED]",
    ),
    # Email addresses
    (re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"), "[REDACTED]"),
    # IPv4 addresses
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED]"),
]

ERROR_HINT = re.compile(r"(?i)(error|exception|fatal|crash|oomkilled|eaccess|eacces|fail|timeout|5\d{2})")


def redact_secrets(text: str) -> str:
    result = text or ""
    for pattern, replacement in REDACTION_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def build_diagnostic_context(raw_logs: List[str], token_budget: int = 3000) -> Dict[str, object]:
    """Redacts, deduplicates, prioritizes errors, and fits within token_budget."""
    counts: Dict[str, int] = {}
    order: List[str] = []

    for line in raw_logs or []:
        sanitized = redact_secrets(str(line).strip())
        if not sanitized:
            continue
        if sanitized not in counts:
            counts[sanitized] = 0
            order.append(sanitized)
        counts[sanitized] += 1

    # Errors first, preserving original relative order within each bucket
    error_lines = [l for l in order if ERROR_HINT.search(l)]
    other_lines = [l for l in order if not ERROR_HINT.search(l)]
    prioritized = error_lines + other_lines

    char_budget = max(200, token_budget * 4)
    selected: List[str] = []
    used = 0
    truncated = False

    for line in prioritized:
        formatted = f"{line} (x{counts[line]})" if counts[line] > 1 else line
        if used + len(formatted) + 1 > char_budget:
            truncated = True
            break
        selected.append(formatted)
        used += len(formatted) + 1

    return {
        "text": "\n".join(selected),
        "original_lines": len(raw_logs or []),
        "deduplicated_lines": len(order),
        "included_lines": len(selected),
        "truncated": truncated,
    }
