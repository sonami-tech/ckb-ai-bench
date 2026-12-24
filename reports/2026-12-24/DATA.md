# Data And Evidence Guide

## Files

| File | Contents |
|---|---|
| `data/all-attempts.json.gz` | All 1,767 unique raw result documents recovered by the final export |
| `data/selected-attempts.json.gz` | The 1,015-record mixed benchmark population |
| `data/selection.json` | Frozen population membership, historical filter and final cohort IDs |
| `data/attempts.csv` | One flattened row per archived attempt, with population labels |
| `data/model-metrics.csv` | Exact-alias B/C metrics and denominator counts |
| `data/metrics.json` | Main, model, family, task, cohort, diagnostic and sensitivity metrics |
| `data/coverage.json` | Full sweeps by exact model and family, plus the historical split Astra run |
| `data/checksums.json` | SHA-256 hashes for data and provenance files |
| `provenance/public-evidence.tar.gz` | Public campaign manifests, model qualifications, intents, preflight requirements/evidence, result files and cleanup receipts |
| `provenance/frozen-inputs.tar.gz` | Frozen suite registry, task prompts/contracts and model-profile documents |
| `provenance/frozen-source.bundle` | The original campaign source commit relative to its upstream parent |

The two result arrays are sorted by attempt ID. IDs are preserved from the original stores; they are not renumbered for presentation. Historical-only records retain their original outcomes and do not contribute to main metrics. Compressed files are downloadable artifacts; use Python's standard `gzip` and `json` modules to inspect them.

## Attempt Identity

Each raw result contains the following structures. Consult `ckbbench/run/task_attempt.py` for the original schema implementation.

| Field | Meaning |
|---|---|
| `attempt_id` | Unique execution attempt; a retry receives a new ID |
| `created_utc` | Result creation time in UTC, not an assumed campaign start time |
| `identity.campaign_id` | Frozen campaign membership |
| `identity.task_id` | Task definition identifier |
| `identity.trial_id` | Declared trial within that campaign |
| `identity.arm` | B without the CKB documentation treatment; C with it |
| `identity.requested_model` | Exact model name requested |
| `identity.model_profile_sha256` | Frozen model configuration binding |
| `identity.model_variant_id` | Provider/profile variant identity |
| `identity.thinking_level` | Recorded profile setting; not inferred capability |
| `identity.budget` | Step, provider-call and wall-time contract |
| `identity.execution_source` | Source revision/tree, image, toolchain and concurrency bindings |
| `identity.suite_freeze_sha256` | Suite identity; different freezes remain distinguishable |
| `identity.task_content_sha256` | Task content binding |
| `identity.trial_challenge_sha256` | Challenge binding shared between matched arms |
| `identity.chain_track` | Local-hermetic or TestNet task execution |
| `identity.treatment_profile_sha256` | Frozen task treatment identity |

Campaign, intent, preflight and receipt documents are indexed under `campaigns/<campaign_id>/` in the public-evidence archive. Retry relationships are stored in intent documents and summarized in `metrics.json` under `evidence_audit.retry_links`. A provider retry within one attempt is different from a whole-task infrastructure retry.

## Outcomes

| Outcome | Treatment In Analysis |
|---|---|
| `pass` | Completed verified success |
| `agent_fail` | Completed task failure |
| `protocol_violation` | Completed zero outcome caused by signing-policy refusal |
| `infra_fail` | Unscored infrastructure failure, retained in raw totals |

`grade.status` and `correctness_eligible` determine whether a record is scored. `agent_exit_status` explains how generation ended; `Submitted`, `LimitsExceeded` and `TimeExceeded` are not correctness labels. The independent grade determines success.

`failure_category` and `failure_stage` separate provider/adapter failures, verifier failures and signing-policy issues. Null means not applicable or not reported; it does not mean a hidden error was observed.

## Usage And Timing

| Field | Meaning |
|---|---|
| `usage.prompt_tokens` | Provider-reported input tokens |
| `usage.completion_tokens` | Provider-reported output tokens |
| `usage.total_tokens` | Recorded total, checked against input plus output when complete |
| `usage.token_usage_status` | Whether usage is complete or incomplete |
| `usage.model_calls` | Model-call count, not MCP-call count |
| `usage.provider_attempts` | Requests including recorded provider retries |
| `usage.provider_retry_count` | Retry count inside this attempt |
| `usage.provider_response_model_counts` | Recorded returned model labels |
| `usage.provider_reported_cost_usd` | Null in this release; actual cost unavailable |
| `timings.agent_seconds` | Measured agent runtime, including unsuccessful effort |
| `timings.grading_seconds` | Verifier duration where measured |
| Other timing fields | Setup, preflight and reservation duration where recorded |

CSV `input_tokens` maps to `usage.prompt_tokens`, and `output_tokens` maps to `usage.completion_tokens`. `population` is either `mixed_benchmark` or `historical_only`. CSV `family` is a display grouping, not a claim of identical model weights. `mcp_calls` is blank because the result schema does not record it. Blank costs are unavailable, not zero dollars.

Historical records can have missing measurements. Incomplete usage remains available as raw evidence but never fills the token denominator. Pairwise token exclusion requires complete accounting on both sides. Counts and pass denominators are included in machine-readable metrics even where the main report omits them for readability.

## Scope Of Public Evidence

The package contains public metadata and result documents. It does not contain private signing keys, API credentials, private verifier material generated during execution, full private agent transcripts, runtime workspaces or the frozen container layers themselves. Public task definitions and already-public frozen verification inputs are supplied in the suite snapshot. Recorded evidence hashes establish bindings to archived public documents; missing private execution artifacts cannot be reconstructed from them.

The frozen-input archive contains task/profile configuration as it existed during the campaign. Treat it as reference material. It does not authorize paid API calls or TestNet activity. No service starts automatically when the offline analysis runs.
