import json

import pytest

from pocketledger import __version__
from pocketledger.cli import main


def make_db(tmp_path):
    db = tmp_path / "cli.json"
    db.write_text('{"pin": "4321", "expenses": []}', encoding="utf-8")
    return db


def test_cli_json_list_is_sorted(tmp_path, capsys):
    db = make_db(tmp_path)
    assert main(["--db", str(db), "--pin", "4321", "add", "--date", "2026-01-03",
                 "--category", "food", "--amount", "3", "--description", "later"]) == 0
    assert main(["--db", str(db), "--pin", "4321", "add", "--date", "2026-01-01",
                 "--category", "food", "--amount", "1", "--description", "first"]) == 0
    capsys.readouterr()
    assert main(["--db", str(db), "--pin", "4321", "--json", "list"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert [r["description"] for r in rows] == ["first", "later"]


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_cli_export_json_does_not_print_local_path(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    db = make_db(tmp_path)
    assert main(["--db", str(db), "--pin", "4321", "add", "--date", "2026-01-01",
                 "--category", "food", "--amount", "1", "--description", "x"]) == 0
    capsys.readouterr()
    assert main(["--db", str(db), "--pin", "4321", "--json", "export",
                 "--format", "csv", "--name", "out.csv"]) == 0
    out = capsys.readouterr().out
    assert json.loads(out) == {"exported_to": "exports/out.csv", "format": "csv"}
    assert str(tmp_path) not in out
