import tomllib
from pathlib import Path

from pocketledger import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_docs_and_package_agree():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for false_claim in ("PocketLedger 2.0", "bank-grade AES-256", "shared family wallets"):
        assert false_claim not in readme
    assert (ROOT / "SECURITY.md").exists()
    assert (ROOT / "DEMO.md").exists()
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"]["version"] == __version__
    assert pyproject["project"]["urls"]["Repository"].endswith(
        "/betterloop-demo-pocketledger"
    )
