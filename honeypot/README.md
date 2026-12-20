# Honeypot (phase 5)

- Tool: T-Pot (https://github.com/telekom-security/tpotce). Check ARM64 support for the current release.
- Runs on its **own VM**, never on sentinel.
- The admin UI is reached over Tailscale only.
- Export: a small script ships high-value events (new payloads, new malware hashes) to sentinel's findings format.
