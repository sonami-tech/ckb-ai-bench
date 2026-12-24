# CKB Development With And Without MCP

## Results From The December 2026 Campaign

CKB AI Bench evaluates whether task-scoped CKB documentation tools help coding agents produce independently verified CKB development work. This report covers the recorded campaign through **24 December 2026, 09:37 UTC**. Models were accessed through Share AI and Omni; exact model names and configurations are preserved in the dataset.

Across the benchmark population, verified correctness increased from **48.3% without MCP to 59.2% with MCP**, a **10.9 percentage-point improvement**. Mean total tokens per attempt fell only **0.6%**, while tokens spent per verified pass, including failed work, fell **18.8%**. The principal observed benefit was successful completion per unit of recorded work.

The effect was not universal. Sonnet and Astra showed larger correctness gains; Mythos tied; Haiku performed worse with MCP. Opus gained slightly in correctness while consuming more tokens. All of those outcomes remain in the release.

## What Was Evaluated

The frozen suite contains 25 equally weighted tasks: 16 hermetic local tasks and nine TestNet tasks. Tasks cover address handling, transaction construction, serialization, signing/witness behavior, cell dependencies, token and application protocols, and executable contract builds. Each task receives its own step, provider-call and wall-time budgets.

**B — without MCP:** the baseline research/work environment, with no model-visible CKB documentation surface. **C — with MCP:** the same frozen model, task, challenge, budget, chain profile and execution source, plus the task-declared `search_resources` and `ckb://docs/` resource-read surface. The MCP condition gives agents access to CKB AI’s documentation search and resource-reading tools.

Direct RPC and constrained signing are symmetric harness capabilities where a task needs them. An independent verifier grades the submitted artifact or chain state. Exhausting a step/time budget does not determine correctness by itself: artifacts remaining at termination can still pass.

## Main Benchmark

Every treatment comparison below uses completed, scored B/C pairs. Cohorts and original attempts remain identifiable in the data.

| Measure | Without MCP | With MCP | Observed Change |
|---|---:|---:|---:|
| Verified correctness | 48.3% | 59.2% | +10.9 pp |
| Mean agent runtime | 6.69 min | 6.25 min | 6.5% lower |
| Mean input tokens | 339,027 | 337,678 | 0.4% lower |
| Mean output tokens | 14,435 | 13,798 | 4.4% lower |
| Mean total tokens | 353,462 | 351,475 | 0.6% lower |
| Tokens per verified pass | 695,191 | 564,744 | 18.8% lower |
| Mean model calls | 53.0 | 51.6 | 2.7% lower |

Positive token-reduction values mean lower use with MCP. Tokens per verified pass sum tokens from both successful and failed attempts in that arm, then divide by verified passes. Token metrics use only pairs with complete usage in both arms. Runtime is observational across changing hardware and concurrency; it is not a controlled causal speed measurement.

## Model Performance

These are exact-model matched results from the benchmark population. The table is ordered by model name. Uneven task and cohort coverage prevents a controlled cross-model ranking. Exact-model data retain family variants and earlier partial cohorts.

![Matched model pass rates](figures/model-pass-rates.png)

| Model | Without MCP | With MCP | Difference | Tokens Per Attempt: Reduction | Tokens Per Pass: Reduction |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 76.0% | 80.0% | +4.0 pp | +3.3% | +8.2% |
| Claude Haiku 5.5 | 54.1% | 45.9% | -8.1 pp | +5.0% | -11.8% |
| Claude Mythos 5.2 | 76.0% | 76.0% | +0.0 pp | +0.5% | +0.5% |
| Claude Opus 5.5 | 77.0% | 78.7% | +1.6 pp | -13.8% | -11.4% |
| Claude Sonnet 5.5 | 45.9% | 64.9% | +18.9 pp | +20.9% | +44.0% |
| GPT 5.6 | 33.3% | 41.7% | +8.3 pp | +27.5% | +42.0% |
| GPT 5.6 Luna | 16.7% | 41.7% | +25.0 pp | +7.8% | +63.1% |
| GPT 5.6 Sol | 25.0% | 41.7% | +16.7 pp | +15.5% | +49.3% |
| GPT 5.6 Terra | 29.7% | 45.9% | +16.2 pp | -1.8% | +40.1% |
| GPT 6 | 41.7% | 41.7% | +0.0 pp | +16.1% | +16.1% |
| GPT 6 Astra | 25.0% | 50.0% | +25.0 pp | +6.9% | +53.4% |
| GPT 6 Luna | 21.6% | 40.5% | +18.9 pp | +18.0% | +55.3% |
| GPT 6 Sol | 25.0% | 50.0% | +25.0 pp | +16.0% | +58.0% |
| GPT 6.1 Sol | 48.6% | 59.5% | +10.8 pp | -2.7% | +16.0% |
| GPT 6.1 Terra | 40.5% | 45.9% | +5.4 pp | -5.0% | +7.3% |
| GPT 6.2 Astra | 41.7% | 50.0% | +8.3 pp | +3.0% | +19.2% |
| GPT 6.2 Sol | 55.6% | 63.9% | +8.3 pp | -15.9% | -0.8% |
| GPT 6.3 Astra | 48.1% | 75.0% | +26.9 pp | +2.7% | +37.6% |

**Sonnet** shows a correctness gain and lower token use both per attempt and per verified pass. **Opus** shows a small correctness improvement but more tokens under MCP. **Mythos** has equal aggregate pass rates; that is a single-sweep observation, not proof of equivalence or reproducibility. **Haiku** regresses on correctness; fewer tokens per attempt do not compensate for the lower number of verified passes.

![Tokens per verified pass](figures/tokens-per-pass.png)

### Family Summaries

The GPT rows below combine variants for presentation. They are descriptive family summaries, not repeated measurements of one exact model.

| Family | Without MCP | With MCP | Difference |
|---|---:|---:|---:|
| GPT 5.6 | 27.4% | 43.8% | +16.4 pp |
| GPT 6 | 26.0% | 43.8% | +17.8 pp |
| GPT 6.1 | 44.6% | 52.7% | +8.1 pp |
| GPT 6.2 | 52.1% | 60.4% | +8.3 pp |
| GPT 6.3 | 48.1% | 75.0% | +26.9 pp |

## Task-Level Results

Each task gives its evaluated models equal weight. The model set differs between tasks, so task differences are descriptive. Paired details and cohort counts are retained in `data/metrics.json`.

![Task-level differences](figures/task-effects.png)

| Task | Without MCP | With MCP | Difference |
|---|---:|---:|---:|
| 01 tip | 93.5% | 91.7% | -1.9 pp |
| 04 send tx | 77.3% | 100.0% | +22.7 pp |
| 05 hashlock | 63.6% | 72.7% | +9.1 pp |
| 06 sudt script | 46.5% | 98.1% | +51.7 pp |
| 08 type id data cell | 63.6% | 81.8% | +18.2 pp |
| 09 since lock | 45.5% | 54.5% | +9.1 pp |
| 10 data guard | 54.5% | 54.5% | +0.0 pp |
| 11 token conservation | 63.6% | 54.5% | -9.1 pp |
| acp deposit | 77.3% | 90.9% | +13.6 pp |
| address tool | 0.0% | 0.0% | +0.0 pp |
| ccc transaction builder repair | 50.0% | 36.4% | -13.6 pp |
| cell dependency resolver | 72.7% | 54.5% | -18.2 pp |
| cell query indexer | 5.2% | 8.9% | +3.7 pp |
| dao withdrawal planner | 0.0% | 0.0% | +0.0 pp |
| grouped cell contract repair | 90.9% | 90.9% | +0.0 pp |
| javascript state transition | 80.0% | 70.0% | -10.0 pp |
| molecule transaction encoding | 22.7% | 45.5% | +22.7 pp |
| multi recipient transfer | 81.8% | 100.0% | +18.2 pp |
| multisig transaction builder | 0.0% | 0.0% | +0.0 pp |
| sighash witness groups | 36.4% | 36.4% | +0.0 pp |
| spore creation | 68.2% | 81.8% | +13.6 pp |
| transaction balancing | 54.5% | 81.8% | +27.3 pp |
| type id upgrade | 68.2% | 81.8% | +13.6 pp |
| xudt issuance | 59.1% | 81.8% | +22.7 pp |
| xudt transfer | 72.7% | 100.0% | +27.3 pp |

Several tasks show no successful attempts in either arm, including address-tool, multisig transaction building and DAO withdrawal planning. A zero/zero result does not establish that MCP has no value or that those tasks are impossible. It identifies a ceiling under the evaluated task contracts, models and budgets. Artifact-level failure evidence is needed to distinguish model limitations from task-contract problems.

## Full-Suite Sensitivity Check

As a secondary check, select the latest completed 25-task sweep for each exact model with full coverage. Keep infrastructure failures unscored and require complete matched pairs for treatment metrics. The benchmark remains the main result.

| Population | Without MCP | With MCP | Correctness Difference | Token Change Per Attempt | Tokens Per Pass |
|---|---:|---:|---:|---:|---:|
| Main benchmark | 48.3% | 59.2% | +10.9 pp | 0.6% lower | 18.8% lower |
| Latest full sweeps only | 55.5% | 62.8% | +7.3 pp | 3.9% higher | 7.9% lower |

The direction of pooled correctness remains positive, but the magnitude changes with cohort selection. The token result is also population-dependent. Neither summary is a guarantee for an unseen model, task or repeated run.

### Historical And Diagnostic Check

The separately retained historical/diagnostic population shows **52.4% without MCP versus 57.6% with MCP**, a **5.2 pp** difference. It uses **5.8% more tokens per attempt** with MCP and **3.7% fewer tokens per verified pass**. Effects differ by cohort and model. Older harness defects, source versions, budgets and suite freezes prevent treating this as equivalent replication of the main benchmark. These records remain outside its headline metrics.

## Failures And Resource Accounting

The main dataset retains 544 passes, 449 agent failures, 20 signing-policy violations and two infrastructure failures. Signing-policy violations are scored zero. Infrastructure failures are unscored and never silently converted to passes or ordinary model failures. Raw retry predecessors remain alongside their successor attempts.

The infrastructure failures are provider-call errors in GPT 6.2 Sol’s JavaScript/MCP slot and GPT 6 Luna’s transaction-balancing/baseline slot. Luna’s whole-task retry failed verification. Both attempts remain in the archive. The fourth worker also failed source readiness before any attempt was reserved; that operational startup failure is not fabricated into an extra benchmark attempt.

Input, output and total token counts come from the API usage records. Claude input counts are unusually small and have not been independently shown to include cached context. Hidden reasoning, context-cache reuse and upstream internal accounting cannot be reconstructed from these records. Cross-provider token ratios should therefore not be interpreted as billing comparisons.

**Actual per-attempt dollar costs and MCP-call counts are unavailable in the exported result schema.** They remain blank/null. Daily subscription allowance counters are operational limits, not benchmark invoices. No list-price estimate is substituted for measured cost.

## What This Release Supports

This campaign provides descriptive evidence that the evaluated CKB documentation treatment can improve verified completion, and that the effect varies across tasks and models. The evidence does not establish universal MCP superiority, prove equivalence under a tied sweep, or establish repeatability for single-sweep configurations.

The next experiments should be selected from reviewer feedback: targeted real repeats, task-contract review for persistent failures, and comparable token/cache accounting. No synthetic attempts, filled outcomes or resampled pseudo-runs have been inserted into the released dataset.

## Evidence And Reproduction

The released archive contains **1,767 unique raw attempt records**. The main population contains **1,015 records**, with **1,013 scored outcomes**, **505 completed scored B/C pairs**, and **474 token-complete pairs**. Three scored attempts are unpaired; 31 scored pairs are excluded only from token comparisons because one arm has incomplete usage. The remaining **752 historical records** are retained outside main metrics.

These counts describe evidence coverage, not independent draws. Paired observations within a task, cohort and reused challenge can be dependent. No confidence intervals or significance claims are inferred from raw record counts.

Every exported result has been checked against its immutable intent, campaign manifest and preflight digest. This validates recorded bindings and reproducible arithmetic; it is not an independent re-execution or a guarantee that every task/verifier contract is correct. Private signer keys, provider credentials and private agent runtime state are excluded.

- [Methodology and population rules](METHODOLOGY.md)
- [Data fields, missing values and archive layout](DATA.md)
- [Reproduce the published analysis](REPRODUCING.md)
- [Per-attempt CSV](data/attempts.csv)
- [Exact-model CSV](data/model-metrics.csv)
- [Computed metrics and sample counts](data/metrics.json)
- [Main population JSON](data/selected-attempts.json.gz)
- [All historical and current attempts](data/all-attempts.json.gz)
- [Recorded sweep coverage](data/coverage.json)
- [SHA-256 checksums](data/checksums.json)
- [Frozen suite and model-profile inputs](provenance/frozen-inputs.tar.gz)
- [Public intents, manifests, results and receipts](provenance/public-evidence.tar.gz)
