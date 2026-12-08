import csv
import json

from pocketledger import Ledger


def test_formula_cells_are_neutralized(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    for value in ("=2+2", "+SUM(A1:A9)", "-2+3", "@SUM(A1:A9)", " ordinary"):
        ledger.add_expense("2026-01-03", "food", 10, value)
    target = ledger.export_csv("safe.csv")
    rows = list(csv.reader(target.open(encoding="utf-8")))
    descriptions = [row[4] for row in rows[1:]]
    assert descriptions[:4] == ["'=2+2", "'+SUM(A1:A9)", "'-2+3", "'@SUM(A1:A9)"]
    assert descriptions[4] == " ordinary"
