# Native execution verification

Recorded 2026-12-17. Native AMD64 suite `7.0.0` completed task qualification and is frozen. The
[release record](../releases/ckb-core-amd64-7.0.0) reconstructs the full registry from the existing
`6.0.0` source without publishing private solutions. All 25 task directory hashes are unchanged.

The new freeze is `bc4e3d432b9910e679ef918cb1697183bd544393dc999f87bd77a76a60731a28`.
Its source freeze remains `1bce0c5ff019997a8227c931360f019b32173f67404897f8559cafed659fd0a7`.
The historical ARM64 release was preserved. New runs on this host select `suites/ckb-core-amd64`.

## Qualification

The replacement bundle contains 53 candidates: 26 correct candidates and 27 semantic mutants.
Three complete rounds under the retained production role images produced 78 correct passes and
81 assertion-backed mutant rejections. A build or infrastructure failure cannot count as a mutant
rejection. Source and candidate bytes were checked for drift before freezing the release.

Nine project tasks have Python standard-library reference implementations and distinct alternatives
using pinned Node SDK codecs and cryptography or separate accounting and selection algorithms.
The grouped-cell and JavaScript tasks have correct references, distinct alternatives and semantic
mutants. Four platform-independent RISC-V references and thirteen mutants were reused from the
public v2 suite; its always-success artifact supplies a further hashlock acceptance mutant.

The private bundle digest is `5bdeea1f98a9afa6c4ee83856e9f9c257a7f613bb77ab8ed4a5aebb6d21b7fc9`.
It remains under the operator checkout's ignored `.private/` directory, outside released tasks and
agent workspaces. Docker's build-context allowlist also excludes it. Qualification made no model
API requests or TestNet transfers. This evidence validates the executed grader gate; it is not a
model score or a claim that external scientific review has finished.

## Host and images

The supplied host is Ubuntu 26.04.1 in LXC, with two available x86-64 CPUs and 16 GiB RAM. Docker
29.1.3 uses overlayfs storage and cgroup v2. The host harness has pinned Python 3.12.8.

Both role images passed their real non-root toolchain checks. The complete production topology
gate passed all 17 checks, including local DevNet preparation, direct RPC, exact toolchain versions,
the offline SDK import and blocked direct agent egress. Disposable gate resources were cleaned.

The qualified role images are:

- Agent: `sha256:28767b57e8289294354631ea12706dcc9e9db18cf792fc1e43440c8dc9c69062`
- Verifier: `sha256:7a459c80a7aa8aeedbe5013133eb70a12db7624e798ec861b764a4848f64dfe7`

The agent imports the offline SDK from a fresh workspace. Toolchain checks cover Rust 1.95.0,
Node 22.14.0, CCC 1.12.5 and the RISC-V contract target. The verifier image contains the offline
build artifacts for all ten current Rust-backed verifiers. The canonical image export was verified
against the new suite freeze; operator records retain its manifest and exact artifact checksums.

## Provider and harness checks

Provider, release preparation, record materialization and persistent-job checks pass locally.
Materialization refuses tampered documents, a mismatched source identity and existing output,
and reproduced the exact qualified freeze on a second machine.

The supplied Omni gateway passed three bounded model-qualification probes each for its
`claude-sonnet-5-5`, `claude-opus-5-5` and `claude-haiku-5-5` aliases. Profiles explicitly omit the
unsupported response-storage field and identify the gateway's moving aliases; they do not assert
an independently attested underlying model identity. No scored model campaign has been recorded
by this preparation work.

## Unattended execution

The full qualification ran under the server's system manager and completed with exit status zero.
Job submission now returns without waiting for a long oneshot operation to finish, avoiding a false
30-second submission timeout. Image export submission returned in 0.08 seconds and continued under
a separate managed job. Requests, logs and terminal status remain in private operator records.

These jobs survive SSH disconnection. The server must remain powered on. Transient jobs do not
automatically restart after a server reboot; retained campaign records support an explicit resume.
