"""Persisted 'already alerted' set: one finding fingerprint per line.

Kept in data/seen.txt so each finding alerts at most once. On GitHub Actions
this file is carried between runs via actions/cache; losing it only risks a
repeat alert, never a missed one.
"""

from __future__ import annotations

from pathlib import Path

DEFAULT_STATE = Path("data/seen.txt")


def load(path: Path | None = None) -> set[str]:
    path = path or DEFAULT_STATE
    if not path.exists():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def save(seen: set[str], path: Path | None = None) -> None:
    path = path or DEFAULT_STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(sorted(seen))
    path.write_text(body + "\n" if body else "", encoding="utf-8")
