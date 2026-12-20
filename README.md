# sentinel-vm

An always-on security sensor for the company. It watches for live attacks and new bugs, and sends only the alerts that matter to Telegram.

Watchers run as scheduled **GitHub Actions** jobs (free, no server). The honeypot needs a VM and comes last.

> Status: **phase 1 done**: config, finding model, Telegram alerts, CLI, CI. Watchers are next.

## What it does

| Module | Catches | Where |
|---|---|---|
| MCP / package watcher | Malicious or poisoned MCP servers and agent packages (npm, PyPI, MCP registries), scanned with `mcp-desc-lint` | `sentinel/watchers/mcp_watcher.py` |
| Recon diff | New subdomains, exposed panels and CVE matches on **owned or authorised** assets | `sentinel/watchers/recon_diff.py` |
| Honeypot | Live attacks: IPs, payloads, credentials, malware | `honeypot/` (T-Pot, separate VM) |
| LLM triage | Cuts noise: summarises, ranks and dedupes alerts | `sentinel/triage/llm_triage.py` |
| Alerts | Pushes high-signal findings to Telegram | `sentinel/alerts/telegram.py` |

## Layout

```
sentinel-vm/
├── src/sentinel/      Python package: watchers → triage → alerts, cli.py
├── tests/             pytest suite (runs in CI)
├── config/            settings + scope templates (*.example; real copies are gitignored)
├── docs/              architecture, scope rules, runbook, decision log
├── infra/             VM provisioning for the honeypot phase (cloud-init, hardening)
├── honeypot/          T-Pot notes
├── .github/workflows/ ci.yml (lint, test, gitleaks), alert-test.yml (manual)
├── data/ logs/        runtime state (gitignored)
├── pyproject.toml     deps + ruff + pytest config; uv.lock pins every version
└── .pre-commit-config.yaml
```

## Build order

1. ✅ Foundation + Telegram alerts
2. MCP watcher + mcp-desc-lint (scheduled Action)
3. LLM triage
4. Recon diff on authorised scopes (needs a VM: no attack traffic from GitHub runners)
5. Honeypot (separate VM)

## Development

```bash
uv sync                          # install deps from the lockfile
uv run pytest                    # tests
uv run ruff check . && uv run ruff format --check .
uvx pre-commit install           # run lint + gitleaks before every commit
uv run sentinel alert-test --dry-run
```

## Send a real test alert

1. Create a bot with @BotFather and get your chat ID.
2. Locally: `cp .env.example .env`, fill it in, then `set -a; . ./.env; set +a; uv run sentinel alert-test`
3. On GitHub: add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as repo secrets, then run the **Alert test** workflow.
