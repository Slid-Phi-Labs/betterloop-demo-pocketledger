import json

from pocketledger import Ledger


def test_money_is_exact_cents(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-01", "food", "0.10", "a")
    ledger.add_expense("2026-01-02", "food", "0.20", "b")
    summary = ledger.summary()
    assert summary["subtotal_cents"] == 30
    assert summary["subtotal"] == 0.30
    assert summary["total_display"] == "$0.32"
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert [r["amount_cents"] for r in saved["expenses"]] == [10, 20]
    assert all("amount" not in r for r in saved["expenses"])


def test_legacy_float_amount_migrates_to_cents(tmp_path):
    path = tmp_path / "legacy.json"
    path.write_text(
        json.dumps({
            "pin": "4321",
            "expenses": [{
                "id": "old-1", "date": "2026-01-01", "category": "food",
                "amount": 12.5, "description": "legacy",
            }],
        }),
        encoding="utf-8",
    )
    ledger = Ledger(path)
    assert ledger.list_expenses()[0]["amount"] == 12.5
    ledger.add_expense("2026-01-02", "food", "0.50", "new")
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert [r["amount_cents"] for r in saved["expenses"]] == [1250, 50]
