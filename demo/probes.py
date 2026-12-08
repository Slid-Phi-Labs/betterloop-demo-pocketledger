#!/usr/bin/env python3
"""Visible defect probes for the BetterLoop demo.

These are diagnostics, not the regression suite. At baseline most print
VULNERABLE/PRESENT. After the corresponding passes they print FIXED.
All data is synthetic and all writes stay inside a temporary directory.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pocketledger import Ledger  # noqa: E402


def make(root: Path, pin="4321"):
    path = root / "ledger.json"
    path.write_text(json.dumps({"pin": pin, "expenses": []}), encoding="utf-8")
    return Ledger(path), path


def d01(root):
    ledger, path = make(root)
    ledger.add_expense("2026-01-01", "food", 10, "important")
    path.write_text('{"pin":"4321","expenses":[{"broken"', encoding="utf-8")
    try:
        reloaded = Ledger(path)
        return len(reloaded.list_expenses()) == 0
    except Exception:
        return False


def d02(root):
    path = root / "fresh.json"
    ledger = Ledger(path)
    return ledger.verify_pin("1234")


def d03(root):
    ledger, _ = make(root)
    ledger.add_expense("2026-01-01", "food", 10, "lunch")
    cwd = Path.cwd()
    os.chdir(root)
    try:
        try:
            ledger.export_csv("../escape.csv")
        except Exception:
            return False
    finally:
        os.chdir(cwd)
    return (root / "escape.csv").exists()


def d04(root):
    ledger, _ = make(root)
    ledger.add_expense("2026-01-01", "food", 10, "=2+2")
    cwd = Path.cwd()
    os.chdir(root)
    try:
        target = ledger.export_csv("formula.csv")
        text = target.read_text(encoding="utf-8")
    finally:
        os.chdir(cwd)
    return ",=2+2" in text


def d05(root):
    ledger, _ = make(root)
    ledger.add_expense("2026-01-01", "food", 0.10, "a")
    ledger.add_expense("2026-01-02", "food", 0.20, "b")
    return ledger.summary()["subtotal"] != 0.30


def d06(root):
    ledger, _ = make(root)
    ledger.add_expense("2026-02-01", "food", 10, "february")
    return ledger.monthly_report("2026-01")["count"] == 1


def d07(root):
    ledger, _ = make(root)
    try:
        ledger.add_expense("2026-01-01", "food", -5, "negative", expense_id="dup")
        ledger.add_expense("2026-01-02", "food", 5, "duplicate", expense_id="dup")
    except Exception:
        return False
    return len(ledger.list_expenses()) == 2


def d08(root):
    _, path = make(root)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pocketledger.cli",
            "--db",
            str(path),
            "--pin",
            "4321",
            "add",
            "--date",
            "not-a-date",
            "--category",
            "food",
            "--amount",
            "10",
            "--description",
            "bad",
        ],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
    )
    return "Traceback" in result.stderr


def d11(root):
    ledger, _ = make(root)
    ledger.add_expense("2026-01-03", "food", 95, "threshold")
    report = ledger.monthly_report("2026-01")
    return abs(report["total"] - ledger.summary()["total"]) > 0.009


def d12(root):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    return (
        "PocketLedger 2.0" in readme
        or "bank-grade AES-256 encryption" in readme
        or 'version = "0.1.0"' in pyproject and "new in 2.0" in readme.lower()
    )


PROBES = [
    ("D01 corrupt database silently empties", d01),
    ("D02 default PIN is accepted", d02),
    ("D03 export path traverses outside exports", d03),
    ("D04 spreadsheet formula exported raw", d04),
    ("D05 float money total is inexact", d05),
    ("D06 next month leaks into monthly report", d06),
    ("D07 negative amount and duplicate ID accepted", d07),
    ("D08 CLI leaks traceback on bad input", d08),
    ("D09/D10 performance shown by bench.py", None),
    ("D11 summary and report totals disagree", d11),
    ("D12 documentation claims drift from package", d12),
]


def main():
    present = 0
    checked = 0
    for label, fn in PROBES:
        if fn is None:
            print(f"BENCH   {label}")
            continue
        checked += 1
        with tempfile.TemporaryDirectory(prefix="pocketledger-probe-") as td:
            found = fn(Path(td))
        present += int(found)
        print(f"{'PRESENT' if found else 'FIXED  '} {label}")
    print(f"defects_present {present}/{checked}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

