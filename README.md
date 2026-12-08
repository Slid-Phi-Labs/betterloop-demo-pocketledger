# PocketLedger

A small local personal-expense CLI, published as a BetterLoop demo
fixture. The tagged baseline was intentionally messy; the current code is
the measured result of the 12-pass loop documented in [DEMO.md](DEMO.md).

## What it actually does

- Adds, lists, and searches expenses in a local JSON file.
- Stores money as exact integer cents.
- Produces monthly category reports and an all-time summary with one
  shared discount/tax policy.
- Exports CSV/JSON into a contained `exports/` directory and neutralizes
  spreadsheet-formula prefixes in text cells.
- Verifies a salted PBKDF2 PIN hash. The database itself is **not
  encrypted**; this is a local demo, not a vault.
- Saves atomically and refuses corrupt databases instead of erasing them.

There is no cloud sync, web dashboard, shared wallet, or hosted service.

## Install

```powershell
python -m pip install -e .
```

## Quick start

```powershell
pocketledger --db demo.json set-pin --new-pin 4321
pocketledger --db demo.json --pin 4321 add --date 2026-01-03 --category food --amount 12.50 --description lunch
pocketledger --db demo.json --pin 4321 list
pocketledger --db demo.json --pin 4321 report --month 2026-01
pocketledger --db demo.json --pin 4321 --json list
pocketledger --version
```

## Verify the demo yourself

```powershell
python -m pytest -q
python demo/probes.py
python bench.py
```

## Security

See [SECURITY.md](SECURITY.md). Do not put real financial records or a
reused PIN in this demo fixture.

## License

The synthetic demo code is MIT licensed. It does not contain BetterLoop
source code; BetterLoop itself is separate commercial software.
