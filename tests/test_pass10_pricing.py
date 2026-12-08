import json

from pocketledger import Ledger


def test_summary_and_report_share_pricing_policy(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-03", "food", "95.00", "below raw threshold")
    report = ledger.monthly_report("2026-01")
    summary = ledger.summary()
    assert report["discount_cents"] == summary["discount_cents"] == 0
    assert report["total_cents"] == summary["total_cents"] == 10260

    ledger.add_expense("2026-01-04", "food", "5.00", "crosses threshold")
    report = ledger.monthly_report("2026-01")
    summary = ledger.summary()
    assert report["discount_cents"] == summary["discount_cents"] == 1000
    assert report["total_cents"] == summary["total_cents"] == 9720
