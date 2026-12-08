import json

from pocketledger import Ledger
from pocketledger.cli import main


def test_fresh_database_has_no_default_pin(tmp_path):
    ledger = Ledger(tmp_path / "fresh.json")
    assert ledger.has_pin() is False
    assert ledger.verify_pin("1234") is False


def test_set_pin_hashes_and_verifies(tmp_path):
    path = tmp_path / "ledger.json"
    ledger = Ledger(path)
    ledger.set_pin("correct horse")
    saved = path.read_text(encoding="utf-8")
    assert "correct horse" not in saved
    assert '"pin":' not in saved
    assert ledger.verify_pin("correct horse") is True
    assert ledger.verify_pin("wrong horse") is False


def test_legacy_plaintext_pin_migrates_on_save(tmp_path):
    path = tmp_path / "legacy.json"
    path.write_text(json.dumps({"pin": "4321", "expenses": []}), encoding="utf-8")
    ledger = Ledger(path)
    assert ledger.verify_pin("4321") is True
    ledger.add_expense("2026-01-03", "food", 12.50, "lunch")
    saved = path.read_text(encoding="utf-8")
    assert '"pin":' not in saved
    assert "pbkdf2_sha256" in saved


def test_cli_set_pin_then_use(tmp_path):
    db = tmp_path / "cli.json"
    assert main(["--db", str(db), "set-pin", "--new-pin", "8765"]) == 0
    assert main([
        "--db", str(db), "--pin", "8765", "add",
        "--date", "2026-01-03", "--category", "food",
        "--amount", "12.50", "--description", "lunch",
    ]) == 0
    assert main(["--db", str(db), "--pin", "1234", "list"]) == 9
