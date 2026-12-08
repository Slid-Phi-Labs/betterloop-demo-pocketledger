#!/usr/bin/env python3
"""Deterministic PocketLedger benchmark for BetterLoop.

Prints name/value lines. Lower is better.
"""

import json
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from pocketledger import Ledger  # noqa: E402


def median_ms(fn, repeats=5):
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - start) * 1000)
    return statistics.median(samples)


def seeded_ledger(path: Path, count: int = 5000) -> Ledger:
    records = []
    categories = [f"category-{i}" for i in range(500)]
    for i in range(count):
        day = 1 + (i % 28)
        month = 1 + (i % 12)
        records.append(
            {
                "id": f"seed-{i}",
                "date": f"2026-{month:02d}-{day:02d}",
                "category": categories[i % len(categories)],
                "amount": 5 + (i % 97),
                "description": f"seeded expense {i} needle" if i == count - 1 else f"seeded expense {i}",
            }
        )
    path.write_text(json.dumps({"pin": "1234", "expenses": records}), encoding="utf-8")
    return Ledger(path)


def main():
    with tempfile.TemporaryDirectory(prefix="pocketledger-bench-") as tmp:
        root = Path(tmp)
        old_cwd = Path.cwd()
        os.chdir(root)
        try:
            ledger = seeded_ledger(root / "bench.json")
            load_ms = median_ms(lambda: Ledger(root / "bench.json"))
            search_ms = median_ms(lambda: ledger.search("needle"))
            report_ms = median_ms(lambda: ledger.monthly_report("2026-01"))
            export_ms = median_ms(lambda: ledger.export_csv("bench.csv"), repeats=3)
        finally:
            os.chdir(old_cwd)
    print(f"load_ms {load_ms:.3f}")
    print(f"search_ms {search_ms:.3f}")
    print(f"report_ms {report_ms:.3f}")
    print(f"export_ms {export_ms:.3f}")


if __name__ == "__main__":
    main()
