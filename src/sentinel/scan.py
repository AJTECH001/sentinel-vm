"""Orchestrator: run enabled watchers, keep only new findings at or above the
alert threshold, rate-limit them, and send to Telegram. Persists seen
fingerprints so each finding alerts at most once.
"""

from __future__ import annotations

import sys
from pathlib import Path

from sentinel import config, state
from sentinel.alerts import telegram
from sentinel.config import SEVERITIES, Settings
from sentinel.models import Finding
from sentinel.triage import llm_triage
from sentinel.watchers import mcp_watcher, recon_diff

_WATCHERS = {"mcp_watcher": mcp_watcher.run, "recon_diff": recon_diff.run}


def gather(settings: Settings) -> list[Finding]:
    """Run every enabled watcher. A failing watcher must not sink the scan."""
    found: list[Finding] = []
    for name, fn in _WATCHERS.items():
        if not settings.watchers.get(name, {}).get("enabled", False):
            continue
        try:
            found.extend(fn(settings))
        except NotImplementedError:
            print(f"warning: watcher {name!r} is enabled but not implemented yet", file=sys.stderr)
        except Exception as exc:  # noqa: BLE001 - isolate one watcher's failure
            print(f"warning: watcher {name!r} failed: {type(exc).__name__}: {exc}", file=sys.stderr)
    return found


def scan(
    settings: Settings,
    *,
    dry_run: bool = False,
    send=telegram.send_finding,
    state_path: Path | None = None,
) -> int:
    findings = gather(settings)

    if settings.triage.get("enabled", False):
        try:
            findings = llm_triage.triage(findings)
        except NotImplementedError:
            print("warning: triage is enabled but not implemented yet; skipping", file=sys.stderr)

    seen = state.load(state_path)
    new = [f for f in findings if f.fingerprint not in seen]
    eligible = [f for f in new if config.at_or_above(f.severity, settings.min_severity)]
    eligible.sort(key=lambda f: (-SEVERITIES.index(f.severity), f.target))

    cap = max(0, int(settings.rate_limit_per_hour))
    to_send = eligible[:cap]
    suppressed = len(eligible) - len(to_send)

    if dry_run:
        for f in to_send:
            print(telegram.format_finding(f))
            print("-" * 40)
        print(
            f"[dry-run] found={len(findings)} new={len(new)} "
            f"eligible={len(eligible)} would_send={len(to_send)} suppressed={suppressed}"
        )
        return 0

    rc = 0
    sent = 0
    for f in to_send:
        try:
            send(f, settings.secrets)
        except telegram.AlertError as exc:
            print(f"error: alert delivery failed: {exc}", file=sys.stderr)
            rc = 1
            break  # leave the rest unseen so a later run retries them
        seen.add(f.fingerprint)
        sent += 1

    state.save(seen, state_path)
    msg = f"scan: found={len(findings)} new={len(new)} eligible={len(eligible)} sent={sent}"
    if suppressed:
        msg += f" suppressed={suppressed} (rate limit {cap}/run)"
    print(msg)
    return rc
