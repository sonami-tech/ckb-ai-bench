# Native suite releases

`ckb-core-amd64-7.0.0` is the qualified native AMD64 derivative of suite `6.0.0`. It supersedes the
historical ARM64 execution release for new runs on the supplied AMD64 host. All 25 task directories
are unchanged; the new freeze binds native role images and a replacement qualification bundle.

The record contains the manifest, freeze and qualification receipt. Its three complete rounds
produced 78 correct-candidate passes and 81 semantic-mutant rejections across 53 candidates. Private
solutions are excluded from Git, image build contexts and released registries. This is task-grader
qualification, not a model benchmark score or external scientific review.

Reconstruct the complete registry from a trusted signed checkout:

```sh
./bench release materialize \
  --record releases/ckb-core-amd64-7.0.0 \
  --source suites/ckb-core-v3 \
  --output suites/ckb-core-amd64
```

Use `--suite suites/ckb-core-amd64` for subsequent campaigns. Exact images must be imported from the
operator's exported image bundle and verified against that freeze. Rebuilding Dockerfiles does not
reproduce a frozen image identity automatically. The previous suite remains available for its
original artifacts and records.
