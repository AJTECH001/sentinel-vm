"""MCP / agent package watcher.

Searches the public MCP registry for servers in high-risk categories and lints
each server's published metadata (name, title, description) with mcp-desc-lint.
It never downloads or runs a server -- only text the registry already publishes.

Limitation: the shadowing (MDL005) and rug-pull (MDL100-102) rules need a full
`tools/list`, which requires starting the server. In this metadata mode we feed
one synthetic tool per server, so MDL005 would false-positive on any server that
merely names common tools; it (and the below-threshold MDL010) are ignored by
default. A future live-scan mode can turn them back on. See docs/ARCHITECTURE.md.
"""

from __future__ import annotations

import sys

from mcp_desc_lint.rules import lint_tools

from sentinel.models import Finding
from sentinel.sources import mcp_registry

# mcp-desc-lint severity (info/warning/error) -> sentinel severity.
_SEV_MAP = {"error": "high", "warning": "medium", "info": "low"}

# Rules that need real tool context, or sit below the alert bar, in metadata mode.
_DEFAULT_IGNORE = ["MDL005", "MDL010"]

# High-risk categories: the kinds of server most worth impersonating or poisoning.
_DEFAULT_QUERIES = [
    "filesystem",
    "github",
    "aws",
    "shell",
    "email",
    "browser",
    "database",
    "crypto",
    "wallet",
]


def run(settings, *, search_fn=mcp_registry.search) -> list[Finding]:
    cfg = settings.watchers.get("mcp_watcher", {})
    if not cfg.get("enabled", False):
        return []
    queries = cfg.get("queries") or _DEFAULT_QUERIES
    limit = int(cfg.get("limit_per_query", 50))
    ignore = cfg.get("ignore_rules") or _DEFAULT_IGNORE

    findings: list[Finding] = []
    scanned: set[str] = set()
    for query in queries:
        try:
            servers = search_fn(query, limit=limit)
        except mcp_registry.RegistryError as exc:
            print(f"warning: mcp_watcher query {query!r} failed: {exc}", file=sys.stderr)
            continue
        for s in servers:
            key = f"{s.name}@{s.version}" if s.version else s.name
            if key in scanned:
                continue
            scanned.add(key)
            tool = {"name": s.name, "title": s.title, "description": s.description}
            for lf in lint_tools([tool], ignore=ignore):
                where = f"{lf.location}: {lf.evidence}".strip() if lf.evidence else lf.location
                findings.append(
                    Finding(
                        source="mcp_watcher",
                        target=key,
                        title=f"{lf.rule_id} in MCP server metadata",
                        severity=_SEV_MAP.get(lf.severity, "low"),
                        evidence=f"{lf.message}\n{where}",
                    )
                )
    return findings
