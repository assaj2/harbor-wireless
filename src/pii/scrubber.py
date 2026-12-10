"""Deterministic PII scrub + second-detector catch net.

Structured intake → scrub before storage/models → vault originals.
No training on real ticket data; synthetic allowed for demos.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.common.config import VAULT_DIR

# Deterministic patterns (emails, phones, cards, national IDs, IPs, secrets)
PATTERNS: list[tuple[str, str, str]] = [
    ("email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "Email"),
    ("phone", r"(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}", "Phone"),
    ("card", r"\b(?:\d[ -]*?){13,19}\b", "Card"),
    ("ssn", r"\b\d{3}-\d{2}-\d{4}\b", "NationalID"),
    ("ipv4", r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b", "IP"),
    ("password", r"(?i)(?:password|passwd|pwd)\s*[:=]\s*\S+", "Password"),
    ("api_key", r"(?i)(?:api[_-]?key|token|secret|bearer)\s*[:=]\s*[A-Za-z0-9_\-./+=]{12,}", "APIKey"),
    ("private_key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "PrivateKey"),
]

# Lightweight NER-style placeholders (names/addresses/orgs/DOB)
NER_PATTERNS: list[tuple[str, str, str]] = [
    ("person", r"\b(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b", "Person"),
    ("person2", r"\b(?:my name is|I am|I'm)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", "Person"),
    ("org", r"\b(?:Harbor Wireless|Acme Corp|Contoso|Northwind|Fabrikam)\b", "Org"),
    ("address", r"\b\d{1,5}\s+[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?\s+(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Lane|Ln|Dr|Drive)\b", "Address"),
    ("dob", r"(?i)\b(?:DOB|date of birth)\s*[:=]?\s*\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", "DOB"),
]

# Second detector: catch residual high-confidence PII shapes
SECOND_DETECTOR = [
    ("email_loose", re.compile(r"\S+@\S+\.\S+")),
    ("phone_loose", re.compile(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b")),
    ("key_like", re.compile(r"\b(?:sk|pk|ghp|gho|xox[baprs])-[A-Za-z0-9\-_]{10,}\b")),
]


@dataclass
class PIIScrubResult:
    scrubbed: str
    vault_id: str
    findings: list[dict[str, Any]] = field(default_factory=list)
    quarantined: bool = False
    second_detector_hits: list[str] = field(default_factory=list)
    model_boundary_blocked: bool = False

    def to_model_safe(self) -> str:
        """Block at model boundary if quarantined."""
        if self.quarantined or self.model_boundary_blocked:
            raise PermissionError(
                f"PII quarantine blocks model boundary (vault_id={self.vault_id})"
            )
        return self.scrubbed


def _vault_write(original: str, meta: dict[str, Any]) -> str:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(original.encode("utf-8")).hexdigest()[:16]
    vault_id = f"vault_{digest}"
    path = VAULT_DIR / f"{vault_id}.json"
    if not path.exists():
        payload = {
            "vault_id": vault_id,
            "stored_at": datetime.now(timezone.utc).isoformat(),
            "original": original,
            "meta": meta,
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return vault_id


def scrub_text(text: str, *, ticket_id: str | None = None) -> PIIScrubResult:
    """Scrub PII deterministically; vault original; run second detector."""
    findings: list[dict[str, Any]] = []
    counters: dict[str, int] = {}
    scrubbed = text

    for kind, pattern, label in PATTERNS + NER_PATTERNS:
        compiled = re.compile(pattern)

        def _repl(match: re.Match[str], *, _kind: str = kind, _label: str = label) -> str:
            counters[_label] = counters.get(_label, 0) + 1
            token = f"{_label}_{counters[_label]}"
            if _label == "Password":
                token = "Password_redacted"
            findings.append(
                {
                    "kind": _kind,
                    "label": _label,
                    "token": token,
                    "span": match.group(0)[:40],
                }
            )
            return token

        scrubbed = compiled.sub(_repl, scrubbed)

    # Password field special-case already handled; normalize leftover Password_N
    scrubbed = re.sub(r"Password_\d+", "Password_redacted", scrubbed)

    vault_id = _vault_write(
        text,
        {"ticket_id": ticket_id, "finding_count": len(findings)},
    )

    second_hits: list[str] = []
    for name, rx in SECOND_DETECTOR:
        if rx.search(scrubbed):
            second_hits.append(name)

    # High-confidence residual → quarantine
    quarantined = bool(second_hits)
    # Soft scrub residual emails/phones before quarantine storage copy
    if quarantined:
        scrubbed = SECOND_DETECTOR[0][1].sub("Email_QUARANTINE", scrubbed)
        scrubbed = SECOND_DETECTOR[1][1].sub("Phone_QUARANTINE", scrubbed)
        scrubbed = SECOND_DETECTOR[2][1].sub("Secret_QUARANTINE", scrubbed)

    return PIIScrubResult(
        scrubbed=scrubbed,
        vault_id=vault_id,
        findings=findings,
        quarantined=quarantined,
        second_detector_hits=second_hits,
        model_boundary_blocked=quarantined,
    )
