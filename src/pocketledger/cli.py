"""PocketLedger command line interface (intentionally rough baseline)."""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .core import Ledger, LedgerError, money


def build_parser():
    parser = argparse.ArgumentParser(prog="pocketledger", description="Local expenses")
    parser.add_argument("--db", default=os.environ.get("POCKETLEDGER_DB", "pocketledger.json"))
    parser.add_argument("--pin", default=os.environ.get("POCKETLEDGER_PIN", ""))
    parser.add_argument("--json", action="store_true", help="emit JSON for list/search/export")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add an expense")
    add.add_argument("--date", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--amount", required=True, type=float)
    add.add_argument("--description", required=True)
    add.add_argument("--id", dest="expense_id")

    set_pin = sub.add_parser("set-pin", help="set or rotate the ledger PIN")
    set_pin.add_argument("--new-pin", required=True)

    sub.add_parser("list", help="list expenses")

    search = sub.add_parser("search", help="search expenses")
    search.add_argument("term")

    report = sub.add_parser("report", help="monthly report")
    report.add_argument("--month", required=True)

    sub.add_parser("summary", help="all-time summary")

    export = sub.add_parser("export", help="export expenses")
    export.add_argument("--format", choices=["csv", "json"], default="csv")
    export.add_argument("--name", required=True)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return _dispatch(args)
    except LedgerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _dispatch(args):
    ledger = Ledger(args.db)

    if args.command == "set-pin":
        if ledger.has_pin() and not ledger.verify_pin(args.pin):
            print("wrong current PIN", file=sys.stderr)
            return 9
        ledger.set_pin(args.new_pin)
        print("PIN updated")
        return 0

    if not ledger.verify_pin(args.pin):
        print("error: wrong PIN", file=sys.stderr)
        return 9

    if args.command == "add":
        record = ledger.add_expense(
            args.date,
            args.category,
            args.amount,
            args.description,
            expense_id=args.expense_id,
        )
        print("added " + json.dumps(record, sort_keys=True))
        return 0

    if args.command in {"list", "search"}:
        records = ledger.list_expenses() if args.command == "list" else ledger.search(args.term)
        records = sorted(records, key=lambda r: (r["date"], r["id"]))
        if args.json:
            print(json.dumps(records, indent=2, sort_keys=True))
            return 0
        for record in records:
            print(
                f"{record['date']} {record['id']} {record['category']} "
                f"{money(record['amount'])} {record['description']}"
            )
        return 0

    if args.command == "report":
        print(json.dumps(ledger.monthly_report(args.month), indent=2, sort_keys=True))
        return 0

    if args.command == "summary":
        print(json.dumps(ledger.summary(), indent=2, sort_keys=True))
        return 0

    if args.command == "export":
        if args.format == "csv":
            target = ledger.export_csv(args.name)
        else:
            target = ledger.export_json(args.name)
        if args.json:
            print(json.dumps(
                {"exported_to": f"exports/{target.name}", "format": args.format},
                sort_keys=True,
            ))
        else:
            print(f"exported to exports/{target.name}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
