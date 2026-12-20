"""Load settings from YAML + secrets from the environment."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SEVERITIES = ("low", "medium", "high", "critical")
DEFAULT_SETTINGS = Path("config/settings.yaml")
EXAMPLE_SETTINGS = Path("config/settings.example.yaml")


@dataclass(frozen=True)
class Secrets:
    telegram_bot_token: str | None
    telegram_chat_id: str | None
    anthropic_api_key: str | None

    @classmethod
    def from_env(cls) -> Secrets:
        return cls(
            telegram_bot_token=os.environ.get("TELEGRAM_BOT_TOKEN") or None,
            telegram_chat_id=os.environ.get("TELEGRAM_CHAT_ID") or None,
            anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY") or None,
        )


@dataclass(frozen=True)
class Settings:
    min_severity: str = "medium"
    rate_limit_per_hour: int = 20
    watchers: dict = field(default_factory=dict)
    triage: dict = field(default_factory=dict)
    secrets: Secrets = field(default_factory=Secrets.from_env)


def load(path: Path | None = None) -> Settings:
    """Load settings. Falls back to the example file so CI works without a real config."""
    if path is None:
        path = DEFAULT_SETTINGS if DEFAULT_SETTINGS.exists() else EXAMPLE_SETTINGS
    raw = yaml.safe_load(path.read_text()) if path.exists() else {}
    raw = raw or {}
    alerts = raw.get("alerts", {})
    min_sev = alerts.get("min_severity", "medium")
    if min_sev not in SEVERITIES:
        raise ValueError(f"alerts.min_severity must be one of {SEVERITIES}, got {min_sev!r}")
    return Settings(
        min_severity=min_sev,
        rate_limit_per_hour=int(alerts.get("rate_limit_per_hour", 20)),
        watchers=raw.get("watchers", {}),
        triage=raw.get("triage", {}),
        secrets=Secrets.from_env(),
    )


def at_or_above(severity: str, threshold: str) -> bool:
    return SEVERITIES.index(severity) >= SEVERITIES.index(threshold)
