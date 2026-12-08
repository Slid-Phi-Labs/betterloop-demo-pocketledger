# Betterment loop report

Base: `17117b1` (2026-12-08T13:57:22) · Head: `8d31557` (2026-12-08T15:34:36) · Passes recorded: 13

| metric | baseline | final | ratio |
|---|---|---|---|
| export_ms (lower better) | 5.599 | 9.522 | 0.59x |
| load_ms (lower better) | 2.171 | 7.817 | 0.28x |
| report_ms (lower better) | 757.494 | 20.988 | 36.09x |
| search_ms (lower better) | 1695.559 | 0.551 | 3077.24x |

## Pass log

- `17117b1` baseline — tests: ok
- `90026e8` pass 01/12: atomic persistence and corrupt-data fail-closed — tests: ok
- `151a281` pass 02/12: remove default PIN and hash credentials — tests: ok
- `152b884` pass 02 correction: migrate legacy PIN lazily on verify or save — tests: ok
- `49dee76` pass 03/12: contain exports to the exports directory — tests: ok
- `3eb9e8d` pass 04/12: neutralize spreadsheet formulas in CSV exports — tests: ok
- `a1ce34f` pass 05/12: store money as exact integer cents — tests: ok
- `d382ce2` pass 06/12: correct monthly report boundaries — tests: ok
- `fa8822c` pass 07/12: validate inputs and stabilize CLI errors — tests: ok
- `97f4358` pass 08/12: make search single-pass — tests: ok
- `e80ebfc` pass 09/12: aggregate monthly report in one pass — tests: ok
- `9fd852a` pass 10/12: unify discount and tax pricing policy — tests: ok
- `8dc8128` pass 11/12: stabilize CLI JSON, sorting, and version — tests: ok
- `8d31557` pass 12/12: align docs, security policy, and release metadata — tests: ok
