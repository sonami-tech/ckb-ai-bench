# Methodology

## Population And Preservation

The main result intentionally combines compatible complete sweeps and partial cohorts. Its selection was recorded before this publication package was prepared; it is not restricted to successful models or favorable task outcomes. `data/selection.json` freezes the selected attempt IDs and the historical filter. The analysis checks exact equality between those IDs and the selected records.

The release contains 1,767 unique raw result records. Of those, 1,015 belong to the main mixed benchmark and 752 are historical or diagnostic records outside it. Every record remains downloadable. Archive inclusion does not imply inclusion in the headline comparison. The historical population spans older code, suite freezes, budgets and validation runs, including versions affected by repaired infrastructure defects.

The 752-record historical population is a descriptive appendix. Its raw pooled pattern must not be interpreted as a controlled replication. Source revision and suite freeze remain available to stratify it further.

## Treatment And Pairing

Only arms B and C enter this report. B excludes the task-declared CKB documentation surface. C adds the frozen `search_resources` and `ckb://docs/` resource-read treatment. Ordinary execution, task budgets, direct RPC and constrained signing where required remain symmetric. Verifiers do not rely on the documentation server under evaluation.

A pair is identified by campaign ID, task ID, trial ID and frozen model-profile digest. Both arms must have a completed, correctness-eligible grade. Their task-content digest, budget, challenge digest, chain profile, source binding and model profile must match exactly. The analysis fails rather than arbitrarily choosing among duplicate scored arms.

An infrastructure failure is retained but does not provide a correctness score. An allowed whole-task retry is a separate attempt linked to its predecessor. A valid retry may resolve its slot; it does not erase the original failure or add a second independent slot. Luna has 51 raw records for 50 planned slots because of one retry. GPT 6.2 Sol has 50 raw records but one unscored slot. Its remaining unmatched baseline attempt is not included in paired treatment metrics.

The main population has 1,013 scored records and 505 completed scored pairs. Three scored records lack a scored matching arm and remain in outcome totals, not paired comparisons. Twenty signing-policy violations are completed zero-score outcomes. The term verified correctness is used instead of a strict unretried Pass@1 claim.

## Metrics

For each paired arm, pass rate is verified passes divided by completed paired grades. The MCP correctness difference is `100 × (C pass rate − B pass rate)` percentage points.

Token comparisons require complete input, output and total accounting in both arms. The report checks that input plus output equals total and that all values are nonnegative integers. There are 474 such pairs. The other 31 scored pairs remain in correctness and timing analyses but are excluded from token calculations. No missing token values are filled.

Token reduction is `100 × (mean B tokens − mean C tokens) / mean B tokens`. Positive means fewer tokens with MCP. Tokens per verified pass are the sum of tokens across all measured attempts in an arm, including failed work, divided by the number of verified passes in that measured arm. The metric is undefined if there are no verified passes.

Mean runtime measures recorded agent seconds, not total campaign duration. Setup, preflight, reservation, grading and teardown have separate contracts and are not silently added to agent runtime. Runtime is observational: the campaign spans different hardware sizes and concurrent-worker conditions. No hardware-normalized causal speed claim is made.

Per-task summaries first average paired outcomes for each model within a task, then average model rates equally. Models have different task coverage, so an across-task ranking would confound task difficulty with model composition.

Exact-alias and family tables are both supplied. Family grouping takes the base version from a provider alias, such as `gpt-6.1-terra` and `gpt-6.1-sol`. The grouping does not assert identical weights, tuning, effective reasoning, pricing or upstream identity.

## Full Sweeps And Dependence

One full sweep covers 25 task definitions in both arms, or 50 planned slots. Raw infrastructure retries may increase the record count. A family can have multiple full sweeps distributed across variants without one variant having been repeated.

Opus has two completed sweeps of the same provider alias. Astra has two historical full runs: its first combines 34 core attempts and 16 funded TestNet attempts, and its second is a single 50-attempt campaign. Its first core cohort uses a different historical suite freeze and is not silently pooled as an identical-protocol replication. Astra also has a partial 15-attempt third cohort that reuses second-run challenge seeds.

GPT 6.1 has two family-level full sweeps, one Terra and one Sol. Sonnet and Haiku each have one full sweep plus 24 earlier observations over four distinct tasks with repetitions. Fable and Mythos each have one full sweep. Other partial diagnostic coverage is recorded in the per-attempt and campaign data.

The secondary full-suite sensitivity analysis selects the latest completed full-coverage campaign for each exact model, then applies the same pairing and token rules. It preserves raw retries and unscored failures. This comparison is additional context; it does not replace the main mixed population.

Repeated tasks, shared challenge seeds, model aliases and single sweeps create dependence and sampling limits. This release does not infer independence from raw record counts, manufacture confidence intervals from synthetic attempts, claim statistical equivalence from a tied rate, or claim repeatability from one sweep.

## Budget And Failure Interpretation

The frozen task registry specifies per-task step, provider-call and wall-time limits. Budgets are not modified to force comparable completion percentages. Code that remains after a budget expires is independently graded, so a timeout or step limit may still yield a pass.

A verifier failure is an observed task failure under this contract, not proof that the model can never solve it. Tasks with zero passes in both arms require contract and artifact review before drawing capability conclusions. Signing-policy violations identify constrained-signer refusal; they do not show that funds were improperly transferred.

Infrastructure errors remain unscored even if grading would otherwise be tempting. Provider credentials, private signer material, private agent transcripts and runtime workspaces are not part of the public bundle. Public result documents and retained public proof metadata are preserved unchanged.

## Provider And Accounting Limits

Models were accessed through Share AI and Omni. Exact requested model names, returned names, profiles and qualification responses are preserved. Qualification checks protocol compatibility at the recorded time; it does not guarantee stable behavior across future provider updates.

Token counts are provider/proxy reported. Claude input counts are unusually small, and inclusion of cached context has not been independently verified. Hidden reasoning and cache accounting cannot be reconstructed. Cross-provider token values should not be interpreted as interchangeable billing units.

No actual per-attempt dollar cost is recorded in these result documents. Subscription quotas are not a substitute. MCP-call counts are not present in the public result schema and remain unavailable. Model-call and provider-retry counts are distinct from MCP calls.

## Audit Scope

`analyze.py` checks every exported result against the archived intent, campaign-manifest and preflight hashes. It verifies uniqueness, population membership, pair bindings, token invariants and retry predecessors. `data/checksums.json` covers data and provenance files. This validates retained evidence and arithmetic; it does not re-execute all tasks or independently certify the verifiers, past network conditions or container contents.

The image digests, suite snapshot, model-profile inputs and historical source commit are retained for further examination. Exact live re-execution still requires the pinned container images, compatible host setup, funded fresh signer leases, provider access and the relevant services. Fresh runs must use new campaign IDs and remain separate from this release.
