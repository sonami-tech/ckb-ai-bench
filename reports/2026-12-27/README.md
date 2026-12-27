# CKB Development With And Without MCP

## December 2026 Results — Version 2

CKB AI Bench measures whether access to CKB documentation tools helps coding agents complete independently verified development tasks. This version adds completed sweeps through **27 December 2026, 01:48 UTC**, preserving the [first published report](../2026-12-24/README.md) and its data.

Across the benchmark, verified correctness is **51.1% without MCP and 59.9% with MCP**, an **8.8 percentage-point improvement**. Recorded tokens per verified pass are **19.1% lower** with MCP. That measure includes tokens spent on failed attempts.

The larger collection makes the variation across models clearer. Several models complete more tasks with MCP; Haiku and Mythos have negative aggregate correctness effects. Token use and correctness also move differently for some models, so the report presents both.

## What Was Evaluated

The frozen suite covers 25 tasks: 16 local hermetic tasks and nine TestNet tasks. It includes address handling, serialization, cell queries, transaction construction, witness groups, constrained signing, token/application protocols and executable contract builds. Each task has a declared step, provider-call and time budget.

**Without MCP (B)** uses the baseline work environment. **With MCP (C)** gives agents access to CKB AI’s documentation search and resource-reading tools. Task-declared `search_resources` and `ckb://docs/` reads form the documentation treatment. Direct RPC and constrained signing remain available to both arms where required.

The verifier checks submitted artifacts or chain state. B/C comparisons bind the same task, model configuration, challenge, budget, chain profile and execution source. The new collection adds completed sweeps. Earlier published records retain their original inclusion rules.

## Main Results

| Measure | Without MCP | With MCP | Observed Change |
|---|---:|---:|---:|
| Verified correctness | 51.1% | 59.9% | +8.8 pp |
| Mean agent runtime | 7.21 min | 6.52 min | 9.7% lower |
| Mean input tokens | 394,935 | 373,799 | 5.4% lower |
| Mean output tokens | 17,082 | 15,964 | 6.5% lower |
| Mean total tokens | 412,018 | 389,763 | 5.4% lower |
| Tokens per verified pass | 775,943 | 627,919 | 19.1% lower |
| Mean model calls | 61.0 | 57.6 | 5.5% lower |

Correctness uses completed, scored pairs. Token metrics require complete usage in both arms. Runtime measures recorded agent execution; host size, concurrency and provider conditions varied during collection, so it is an observational timing result.

## Change Since The First Report

| Measure | December 24 | New Completed Sweeps | Version 2 |
|---|---:|---:|---:|
| Without MCP: correctness | 48.3% | 53.2% | 51.1% |
| With MCP: correctness | 59.2% | 60.5% | 59.9% |
| MCP correctness effect | +10.9 pp | +7.2 pp | +8.8 pp |
| Tokens per attempt | 0.6% lower | 8.3% lower | 5.4% lower |
| Tokens per verified pass | 18.8% lower | 18.8% lower | 19.1% lower |
| Agent runtime | 6.5% lower | 11.8% lower | 9.7% lower |

The change in the headline estimate reflects additional real runs and their model/task weights. The comparison is a cumulative update; it is not a controlled test of a model or documentation version changing over time.

![Change across report versions](figures/release-comparison.png)

## Model Performance

Each row uses matched observations for the named model. The table includes the earlier evaluated variants. Task and cohort coverage varies across model rows; the supporting data identify the evaluated observations.

![Model pass rates](figures/model-pass-rates.png)

| Model | Without MCP | With MCP | Difference | Token Reduction Per Attempt | Token Reduction Per Pass |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 76.0% | 78.7% | +2.7 pp | +4.5% | +7.8% |
| Claude Haiku 5.5 | 49.1% | 43.8% | -5.4 pp | +8.1% | -3.1% |
| Claude Mythos 5.2 | 80.0% | 76.0% | -4.0 pp | -1.3% | -6.7% |
| Claude Opus 5.5 | 78.4% | 81.1% | +2.7 pp | -11.3% | -7.6% |
| Claude Sonnet 5.5 | 51.8% | 62.5% | +10.7 pp | +15.5% | +30.0% |
| GPT 5.6 | 33.3% | 41.7% | +8.3 pp | +27.5% | +42.0% |
| GPT 5.6 Luna | 16.7% | 41.7% | +25.0 pp | +7.8% | +63.1% |
| GPT 5.6 Sol | 25.0% | 41.7% | +16.7 pp | +15.5% | +49.3% |
| GPT 5.6 Terra | 36.6% | 50.9% | +14.3 pp | -0.2% | +28.9% |
| GPT 6 | 41.7% | 41.7% | +0.0 pp | +16.1% | +16.1% |
| GPT 6 Astra | 25.0% | 50.0% | +25.0 pp | +6.9% | +53.4% |
| GPT 6 Luna | 18.8% | 37.5% | +18.8 pp | +26.2% | +63.1% |
| GPT 6 Sol | 25.0% | 50.0% | +25.0 pp | +16.0% | +58.0% |
| GPT 6.1 Sol | 54.8% | 62.9% | +8.1 pp | -5.9% | +7.7% |
| GPT 6.1 Terra | 44.6% | 51.8% | +7.1 pp | +3.7% | +16.0% |
| GPT 6.2 Astra | 41.7% | 50.0% | +8.3 pp | +3.0% | +19.2% |
| GPT 6.2 Sol | 53.2% | 65.8% | +12.6 pp | +3.8% | +23.5% |
| GPT 6.3 Astra | 61.8% | 77.5% | +15.7 pp | +0.5% | +20.7% |

Positive token-reduction percentages mean fewer recorded tokens with MCP. Negative percentages mean more.

### Results For The Repeated Models

| Model | First Report Effect | Version 2 Effect | Version 2 Without MCP | Version 2 With MCP |
|---|---:|---:|---:|---:|
| Claude Fable 5.2 | +4.0 pp | +2.7 pp | 76.0% | 78.7% |
| Claude Haiku 5.5 | -8.1 pp | -5.4 pp | 49.1% | 43.8% |
| Claude Mythos 5.2 | +0.0 pp | -4.0 pp | 80.0% | 76.0% |
| Claude Opus 5.5 | +1.6 pp | +2.7 pp | 78.4% | 81.1% |
| Claude Sonnet 5.5 | +18.9 pp | +10.7 pp | 51.8% | 62.5% |
| GPT 5.6 Terra | +16.2 pp | +14.3 pp | 36.6% | 50.9% |
| GPT 6 Luna | +18.9 pp | +18.8 pp | 18.8% | 37.5% |
| GPT 6.1 Sol | +10.8 pp | +8.1 pp | 54.8% | 62.9% |
| GPT 6.1 Terra | +5.4 pp | +7.1 pp | 44.6% | 51.8% |
| GPT 6.2 Sol | +8.3 pp | +12.6 pp | 53.2% | 65.8% |
| GPT 6.3 Astra | +26.9 pp | +15.7 pp | 61.8% | 77.5% |

**Haiku** remains worse with MCP: 49.1% versus 43.8% cumulative correctness. Its four completed sweeps give 49.0% versus 43.0%. Lower token use per attempt is accompanied by 3.1% more tokens per verified pass.

**Mythos** moves from the first report’s tie to 80.0% without MCP and 76.0% with MCP across its two completed sweeps. Tokens per verified pass rise 6.7% with MCP.

**Opus** reaches 81.0% versus 84.0% across four full sweeps. Its cumulative advantage is smaller after including the earlier evaluated records, and tokens per verified pass rise 7.6%.

**Sonnet** combines higher correctness with lower recorded token use: its cumulative MCP gain is 10.7 points, with 30.0% fewer tokens per verified pass.

**Luna** has a substantial MCP gain alongside low absolute success. Its full-sweep rates are 18.0% without MCP and 36.0% with MCP. The cumulative token cost per verified pass falls 63.1%.

**Astra** retains a positive cumulative effect of 15.7 points. Both new sweeps finished with 39 passes out of 50; each has a four-point MCP advantage. Tokens per verified pass fall 20.7% in the cumulative comparison.

Haiku’s negative effect is measured. Its cause remains open: tool overhead, retrieval relevance and allocation of the execution budget need trace-level investigation. The report does not assign a cause from pass rates alone.

### Family Summaries

Family rows group the named GPT variants by base version. Exact-model results remain above, with variant membership and denominators in the data.

| Family | Without MCP | With MCP | Difference | Token Reduction Per Pass |
|---|---:|---:|---:|---:|
| GPT 5.6 | 33.8% | 48.6% | +14.9 pp | +33.2% |
| GPT 6 | 21.6% | 39.9% | +18.2 pp | +58.6% |
| GPT 6.1 | 48.3% | 55.7% | +7.5 pp | +12.4% |
| GPT 6.2 | 52.0% | 64.2% | +12.2 pp | +23.2% |
| GPT 6.3 | 61.8% | 77.5% | +15.7 pp | +20.7% |

## Tokens, Time And Successful Work

Input, output and total token values come from the usage fields saved by the harness. The reduction formula is `(without MCP − with MCP) / without MCP × 100`. Tokens per verified pass divide all measured work in an arm, including failures, by its verified passes. A lower token count alone can coincide with lower correctness, so the two measures are assessed together.

![Tokens per verified pass](figures/tokens-per-pass.png)

| Model | Input B / C | Output B / C | Total B / C | Tokens Per Pass B / C | Runtime B / C |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 121 / 125 | 32,182 / 30,715 | 32,302 / 30,840 | 42,503 / 39,204 | 13.81 min / 12.70 min |
| Claude Haiku 5.5 | 177 / 175 | 42,431 / 38,972 | 42,608 / 39,147 | 86,765 / 89,479 | 4.79 min / 4.14 min |
| Claude Mythos 5.2 | 119 / 125 | 31,026 / 31,440 | 31,145 / 31,565 | 38,932 / 41,533 | 14.85 min / 12.47 min |
| Claude Opus 5.5 | 109 / 123 | 18,447 / 20,538 | 18,556 / 20,661 | 23,675 / 25,482 | 16.48 min / 15.07 min |
| Claude Sonnet 5.5 | 172 / 152 | 21,794 / 18,417 | 21,965 / 18,569 | 42,416 / 29,710 | 3.91 min / 3.14 min |
| GPT 5.6 | 428,082 / 308,217 | 8,266 / 7,967 | 436,348 / 316,184 | 1,090,870 / 632,368 | 4.77 min / 4.28 min |
| GPT 5.6 Luna | 509,900 / 470,562 | 9,070 / 7,835 | 518,970 / 478,397 | 3,113,822 / 1,148,152 | 4.19 min / 3.62 min |
| GPT 5.6 Sol | 399,326 / 335,271 | 8,651 / 9,523 | 407,977 / 344,794 | 1,495,915 / 758,547 | 4.45 min / 4.24 min |
| GPT 5.6 Terra | 640,672 / 642,857 | 16,794 / 15,961 | 657,465 / 658,818 | 1,820,674 / 1,293,679 | 8.80 min / 8.43 min |
| GPT 6 | 354,831 / 296,119 | 6,735 / 7,214 | 361,566 / 303,332 | 723,133 / 606,665 | 3.88 min / 3.88 min |
| GPT 6 Astra | 277,140 / 258,350 | 6,097 / 5,401 | 283,236 / 263,750 | 849,708 / 395,626 | 4.29 min / 4.01 min |
| GPT 6 Luna | 745,551 / 549,008 | 11,013 / 9,136 | 756,564 / 558,143 | 3,738,316 / 1,378,943 | 5.79 min / 5.22 min |
| GPT 6 Sol | 299,752 / 252,735 | 6,543 / 4,553 | 306,295 / 257,288 | 918,886 / 385,932 | 4.00 min / 4.06 min |
| GPT 6.1 Sol | 932,554 / 988,712 | 5,824 / 5,163 | 938,378 / 993,875 | 1,655,961 / 1,529,038 | 4.39 min / 4.39 min |
| GPT 6.1 Terra | 816,015 / 786,335 | 5,748 / 5,106 | 821,763 / 791,441 | 1,783,827 / 1,498,686 | 5.36 min / 4.78 min |
| GPT 6.2 Astra | 230,312 / 224,069 | 5,018 / 4,107 | 235,330 / 228,176 | 564,792 / 456,353 | 2.95 min / 2.71 min |
| GPT 6.2 Sol | 893,193 / 860,458 | 6,912 / 5,670 | 900,105 / 866,129 | 1,660,538 / 1,269,531 | 4.62 min / 3.97 min |
| GPT 6.3 Astra | 445,938 / 444,232 | 3,930 / 3,229 | 449,868 / 447,461 | 714,076 / 566,406 | 3.79 min / 3.56 min |

B = without MCP; C = with MCP. Table values are means except tokens per verified pass, which is a ratio of totals.

The included records contain **972,903,009 input**, **37,622,450 output** and **1,010,525,459 total recorded tokens**. These sums retain recorded partial usage; the paired efficiency calculations use only complete usage on both sides.

Claude input counts are unusually small in the exported fields. Cached context, hidden reasoning and upstream internal accounting cannot be reconstructed from those fields. The values measure what the harness received; comparisons across providers are not billing comparisons.

### Dollar Cost And Tool Accounting

Actual per-attempt dollar cost was not recorded. Dollar-cost rankings and MCP dollar-savings estimates are therefore unavailable. Subscription allowance meters also include activity outside this benchmark and are not treated as invoices. No list-price estimate replaces missing measured cost.

Model-call and provider-retry counts are included per attempt. Documentation MCP-call counts are absent from the exported result schema and remain unavailable. They are not inferred from model calls.

## Task Results

The task summary gives each evaluated model equal weight within a task. The model sets differ across tasks. The downloadable task-by-model matrix supports a more focused comparison.

![Task effects](figures/task-effects.png)

| Task | Without MCP | With MCP | Difference |
|---|---:|---:|---:|
| Tip Retrieval | 94.7% | 92.9% | -1.9 pp |
| Transaction Submission | 77.3% | 90.9% | +13.6 pp |
| Hashlock Contract | 62.9% | 75.0% | +12.1 pp |
| sUDT Script | 52.0% | 98.1% | +46.2 pp |
| Type-ID Data Cell | 63.6% | 75.0% | +11.4 pp |
| Since Lock | 47.7% | 50.8% | +3.0 pp |
| Data Guard | 59.8% | 56.1% | -3.8 pp |
| Token Conservation | 60.6% | 56.8% | -3.8 pp |
| ACP Deposit | 72.7% | 86.4% | +13.6 pp |
| Address Tool | 0.0% | 0.0% | +0.0 pp |
| CCC Transaction-Builder Repair | 49.2% | 42.4% | -6.8 pp |
| Cell Dependency Resolver | 60.6% | 59.8% | -0.8 pp |
| Cell Query Indexer | 8.6% | 8.5% | -0.1 pp |
| DAO Withdrawal Planner | 0.0% | 0.0% | +0.0 pp |
| Grouped Cell Contract Repair | 93.2% | 95.5% | +2.3 pp |
| JavaScript State Transition | 81.8% | 81.8% | +0.0 pp |
| Molecule Transaction Encoding | 34.8% | 46.2% | +11.4 pp |
| Multi Recipient Transfer | 81.8% | 97.7% | +15.9 pp |
| Multisig Transaction Builder | 0.0% | 0.0% | +0.0 pp |
| Sighash Witness Groups | 47.0% | 42.4% | -4.5 pp |
| Spore Creation | 61.4% | 81.8% | +20.5 pp |
| Transaction Balancing | 57.6% | 67.4% | +9.8 pp |
| Type-ID Upgrade | 70.5% | 90.9% | +20.5 pp |
| xUDT Issuance | 61.4% | 79.5% | +18.2 pp |
| xUDT Transfer | 75.0% | 95.5% | +20.5 pp |

Persistent low-success tasks identify boundaries of these models under the recorded task contracts and budgets. Their results alone do not establish whether the limiting factor is task difficulty, the contract, tooling, implementation strategy or documentation. The retained verifier outcomes support targeted investigation.

## Variation Across Sweeps

The figure below shows each completed sweep’s paired MCP effect in chronological order. Variation between sweeps is part of the evidence. The underlying campaign IDs, grades, challenge bindings and resource metrics are retained in the sweep export.

![Sweep effects](figures/sweep-effects.png)

Completed full-sweep results provide an additional view of coverage. Earlier Astra coverage includes a split core/TestNet run; its protocol bindings remain explicit in the supporting data. The sweep series does not make that run an identical-protocol replication.

### Population Sensitivity

| Analysis | Without MCP | With MCP | Difference | Tokens Per Pass |
|---|---:|---:|---:|---:|
| Main benchmark | 51.1% | 59.9% | +8.8 pp | 19.1% lower |
| All included full-sweep records | 54.5% | 62.1% | +7.5 pp | 16.2% lower |
| Latest full sweep per model | 57.8% | 62.5% | +4.7 pp | 6.5% lower |
| New completed sweeps | 53.2% | 60.5% | +7.2 pp | 18.8% lower |

These views expose how cohort selection changes the magnitude of the observed effect. The latest-sweep view gives each model with full coverage one campaign. The main result keeps the previously published population and adds completed sweeps. The first publication remains independently reproducible.

## Failures

| Recorded Outcome | Without MCP | With MCP | Total |
|---|---:|---:|---:|
| Pass | 591 | 692 | 1283 |
| Agent Failure | 518 | 433 | 951 |
| Protocol Violation | 47 | 32 | 79 |
| Infrastructure Failure | 7 | 3 | 10 |

Agent failures retain their verifier outcome and execution termination reason. Signing-policy violations are failed correctness outcomes. Infrastructure failures are unscored; an authorized retry keeps its predecessor and resolves the same planned slot.

| Agent Termination On Failed Attempts | Without MCP | With MCP |
|---|---:|---:|
| Step / Call Budget Exhausted | 438 | 398 |
| Repeated Format Error | 4 | 6 |
| Submitted, Failed Verification | 46 | 5 |
| Time Budget Exhausted | 30 | 24 |

A step/time limit does not automatically fail correctness: the verifier can still pass artifacts left at termination. Conversely, normal agent termination does not imply a correct submission. The data preserve these distinctions.

## Interpretation

The expanded benchmark shows an aggregate MCP correctness gain of +8.8 pp and 19.1% lower recorded token use per verified success. The gain varies substantially by model and task. Haiku and Mythos retain negative correctness effects; the tables include the associated resource trade-offs.

The results support claims about CKB AI’s documentation tools on the evaluated development tasks. They also identify specific regressions and persistent task failures for follow-up. Repeated observations share task definitions, and some challenges recur across cohorts. Sample counts do not establish independent draws. This report makes no significance or equivalence claim from those counts.

Further runs should follow reviewer questions: inspect task contracts with persistent failures, examine paired failure traces, and improve comparable cache/token accounting. Real repetitions and new provider coverage can extend a later version.

## Data And Reproduction

The release includes per-attempt outcomes and usage, model and family results, task-by-model data, sweep records, task budgets, frozen inputs, intents, manifests, preflight evidence, cleanup receipts and SHA-256 checksums. The analysis validates the evidence bindings and regenerates the arithmetic offline. That audit verifies the retained records; it does not re-execute the remote models or independently certify every verifier contract.

- [Methodology](METHODOLOGY.md)
- [Data and sample counts](DATA.md)
- [Reproduce the analysis and figures](REPRODUCING.md)
- [Per-attempt CSV](data/attempts.csv)
- [Exact-model CSV](data/model-metrics.csv)
- [Sweep CSV](data/sweep-metrics.csv)
- [Task-by-model CSV](data/task-model-metrics.csv)
- [Computed metrics](data/metrics.json)
- [Main population](data/selected-attempts.json.gz)
- [Released archive](data/all-attempts.json.gz)
- [Checksums](data/checksums.json)
- [Public evidence](provenance/public-evidence.tar.gz)
- [December 24 publication](../2026-12-24/README.md)
