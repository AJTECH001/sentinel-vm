# Decision log

| Date | Decision | Why |
|---|---|---|
| 2026-12-19 | ~~Host on Oracle Always Free ARM~~ | Superseded 2026-12-20 |
| 2026-12-19 | Honeypot on a separate VM | It will be attacked, so it must hold no secrets |
| 2026-12-19 | MCP watcher built first | Cheapest, unique niche, uses mcp-desc-lint |
| 2026-12-20 | Watchers run on GitHub Actions cron | Free with no card; Oracle signup blocked by card verification |
| 2026-12-20 | VM (Oracle/other) only for recon diff + honeypot | GitHub terms forbid attack traffic from runners |
| 2026-12-20 | Python 3.11+, uv + lockfile, ruff, pytest, gitleaks | Standard, reproducible, secrets never committed |
| 2026-12-20 | Telegram client uses stdlib only | One less dependency to trust; token never appears in errors |
| 2026-12-20 | Public repo | Proof of work + unlimited Actions minutes |
| 2026-12-20 | Findings go to Telegram only; logs show counts, state stores fingerprints only | Public repo means public Action logs/artifacts; unreported findings must not leak before disclosure |
