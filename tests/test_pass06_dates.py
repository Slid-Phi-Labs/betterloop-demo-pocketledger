import json

from pocketledger import Ledger


def test_month_boundaries_exclude_next_month(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-01", "food", 10, "first")
    ledger.add_expense("2026-01-31", "food", 20, "last")
    ledger.add_expense("2026-02-01", "food", 40, "next")
    ledger.add_expense("2026-12-31", "food", 80, "december")
    ledger.add_expense("2027-01-01", "food", 160, "january-next-year")

    january = ledger.monthly_report("2026-01")
    december = ledger.monthly_report("2026-12")
    assert january["count"] == 2
    assert january["subtotal_cents"] == 3000
    assert december["count"] == 1
    assert december["subtotal_cents"] == 8000
