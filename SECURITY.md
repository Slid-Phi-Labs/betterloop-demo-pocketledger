# Security policy — PocketLedger demo fixture

PocketLedger is a synthetic demonstration codebase, not a financial
product. Do not store real financial records, reused PINs, or secrets in it.

Security properties demonstrated after the BetterLoop passes:

- PINs are stored only as salted PBKDF2-HMAC-SHA256 hashes.
- Exports cannot escape the `exports/` directory.
- Spreadsheet formula prefixes in text cells are neutralized.
- Corrupt databases fail closed; writes are atomic (temp file + replace).
- The JSON database itself is plaintext. A PIN check is not encryption.

Report demo-fixture issues through this repository's issue tracker.
Never include real credentials or personal financial data in a report.
