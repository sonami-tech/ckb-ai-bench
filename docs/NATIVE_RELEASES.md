# Native benchmark releases

The image platform is an execution pin. New manifests may declare `image_platform` as
`linux/amd64` or `linux/arm64`. Historical manifests without that field retain ARM64 semantics;
loading them does not change their freeze or image IDs. The platform is included in a new freeze,
so results from different native builds cannot share an execution identity.

Use the Docker daemon's architecture, not the operator laptop's architecture. The release
preparation command normalizes Docker's `x86_64` and `aarch64` names and refuses a different
requested platform. Both role images must have exact, distinct image IDs, matching platform and
role labels. Exported bundles enforce the same platform as the selected suite.

## Build candidate images

Build from the reviewed source checkout on the intended execution host:

```sh
docker build --platform linux/amd64 -f containers/agent.Dockerfile -t ckbbench-agent:amd64-candidate .
docker build --platform linux/amd64 -f containers/verifier.Dockerfile -t ckbbench-verifier:amd64-candidate .
docker image inspect --format '{{.Id}}' ckbbench-agent:amd64-candidate
docker image inspect --format '{{.Id}}' ckbbench-verifier:amd64-candidate
```

Candidate tags are convenient build outputs, not release pins. Record the exact image IDs printed
by inspection. Keep build logs outside the released suite. A successful image build is not task
qualification or evidence that a model passed the benchmark.

## Qualify and freeze a new release

Obtain or author a separate private qualification bundle containing correct reference solutions,
independently different correct alternates and semantic mutants for the selected tasks. These
solutions must not be included in a released task or an agent workspace. The current public
25-task registry deliberately does not contain that bundle. A checkout-local bundle may live under
`.private/` when that directory is excluded through `.git/info/exclude` and contains no tracked
files. Scratch work may also use an ignored `benchmark-output/` directory. These directories stay
outside the released suite and agent workspaces. A new qualified release can be added alongside
the historical release and selected explicitly for subsequent campaigns.

The output parent must already exist. Use a fresh output directory and a numeric suite version
higher than the source version. Replace the two image-ID placeholders with real inspection output:

```sh
./bench release prepare \
  --source suites/ckb-core-v3 \
  --output suites/ckb-core-amd64 \
  --version 7.0.0 \
  --platform linux/amd64 \
  --agent-image sha256:AGENT_IMAGE_ID \
  --verifier-image sha256:VERIFIER_IMAGE_ID \
  --candidate-root /private/operator/qualification \
  --scratch-root /private/operator/scratch
```

This command verifies the source freeze and role images, hashes the private bundle, and qualifies
all correct and incorrect candidates three times using the existing offline verifier gate. It
writes a qualification receipt, binds that receipt's digest into the new manifest and creates a
canonical freeze only after qualification succeeds. Missing candidates, failed qualification,
source drift or changed candidate bytes leave no published output directory. The source release
and existing output directories are preserved.

The receipt certifies the executed candidate gate. Independent scientific review, production
container-boundary validation and authenticated model qualification remain separate requirements.
No model API requests or TestNet transfers are made by release preparation itself.

## Publish a derivative release record

For a native release whose task files are unchanged, publish its `manifest.json`, `suite.freeze.json`
and `qualification.receipt.json` together in a release-record directory. The private candidates
remain excluded. Reconstruct the full registry from the record and the original frozen source:

```sh
./bench release materialize \
  --record releases/ckb-core-amd64-7.0.0 \
  --source suites/ckb-core-v3 \
  --output suites/ckb-core-amd64
```

Materialization checks the source freeze, qualification receipt, newer version, complete task list
and every task hash before creating output. It makes no network requests and does not rerun
qualification. Use a release record from a trusted signed commit or release artifact. Select the
result with `--suite suites/ckb-core-amd64` for new campaigns; older records remain available.

## Move the exact artifacts

```sh
./bench images export --suite suites/ckb-core-amd64 --output /private/operator/amd64-images
./bench images verify --suite suites/ckb-core-amd64 --bundle /private/operator/amd64-images
```

Preserve this exported bundle alongside its manifest. Rebuilding later can produce different image
IDs, even with the same Dockerfiles. A new build must not replace a frozen release's image pins.

For an LXC execution host, verify Docker's storage driver, internal-network egress boundary and
actual container operations before a campaign. Sudo access alone does not prove those capabilities.

## Run without an attached laptop

Run these commands on the Linux server:

```sh
./bench server-job start task-inventory -- campaign tasks --suite suites/ckb-core-v3
./bench server-job status task-inventory
./bench server-job logs task-inventory --lines 100
```

The system manager owns the process, so it continues after SSH disconnects. Requests and output
logs remain under `benchmark-output/server-jobs/NAME/`, with private permissions. Each job name
is single-use to preserve earlier records. Successful units retain their exit status; failed jobs
are not automatically retried. This avoids blindly restarting a model request or chain workflow.

The same wrapper can launch an explicitly configured campaign or qualification command. Existing
benchmark authorization and configuration checks still apply. Keep credentials in the server's
private runtime configuration, not in job arguments.

The server must remain powered on. A server reboot ends a transient job; inspect its retained
campaign records and use the campaign's resume workflow rather than starting an unrelated retry.
