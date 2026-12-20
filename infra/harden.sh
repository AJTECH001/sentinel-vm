#!/usr/bin/env bash
# TODO: VM hardening. Run once after first boot.
set -euo pipefail
# - disable password + root SSH login
# - enable unattended-upgrades
# - install Tailscale, then restrict SSH to the tailscale0 interface
# - create a non-root 'sentinel' service user
echo "harden.sh: not implemented yet"
