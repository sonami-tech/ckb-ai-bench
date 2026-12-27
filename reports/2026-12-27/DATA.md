# Data And Coverage

## Population Counts

| Population | Records |
|---|---:|
| Version 2 main benchmark | 2,323 |
| Previously published main records | 1,015 |
| Added records from completed sweeps | 1,308 |
| Earlier diagnostics outside headline metrics | 752 |
| Released archive | 3,075 |

The main result uses 1,155 scored B/C pairs. Token comparisons use 1,081 pairs with complete usage. There are 2,313 scored records: 2,310 enter the paired comparison and three retain their unpaired grades in outcome totals. The 74 pairs without complete usage in both arms remain in correctness and timing analyses. The archive retains original outcomes and retry predecessors. Every attempt is tagged by population in `attempts.csv`; no record is fabricated or overwritten.

## Completed Coverage

| Exact Model | Completed Full Sweeps |
|---|---:|
| Claude Fable 5.2 | 3 |
| Claude Haiku 5.5 | 4 |
| Claude Mythos 5.2 | 2 |
| Claude Opus 5.5 | 4 |
| Claude Sonnet 5.5 | 4 |
| GPT 5.6 Terra | 4 |
| GPT 6 Luna | 4 |
| GPT 6.1 Sol | 2 |
| GPT 6.1 Terra | 4 |
| GPT 6.2 Sol | 4 |
| GPT 6.3 Astra | 4 |

These counts describe complete task coverage. Original Astra split-run bindings are retained in `coverage.json`. Earlier partial observations that were already part of the first report remain under their prior inclusion rules. Family grouping combines named variants; exact-model IDs remain available.

## Files

`attempts.csv` contains model, family, campaign, task, trial, arm, grade, eligibility, outcome, termination, failure category/stage, input/output/total tokens, usage status, agent/grading time, model calls, provider retries, dollar-cost fields and source/budget/challenge hashes. Missing cost and MCP calls remain blank. Original public results are in the gzip JSON archives.

`model-metrics.csv` gives arm-level correctness, tokens and timing by exact model. `sweep-metrics.csv` supplies those measures for each completed sweep. `task-model-metrics.csv` exposes each evaluated task/model comparison. Full family summaries, paired outcome discordance, failure breakdowns and population sensitivity are in `metrics.json`.

`selection.json` freezes selected attempt IDs, the previous-release IDs and completed campaign additions. `coverage.json` contains campaign-level coverage, counts and historical split-run provenance. `task-budgets.json` records the frozen per-task ceilings. `public-evidence.tar.gz` contains public intents/manifests/results/preflight documents and receipts. `frozen-inputs.tar.gz` and `frozen-source.bundle` preserve executable inputs and source provenance. No private signer/provider material is included.

## Pair Outcomes

| Paired Outcome | Pairs |
|---|---:|
| Baseline Only Pass | 60 |
| Both Pass | 530 |
| MCP Only Pass | 162 |
| Neither Pass | 403 |

## Failure Evidence

Infrastructure entries and retry links are listed in `metrics.json`. Their predecessors are part of the release. Protocol violations retain their failure category and grade. Completed agent failures retain the execution exit reason; an exit limit and a verifier failure are separate observations. Failure counts are available per arm and model.

## Accounting Limits

Only usage fields actually recorded are released. Token-complete paired metrics exclude incomplete usage, preserving correctness outcomes. Claude cache/input accounting is limited by the saved fields. Per-attempt dollar cost and documentation call totals are unavailable; subscription counters do not replace them. All archive and export files have SHA-256 entries in `checksums.json`.
