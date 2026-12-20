# systemd units

One `.service` + `.timer` pair per watcher, e.g. `sentinel-mcp-watcher.{service,timer}`.
These are added when each module gets built. Timers are preferred over cron (logs go to journald, and missed runs catch up).
