# PocketLedger 2.0

Bank-grade AES-256 encryption for personal expenses, now with cloud sync,
shared family wallets, and a real-time web dashboard. New in 2.0: every
expense is encrypted before it leaves your device.

> Demo fixture note: this top section is intentionally stale marketing copy
> preserved from the messy baseline. The packaged version is 0.1.0, there
> is currently no encryption, sync, shared wallet, or dashboard. BetterLoop
> pass 12 must make the documentation tell the truth.

## Install

```powershell
python -m pip install -e .
```

## Quick start

Set `PYTHONPATH=src` if you are running from a source checkout without
installing.

```powershell
$env:PYTHONPATH = "src"
python -m pocketledger.cli --db demo.json --pin 1234 add --date 2026-01-03 --category food --amount 12.50 --description lunch
python -m pocketledger.cli --db demo.json --pin 1234 list
python -m pocketledger.cli --db demo.json --pin 1234 report --month 2026-01
python -m pocketledger.cli --db demo.json --pin 1234 export --format csv --name january.csv
```

## Verify the demo

```powershell
python -m pytest -q
python demo/probes.py
python bench.py
```

## More

- [Security model](docs/SECURITY.md)
- [Cloud sync guide](docs/cloud-sync.md)
- [Demo production plan](DEMO.md)

## Pricing

PocketLedger Pro is $49/month per family wallet.

## License

The synthetic demo code is MIT licensed. It is not BetterLoop and does not
contain BetterLoop source code.
