"""Shared finding format. See docs/ARCHITECTURE.md (Data contract)."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

from sentinel.config import SEVERITIES


@dataclass
class Finding:
    source: str
    target: str
    title: str
    severity: str
    evidence: str = ""
    ts: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))

    def __post_init__(self) -> None:
        if self.severity not in SEVERITIES:
            raise ValueError(f"severity must be one of {SEVERITIES}, got {self.severity!r}")

    @property
    def fingerprint(self) -> str:
        key = f"{self.source}|{self.target}|{self.title}".encode()
        return hashlib.sha256(key).hexdigest()

    def to_dict(self) -> dict:
        return {**asdict(self), "fingerprint": self.fingerprint}
