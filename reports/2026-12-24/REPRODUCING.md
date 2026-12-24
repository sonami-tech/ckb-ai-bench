# Reproducing The Report

## Offline Arithmetic And Evidence Checks

The analysis uses only Python's standard library and the files in this directory. It makes no network requests, consumes no provider allowance, and starts no containers.

From the repository root:

```sh
python3 reports/2026-12-24/analyze.py --check
```

This recomputes every metric, checks pair identities and token invariants, validates the archived intent/manifest/preflight bindings for all 1,767 results, checks retry predecessors, and compares regenerated metrics and file hashes against the published outputs. Any mismatch fails the command.

To regenerate CSV/JSON exports locally:

```sh
python3 reports/2026-12-24/analyze.py
python3 reports/2026-12-24/analyze.py --check
```

To inspect one population without installing the harness:

```sh
python3 -c 'import gzip,json; from pathlib import Path; p=Path("reports/2026-12-24/data/selected-attempts.json.gz"); rows=json.loads(gzip.decompress(p.read_bytes())); print(len(rows))'
```

The expected main record count is 1,015. The expected archive count is 1,767. The main population contains 1,013 scored records, 505 complete scored B/C pairs and 474 pairs with complete token usage on both sides. The main outcomes are 544 passes, 449 agent failures, 20 policy violations and two infrastructure failures.

## Figures

Figures are generated with Matplotlib 3.10.8. Install it in an isolated environment, then run:

```sh
python3 -m venv /tmp/ckb-report-plots
/tmp/ckb-report-plots/bin/pip install matplotlib==3.10.8
/tmp/ckb-report-plots/bin/python reports/2026-12-24/plot.py
```

The script writes PNG and SVG charts from `data/metrics.json`. The numerical analysis is independent of plotting dependencies. Font/raster-library differences can affect rendered figure bytes while leaving the metric inputs unchanged.

## Reconstructing The Frozen Source

The main source revision recorded in campaign identities is `f196bd7329053bf83bd854746d5b5151a2e8f91b`. Signing and publishing the later budget-fix commit changed its Git object identity without changing the historical execution. The bundle preserves the original source object relative to parent `91140bdc057d8d21eb1d89f726df2327918fa364`, which is in upstream history.

From a repository containing that parent:

```sh
git bundle verify reports/2026-12-24/provenance/frozen-source.bundle
git fetch reports/2026-12-24/provenance/frozen-source.bundle fix/owner-daily-ceiling
git worktree add --detach /tmp/ckb-frozen-source FETCH_HEAD
```

This makes a separate checkout. It does not change the report branch. Exact model profiles and the native suite are additional frozen files under `provenance/frozen-inputs.tar.gz`; inspect that archive before placing its files into a separate live-run workspace. Selected records include full source, task, model, image and suite bindings, and historical cohorts may differ from the principal revision.

## Re-Execution Is A New Experiment

Reproducing the arithmetic is not re-executing the agents. A fresh campaign needs the pinned AMD64 container images, host/runtime prerequisites, compatible provider and documentation services, private API access, fresh constrained signer leases for TestNet tasks, and explicit authorization for spend. Image digests are recorded in the frozen suite and every result; image layers and provider accounts are not distributed with this report.

Follow the repository's harness and signer-pool documentation for the frozen source. Do not use current defaults as a substitute for the archived task/model bindings. Never overwrite historical campaigns, reuse private signer state across workers, reconstruct missing historical grades, or mix a fresh run into this version's dataset. Record a fresh campaign separately and compare its source, budgets, task hashes and treatment bindings before deciding which metrics are comparable.

Provider aliases, upstream routing, service availability and caches can change. A successful future execution would be a new observation, not a guarantee of identical outputs. This release supports review of the retained evidence and independent reproduction of the published analysis; it does not claim bit-for-bit reproducibility of nondeterministic remote models.
