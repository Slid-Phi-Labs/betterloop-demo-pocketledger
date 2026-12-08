import json

import pytest

from pocketledger import Ledger
from pocketledger.core import LedgerError


def test_corrupt_database_fails_closed(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text('{"pin":"4321","expenses":[{"broken"', encoding="utf-8")
    with pytest.raises(LedgerError, match="corrupt database"):
        Ledger(path)


def test_save_replaces_atomically_without_temp_leftovers(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    reread = Ledger(path)
    assert [r["description"] for r in reread.list_expenses()] == ["lunch"]
    assert list(tmp_path.glob("*.tmp")) == []
