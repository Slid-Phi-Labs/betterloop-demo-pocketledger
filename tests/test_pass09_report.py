import json

from pocketledger import Ledger


def test_report_aggregates_selected_categories_once(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-02", "food", "10.00", "a")
    ledger.add_expense("2026-01-03", "food", "2.50", "b")
    ledger.add_expense("2026-01-04", "transport", "8.00", "c")
    ledger.add_expense("2026-02-01", "rent", "900.00", "outside")
    report = ledger.monthly_report("2026-01")
    assert report["categories"] == {"food": 12.5, "transport": 8.0}
    assert report["subtotal_cents"] == 2050
    assert "rent" not in report["categories"]
