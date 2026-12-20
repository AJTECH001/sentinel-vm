"""Command-line entry point: `sentinel <command>`."""

from __future__ import annotations

import argparse
import sys

from sentinel import config, scan
from sentinel.alerts import telegram
from sentinel.models import Finding


def cmd_scan(args: argparse.Namespace) -> int:
    return scan.scan(config.load(), dry_run=args.dry_run)


def cmd_alert_test(args: argparse.Namespace) -> int:
    settings = config.load()
    f = Finding(
        source="sentinel",
        target="self-test",
        title="Alert pipeline is working",
        severity="low",
        evidence="If you can read this, Telegram alerts are wired up.",
    )
    if args.dry_run:
        print(telegram.format_finding(f))
        return 0
    try:
        telegram.send_finding(f, settings.secrets)
    except telegram.AlertError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print("test alert sent")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="sentinel", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    t = sub.add_parser("alert-test", help="send a test alert to Telegram")
    t.add_argument("--dry-run", action="store_true", help="print the message, send nothing")
    t.set_defaults(func=cmd_alert_test)

    sc = sub.add_parser("scan", help="run enabled watchers and alert on new findings")
    sc.add_argument(
        "--dry-run", action="store_true", help="print alerts, send nothing, persist nothing"
    )
    sc.set_defaults(func=cmd_scan)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
