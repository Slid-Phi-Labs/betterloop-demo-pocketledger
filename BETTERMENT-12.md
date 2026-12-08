# Betterment loop ×12

Sealed: 2026-12-08T20:35:29Z
Harness: betterment-loop `0.3.1`
Repo: `C:\Users\ptasz\betterloop-demo-pocketledger`
Gates: no push / Fly / Stripe / paid rails unless the owner said so.

## Journal

0. `17117b1` **baseline** — tests ok — 2026-12-08T13:57:22
1. `90026e8` **pass 01/12: atomic persistence and corrupt-data fail-closed** — tests ok — 2026-12-08T13:59:08
2. `151a281` **pass 02/12: remove default PIN and hash credentials** — tests ok — 2026-12-08T14:00:40
3. `152b884` **pass 02 correction: migrate legacy PIN lazily on verify or save** — tests ok — 2026-12-08T14:02:21
4. `49dee76` **pass 03/12: contain exports to the exports directory** — tests ok — 2026-12-08T14:03:20
5. `3eb9e8d` **pass 04/12: neutralize spreadsheet formulas in CSV exports** — tests ok — 2026-12-08T14:04:09
6. `a1ce34f` **pass 05/12: store money as exact integer cents** — tests ok — 2026-12-08T14:05:55
7. `d382ce2` **pass 06/12: correct monthly report boundaries** — tests ok — 2026-12-08T14:06:35
8. `fa8822c` **pass 07/12: validate inputs and stabilize CLI errors** — tests ok — 2026-12-08T15:23:17
9. `97f4358` **pass 08/12: make search single-pass** — tests ok — 2026-12-08T15:31:17
10. `e80ebfc` **pass 09/12: aggregate monthly report in one pass** — tests ok — 2026-12-08T15:31:54
11. `9fd852a` **pass 10/12: unify discount and tax pricing policy** — tests ok — 2026-12-08T15:32:29
12. `8dc8128` **pass 11/12: stabilize CLI JSON, sorting, and version** — tests ok — 2026-12-08T15:33:20
13. `8d31557` **pass 12/12: align docs, security policy, and release metadata** — tests ok — 2026-12-08T15:34:36

## Notes

PocketLedger x12: 12 defects fixed under tests; search 1695ms->0.6ms, report 757ms->21ms; public replay in demo/replay.ps1
