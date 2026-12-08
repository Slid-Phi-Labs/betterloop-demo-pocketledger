import json

import pytest

from pocketledger import Ledger
from pocketledger.core import LedgerError


def make_ledger(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    return ledger


def test_export_traversal_refused(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ledger = make_ledger(tmp_path)
    with pytest.raises(LedgerError, match="plain file name"):
        ledger.export_csv("../escape.csv")
    assert not (tmp_path / "escape.csv").exists()


def test_export_absolute_path_refused(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ledger = make_ledger(tmp_path)
    outside = tmp_path.parent / "outside.csv"
    with pytest.raises(LedgerError):
        ledger.export_csv(str(outside))
    assert not outside.exists()


def test_normal_export_stays_in_exports(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ledger = make_ledger(tmp_path)
    target = ledger.export_csv("january.csv")
    assert target.parent.name == "exports"
    assert target.exists()
