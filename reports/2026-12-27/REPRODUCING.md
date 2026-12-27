# Reproduce Version 2

## Arithmetic And Evidence

Python's standard library regenerates the metrics and validates all 3,075 public evidence bindings offline. No model requests, credentials, containers or spend are required.

```sh
python3 reports/2026-12-27/analyze.py --check
python3 -m unittest discover -s reports/2026-12-27 -p 'test_*.py'
```

To regenerate the CSV and JSON exports:

```sh
python3 reports/2026-12-27/analyze.py
python3 reports/2026-12-27/analyze.py --check
```

Expected main records: 2,323. Expected archived records: 3,075. Scored matched pairs: 1,155. Token-complete pairs: 1,081.

The check fails on a duplicate ID, different selected membership, a changed old record, mismatched pair binding, invalid complete token identity, a missing retry predecessor, an intent/manifest/preflight digest mismatch or changed checksums. Table cells are computed from `data/metrics.json`. The first release can still be checked independently with its original analyzer.

## Figures And Report

```sh
python3 -m venv /tmp/ckb-report-plots
/tmp/ckb-report-plots/bin/pip install matplotlib==3.10.8
/tmp/ckb-report-plots/bin/python reports/2026-12-27/plot.py
```

Figures are standalone PNG and SVG exports derived from the same metrics. Figure bytes can vary with font/rendering libraries; the underlying numeric metrics are deterministic. No points are synthesized or imputed.

## Frozen Source And Fresh Runs

The source bundle and frozen inputs preserve the same original execution revision and parent as the first release. Follow the [first release's frozen-source reconstruction instructions](../2026-12-24/REPRODUCING.md#reconstructing-the-frozen-source) using this directory's equivalent provenance files. Verify the bundle before fetching it into a separate worktree.

Re-running remote models is a new experiment. It needs the recorded AMD64 images, compatible runtime/services, fresh funded TestNet signer leases and provider access. Provider behavior and chain/network conditions can change. Use new campaign IDs and keep new evidence separate from the released observations. Offline reproduction verifies retained evidence and arithmetic; it does not promise identical future outputs.
