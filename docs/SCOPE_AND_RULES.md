# Scope and rules of engagement

Read this before enabling any module that sends traffic.

1. **Active scanning** (recon_diff) only against entries in `config/scopes.yaml`, each with proof of authorisation. Re-check bug bounty scopes before every new target.
2. **Passive collection** (mcp_watcher) downloads and reads public packages. It never installs or runs them outside a sandbox.
3. **Honeypot** runs on its own VM, holds no secrets, and has no route to sentinel except the event export.
4. **Cloud ToS:** no outbound scanning of third parties from Oracle or AWS. Honeypots receive traffic only.
5. **Disclosure:** malicious packages go to the registry security team and the maintainer before any public write-up.
6. **Secrets** live only in `.env` on the VM. Rotate them if the VM is ever suspected compromised.
7. **Public repo hygiene:** workflow logs and artifacts are public. Never print finding details, targets or evidence to logs. Logs carry counts only; saved state carries fingerprints only.
