# BetterLoop public demo — PocketLedger

This repository is a deliberately messy, fully synthetic sample codebase.
It contains no Slid Phi Labs production code, no customer data, no real
credentials, and no BetterLoop source code. BetterLoop runs from outside
this repository and leaves only measurements, journals, reports, and seals.

## Watch

Captioned screen recording (88s, silent with explanatory text cards):
[v1.0.0 release](https://github.com/Slid-Phi-Labs/betterloop-demo-pocketledger/releases/tag/v1.0.0)
— assets `betterloop-pocketledger-demo-captioned.mp4` and
`betterloop-pocketledger-demo.srt`. The recording is a transparent replay
from a fresh public clone (`demo/replay.ps1`), not a staged animation.

## Promise of the demo

“Polite Programming”: software can prove what changed, what was measured,
what passed, and what remains risky — without exposing its own private
implementation or the target's secrets.

The audience can verify the story three ways:

1. Watch the screen recording.
2. Inspect every Git commit and the signed loop journal in this repo.
3. Clone the repository, check out the baseline or any pass, and rerun the
   same tests and benchmark.

## Sample application

PocketLedger is a small local personal-expense CLI written with only the
Python standard library:

- add and search expenses;
- PIN-gated access;
- monthly reports and category summaries;
- CSV/JSON export;
- JSON-file persistence.

The baseline is intentionally sloppy in ways that are visible, testable,
and safe to publish. Each pass fixes one named defect and records the
before/after measurement.

## Baseline defects planted for the demo

| ID | Defect | Measurable receipt |
|---|---|---|
| D01 | Non-atomic database writes; corrupt JSON silently becomes an empty ledger | corruption probe loses/wipes data before, fail-closed after |
| D02 | Hard-coded demo PIN and timing-unsafe comparison | default credential test |
| D03 | Export filename can traverse outside the export directory | path traversal probe |
| D04 | Spreadsheet formula fields are exported raw to CSV | formula-prefix probe |
| D05 | Money handled as binary floats | exact-cent report tests |
| D06 | Month filtering has boundary/date handling errors | month-edge tests |
| D07 | Negative amounts and duplicate IDs accepted | validation tests |
| D08 | User-facing errors can expose tracebacks/absolute paths | CLI error contract tests |
| D09 | Search loads and scans repeatedly (quadratic behavior) | `search_ms` benchmark |
| D10 | Report recomputes and sorts the full data repeatedly | `report_ms` benchmark |
| D11 | Summary and report duplicate discount/tax logic and can disagree | cross-view consistency test |
| D12 | README, pricing, version, links, and package metadata drift | docs/package checks |

Fake values in fixtures are clearly synthetic. No real secrets are needed.

## Pass map

| Pass | One intervention | Primary evidence |
|---:|---|---|
| 0 | Audit + baseline | journal baseline, tests, benchmark, defect probes |
| 1 | Atomic persistence and fail-closed corrupt-data handling | corruption tests |
| 2 | Password hashing and constant-time PIN verification | auth/security tests |
| 3 | Export path containment | traversal tests |
| 4 | CSV formula-injection escaping | CSV safety tests |
| 5 | Decimal/integer-cent money | exact total tests |
| 6 | Correct month boundaries | edge-date tests |
| 7 | Input validation and stable CLI errors | negative/duplicate/error tests |
| 8 | Indexed search | `search_ms` before/after |
| 9 | Single-pass report aggregation | `report_ms`, `startup_ms` |
| 10 | One shared money/policy calculation | summary/report consistency test |
| 11 | Stable CLI/JSON contract and help | CLI contract tests |
| 12 | Documentation, metadata, and release truth | docs + package checks |
| Seal | Clean baseline-vs-final comparison | report, seal, tags, receipts |

## Metrics shown live

- tests passed/failed and total count;
- benchmark medians for import/startup, search, report, and export;
- defect probes before and after each relevant pass;
- commit SHA and changed-file count for each pass;
- final clean-clone reproduction from the public GitHub repo.

## Screen-recording treatment

The recording is a transparent replay from committed checkpoints, not a
fake typing animation. For each selected checkpoint, the terminal will:

1. show the commit and diff summary;
2. run the failing probe or benchmark at the baseline;
3. move to the pass commit;
4. rerun the same probe, tests, and benchmark;
5. display the journal/seal entry tying the result to that SHA.

Narration is rendered as terminal banners/captions so every claim remains
next to the command that proves it. The final segment opens the public
repository and reruns the tests from a fresh clone.

## Beyond code — what else can it better?

BetterLoop is not a magic optimizer. It is a repeatable method for any
work that has an artifact, a baseline, a measurable check, and a reversible
change: **baseline → one change → measure → keep or revert → receipt**.

| Surface | Examples it can better | Receipts / checks |
|---|---|---|
| **Audio** | podcasts, voiceovers, calls, sound libraries | loudness, clipping, silence, intelligibility, transcription error rate, blind listening checks |
| **Text** | docs, books, proposals, support answers, websites | facts, links, terminology, readability, duplication, freshness |
| **Scientific research** | notebooks, datasets, pipelines, figures, protocols | rerun-from-clean, data lineage, statistical checks, figure regeneration, citation integrity |
| **Music** | mixes, masters, arrangements, stems, releases | clipping, loudness, tuning/tempo consistency, metadata, blind A/B listening, versioned takes |
| **Tools** | CLIs, MCP servers, plugins, scripts, internal utilities | correctness, latency, failure behavior, compatibility, install-from-clean |
| **Apps** | web/mobile/backend products and AI agents | tests, security, accessibility, performance, cost, task completion |
| **Data & research ops** | spreadsheets, dashboards, ML prompts/models, business processes | reconciliation, drift, golden-set scores, variance, audit trails |
| **Life systems** | budgets, learning plans, routines, home energy, travel, organization | user-chosen goals and measurements, small experiments, stop rules |

For subjective work (music, writing, design, life choices), the checker can
be a blind human panel or explicit rubric—not a hidden taste model. For
health, finance, law, or safety, the loop can organize evidence and flag
inconsistencies; it does not replace qualified professional judgment.

This is **Polite Programming**: the tool improves the work without taking
the work. It runs where the owner puts it, returns receipts and results,
and does not expose its own private implementation or the owner's private
material.

## Safety checklist before publication

- [ ] `gitleaks`/pattern scan over the full history
- [ ] no `.env`, tokens, private keys, emails, or absolute private paths
- [ ] fixture credentials are obviously fake and removed by the fixed head
- [ ] no BetterLoop source, private prompts, customer data, or lab receipts
- [ ] video frames inspected for notifications, usernames, paths, and tabs
- [ ] public README explains this is a synthetic fixture and how to verify
