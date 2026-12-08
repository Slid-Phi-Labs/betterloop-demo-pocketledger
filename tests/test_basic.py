import json

from pocketledger import Ledger
from pocketledger.cli import main


def make_ledger(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    return Ledger(path)


def test_add_and_list(tmp_path):
    ledger = make_ledger(tmp_path)
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    assert len(ledger.list_expenses()) == 1
    assert ledger.list_expenses()[0]["description"] == "lunch"


def test_custom_pin(tmp_path):
    ledger = make_ledger(tmp_path)
    assert ledger.verify_pin("4321") is True
    assert ledger.verify_pin("0000") is False


def test_search_description(tmp_path):
    ledger = make_ledger(tmp_path)
    ledger.add_expense("2026-01-03", "transport", 8, "train ticket")
    ledger.add_expense("2026-01-04", "food", 9, "sandwich")
    assert [r["description"] for r in ledger.search("train")] == ["train ticket"]


def test_monthly_report_contains_month(tmp_path):
    ledger = make_ledger(tmp_path)
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    report = ledger.monthly_report("2026-01")
    assert report["count"] == 1
    assert report["categories"] == {"food": 12.5}


def test_export_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ledger = make_ledger(tmp_path)
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    target = ledger.export_csv("january.csv")
    assert target.exists()
    assert "lunch" in target.read_text(encoding="utf-8")


def test_cli_add_and_list(tmp_path, capsys):
    db = tmp_path / "cli.json"
    db.write_text('{"pin": "4321", "expenses": []}', encoding="utf-8")
    assert main([
        "--db", str(db), "--pin", "4321", "add",
        "--date", "2026-01-03", "--category", "food",
        "--amount", "12.50", "--description", "lunch",
    ]) == 0
    assert main(["--db", str(db), "--pin", "4321", "list"]) == 0
    assert "lunch" in capsys.readouterr().out
