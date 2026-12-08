# Changelog

## 1.0.0 — BetterLoop demo seal

Measured result of the 12-pass loop recorded in `.betterment/` and
summarized in `DEMO.md`:

- atomic persistence and corrupt-data fail-closed;
- no default PIN; salted PBKDF2 credential hashing with legacy migration;
- contained exports and spreadsheet-formula neutralization;
- exact integer-cent money;
- correct month boundaries;
- input validation and stable CLI errors;
- single-pass search and monthly aggregation;
- one shared discount/tax policy;
- deterministic CLI sorting, `--json`, and `--version`;
- documentation and package metadata aligned with actual behavior.

## 0.1.0 — intentional messy baseline

Synthetic fixture with twelve catalogued defects (D01-D12). See
`DEMO.md` and `demo/probes.py`.
