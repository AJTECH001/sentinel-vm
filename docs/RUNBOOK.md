# Runbook

## 0. Repo + alerts (no VM needed)
- [x] Repo, CI, pre-commit
- [ ] Create the GitHub repo and push
- [ ] Add `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` repo secrets and run **Alert test**

The steps below are for the VM phase (recon diff + honeypot).

## 1. Provision VM (TODO)
- [ ] Oracle Cloud account and Always Free ARM instance (Ubuntu LTS)
- [ ] Apply `infra/cloud-init.yaml`
- [ ] Run `infra/harden.sh`
- [ ] Join Tailscale; close public SSH

## 2. Alerts (TODO)
- [ ] Create a Telegram bot via @BotFather and get the chat ID
- [ ] Fill in `.env`; send a test alert

## 3. Deploy modules (TODO)
- [ ] Install the systemd timers from `infra/systemd/`

## Incident: VM suspected compromised
1. Snapshot it for forensics, then stop it
2. Rotate every secret in `.env`
3. Rebuild from cloud-init
