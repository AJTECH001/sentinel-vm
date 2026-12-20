"""Telegram alerting. Stdlib only: no third-party HTTP dependency."""

from __future__ import annotations

import html
import json
import urllib.request

from sentinel.config import Secrets
from sentinel.models import Finding

API = "https://api.telegram.org/bot{token}/sendMessage"
MAX_LEN = 4000  # Telegram hard limit is 4096
ICONS = {"low": "🔵", "medium": "🟡", "high": "🟠", "critical": "🔴"}


class AlertError(RuntimeError):
    pass


def format_finding(f: Finding) -> str:
    """Render a finding as Telegram HTML. All untrusted fields are escaped."""
    esc = html.escape
    text = (
        f"{ICONS[f.severity]} <b>{esc(f.severity.upper())}</b> · {esc(f.source)}\n"
        f"<b>{esc(f.title)}</b>\n"
        f"Target: <code>{esc(f.target)}</code>\n"
    )
    if f.evidence:
        text += f"<pre>{esc(f.evidence[:1500])}</pre>\n"
    text += f"<i>{esc(f.ts)} · {f.fingerprint[:12]}</i>"
    return text[:MAX_LEN]


def send(text: str, secrets: Secrets, *, timeout: float = 10) -> None:
    if not (secrets.telegram_bot_token and secrets.telegram_chat_id):
        raise AlertError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set")
    body = json.dumps(
        {
            "chat_id": secrets.telegram_chat_id,
            "text": text[:MAX_LEN],
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    ).encode()
    req = urllib.request.Request(  # noqa: S310 - fixed https URL
        API.format(token=secrets.telegram_bot_token),
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            payload = json.loads(resp.read())
    except Exception as exc:  # never echo the URL: it contains the bot token
        raise AlertError(f"Telegram request failed: {type(exc).__name__}") from None
    if not payload.get("ok"):
        raise AlertError(f"Telegram API error: {payload.get('description', 'unknown')}")


def send_finding(f: Finding, secrets: Secrets) -> None:
    send(format_finding(f), secrets)
