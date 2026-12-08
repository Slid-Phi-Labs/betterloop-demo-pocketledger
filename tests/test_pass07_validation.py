import json

import pytest

from pocketledger import Ledger
from pocketledger.cli import main
from pocketledger.core import LedgerError


def make_ledger(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    return Ledger(path), path


def test_rejects_negative_zero_blank_and_duplicate(tmp_path):
    ledger, _ = make_ledger(tmp_path)
    with pytest.raises(LedgerError, match="amount must be positive"):
        ledger.add_expense("2026-01-01", "food", -1, "negative")
    with pytest.raises(LedgerError, match="amount must be positive"):
        ledger.add_expense("2026-01-01", "food", 0, "zero")
    with pytest.raises(LedgerError, match="category must not be blank"):
        ledger.add_expense("2026-01-01", "  ", 1, "x")
    ledger.add_expense("2026-01-01", "food", 1, "one", expense_id="dup")
    with pytest.raises(LedgerError, match="already exists"):
        ledger.add_expense("2026-01-02", "food", 1, "two", expense_id="dup")


def test_bad_date_is_typed_error(tmp_path):
    ledger, _ = make_ledger(tmp_path)
    with pytest.raises(LedgerError, match="YYYY-MM-DD"):
        ledger.add_expense("not-a-date", "food", 1, "x")


def test_cli_errors_are_stable_without_traceback_or_paths(tmp_path, capsys):
    db = tmp_path / "cli.json"
    db.write_text('{"pin": "4321", "expenses": []}', encoding="utf-8")
    code = main([
        "--db", str(db), "--pin", "4321", "add",
        "--date", "not-a-date", "--category", "food",
        "--amount", "10", "--description", "bad",
    ])
    captured = capsys.readouterr()
    assert code == 2
    assert captured.err.strip() == "error: date must use YYYY-MM-DD"
    assert "Traceback" not in captured.err
    assert str(tmp_path) not in captured.err
