# Security

- Secrets live only in `.env` (local) or GitHub Actions secrets. Never commit them; pre-commit and CI run gitleaks.
- Data from watchers (package descriptions, scan output) is **untrusted**. It is HTML-escaped before alerting and must never be executed or allowed to steer the LLM triage step into actions.
- Report a vulnerability in this project privately to the maintainer. Do not open a public issue.
