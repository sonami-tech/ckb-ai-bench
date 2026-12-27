# Methodology

## Population

Version 2 retains the first release's selected attempt IDs and adds every completed follow-up sweep at collection close. Selection depends on completion and the existing eligibility contract. It does not depend on whether an outcome favors MCP. The 26 additions cover all 25 tasks in both arms, retaining infrastructure predecessors and retries. The frozen attempt-ID list is in `data/selection.json`.

The main population has 2,323 records. The released archive has 3,075, including the same 752 earlier diagnostic records retained outside the first headline analysis. The old selected records are byte-for-byte identical. The old publication directory remains unchanged.

## Pairing And Correctness

A pair is keyed by campaign, task, trial and model-profile digest. Both arms need correctness-eligible passed/failed grades. Task-content digest, task budget, challenge digest, chain profile, execution source and model profile match exactly. Duplicate scored outcomes for an arm cause analysis failure. Signing-policy violations score zero. Infrastructure failures are retained without a correctness score. A valid whole-task retry can resolve its original slot; its predecessor stays in the archive.

Verified pass rate is verified passes divided by completed paired grades. The MCP effect is `100 × (C rate − B rate)` percentage points. This is verified correctness under the recorded retry contract. Each task's summary first averages its repeats per model, then gives its models equal weight. Pooled results weight recorded paired slots. Model and family tables retain the variants actually evaluated.

## Tokens And Time

Both arms must have complete nonnegative integer input/output/total usage, with input plus output equal to total. Pairs missing this usage remain in correctness analyses. No missing fields are filled. Token reduction is `100 × (B mean − C mean) / B mean`. Tokens per verified pass sum successful and failed measured work in an arm and divide by verified passes within that measured population.

Agent runtime is recorded execution time, excluding setup/preflight/reservation/grading. Hardware size, concurrency and provider conditions varied. Runtime ratios are observational. Model calls and provider retries are distinct from documentation tool calls. Per-attempt dollar cost and MCP-call counts remain unavailable.

Claude usage exports have small input counts and do not establish complete cache accounting. Cross-provider token counts are not interchangeable billing units. Actual usage fields are preserved without reconstruction.

## Repetition And Sensitivity

Full sweeps cover 25 tasks in both arms. Infrastructure retries can add raw records. The underlying coverage file records exact models, family totals, campaigns and sweep counts. An earlier Astra sweep combines core and funded TestNet campaigns with explicit protocol provenance; only previously accepted records from it enter the main metrics. The sweep series exposes chronology and binding differences. A complete sweep is not automatically an independent replication: task definitions and challenge seeds can recur.

Sensitivity results include all selected full-sweep records, the latest full campaign per exact model, and newly completed sweeps. They use the same pairing and token rules. Earlier diagnostic results remain a separate descriptive population. No confidence intervals or significance claims are derived by treating dependent attempts as independent draws.

## Task Budgets And Evidence

The added sweeps retain source revision `f196bd7329053bf83bd854746d5b5151a2e8f91b`, its AMD64 images and frozen task inputs. `data/task-budgets.json` lists each task's step, call and time ceilings and chain track. A budget expiry still allows independent grading of submitted artifacts. This preserves the distinction between termination reason and correctness.

Every exported result is checked against its intent, campaign manifest and preflight digest. Retry predecessors and cleanup receipts are retained. This establishes recorded bindings and arithmetic, not an independent re-execution of models or a blanket certification of task/verifier correctness. Private credentials, signing keys, transcripts and runtime workspaces are excluded.
