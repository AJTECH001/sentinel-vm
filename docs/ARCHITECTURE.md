# Architecture

```
            ┌──────────────── VM 1: sentinel (Oracle Always Free ARM) ───────────────┐
            │                                                                        │
 npm/PyPI/  │  mcp_watcher ──┐                                                       │
 MCP reg ──►│                │                                                       │
            │  recon_diff ───┼──► findings (JSONL in data/) ──► llm_triage ──► alerts├──► Telegram
 scopes ───►│                │                                                       │
            └────────────────┼───────────────────────────────────────────────────────┘
                             │
            ┌── VM 2: honeypot (T-Pot, isolated, assume compromised) ──┐
 internet ─►│  T-Pot ──► Elasticsearch ──► exporter ────────────────────┼──► (forwards events)
            └───────────────────────────────────────────────────────────┘
```

## Data contract

Every module writes findings as one JSON object per line:

```json
{"ts": "2026-12-19T12:00:00Z", "source": "mcp_watcher", "target": "npm:some-mcp-server@1.2.0",
 "title": "Tool description contains hidden instruction", "severity": "high",
 "evidence": "...", "fingerprint": "sha256-of-source+target+title"}
```

`fingerprint` is used to dedupe, so the same finding never alerts twice.

## Open questions
- Where state lives: flat JSONL or SQLite?
- How the honeypot forwards to sentinel: pull, or push over Tailscale?
