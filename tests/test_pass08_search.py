import json

from pocketledger import Ledger


def test_search_matches_category_and_description_case_insensitively(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-01", "Transport", 8, "Train ticket")
    ledger.add_expense("2026-01-02", "Food", 9, "Sandwich")
    assert [r["description"] for r in ledger.search("TRAIN")] == ["Train ticket"]
    assert [r["description"] for r in ledger.search("food")] == ["Sandwich"]
    assert ledger.search("missing") == []
