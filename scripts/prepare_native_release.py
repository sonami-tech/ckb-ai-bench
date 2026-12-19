from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from ckbbench.run.image_bundle import FrozenImage, ImageBundleError, _inspect_image, inspect_daemon_platform
from ckbbench.run.suite_release import SuiteReleaseError, load_suite_release
from ckbbench.run.task_attempt import canonical_json_bytes
from ckbbench.suite.freeze import freeze, write_freeze
from ckbbench.suite.model import SUPPORTED_IMAGE_PLATFORMS
from ckbbench.suite.registry import load_suite
from scripts.validate_suite_candidates import (
    CandidateValidationError,
    assert_release_contains_no_candidates,
    external_directory,
    qualification_bundle_sha256,
    validate_suite_candidates,
)


class NativeReleaseError(ValueError):
    pass


def _version(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", value) is None or len(value) > 32:
        raise NativeReleaseError("release version must be a numeric semantic version")
    return tuple(int(part) for part in value.split("."))


def prepare_release(
    source: Path,
    output: Path,
    *,
    version: str,
    platform: str,
    agent_image: str,
    verifier_image: str,
    candidate_root: Path,
    scratch_root: Path,
    run=subprocess.run,
) -> Path:
    original = load_suite_release(source)
    assert_release_contains_no_candidates(source)
    if _version(version) <= _version(original.suite.suite_semver):
        raise NativeReleaseError("new release version must exceed the source release")
    if not isinstance(platform, str) or platform not in SUPPORTED_IMAGE_PLATFORMS:
        raise NativeReleaseError("release platform must be linux/arm64 or linux/amd64")
    if any(not isinstance(image, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", image) is None or image == "sha256:" + "0" * 64 for image in (agent_image, verifier_image)):
        raise NativeReleaseError("release requires exact nonzero image IDs")
    if agent_image == verifier_image:
        raise NativeReleaseError("role image IDs must differ")
    if output.exists() or output.is_symlink():
        raise NativeReleaseError("release output must be a fresh directory")
    destination = output.parent.resolve(strict=True) / output.name
    source_root = source.resolve(strict=True)
    if destination == source_root or source_root in destination.parents:
        raise NativeReleaseError("release output must be outside the source release")
    candidates = external_directory(candidate_root, "qualification root")
    scratch = external_directory(scratch_root, "scratch root")
    if candidates == destination or destination in candidates.parents or candidates in destination.parents:
        raise NativeReleaseError("qualification candidates must be outside the release output")
    if scratch == destination or destination in scratch.parents or scratch in destination.parents:
        raise NativeReleaseError("scratch root must be outside the release output")
    bundle_digest = qualification_bundle_sha256(candidates)
    os_name, architecture = platform.split("/")
    if inspect_daemon_platform(run=run) != (os_name, architecture):
        raise NativeReleaseError("Docker daemon platform differs from the native release")
    images = (FrozenImage("agent", agent_image, os_name, architecture), FrozenImage("verifier", verifier_image, os_name, architecture))
    for image in images:
        _inspect_image(image, run=run)
    created = False
    try:
        with tempfile.TemporaryDirectory(prefix=".native-release-", dir=destination.parent) as temporary:
            staging = Path(temporary) / "suite"
            shutil.copytree(source_root, staging)
            (staging / "suite.freeze.json").unlink()
            (staging / "qualification.receipt.json").unlink(missing_ok=True)
            manifest_path = staging / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest.update(suite_semver=version, image_platform=platform, agent_image_digest=agent_image, verifier_image_digest=verifier_image, qualification_bundle_sha256=bundle_digest)
            manifest.pop("qualification_evidence_sha256", None)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
            count, passed, rejected = validate_suite_candidates(staging, candidates, agent_image=agent_image, verifier_image=verifier_image, scratch_root=scratch, repetitions=3)
            if qualification_bundle_sha256(candidates) != bundle_digest:
                raise NativeReleaseError("qualification bundle changed during release preparation")
            if load_suite_release(source).freeze_sha256 != original.freeze_sha256:
                raise NativeReleaseError("source release changed during preparation")
            receipt = {
                "schema_version": "ckbbench-native-release-qualification-v1",
                "suite_semver": version,
                "source_suite_semver": original.suite.suite_semver,
                "source_freeze_sha256": original.freeze_sha256,
                "image_platform": platform,
                "agent_image_digest": agent_image,
                "verifier_image_digest": verifier_image,
                "qualification_bundle_sha256": bundle_digest,
                "repetitions": 3,
                "candidate_count": count,
                "correct_passes": passed,
                "mutants_rejected": rejected,
            }
            receipt_bytes = canonical_json_bytes(receipt)
            (staging / "qualification.receipt.json").write_bytes(receipt_bytes)
            manifest["qualification_evidence_sha256"] = hashlib.sha256(receipt_bytes).hexdigest()
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
            write_freeze(freeze(load_suite(staging), staging), staging)
            load_suite_release(staging)
            destination.mkdir()
            created = True
            shutil.copytree(staging, destination, dirs_exist_ok=True)
            load_suite_release(destination)
        return destination
    except BaseException:
        if created:
            shutil.rmtree(destination)
        raise


def materialize_release(record: Path, source: Path, output: Path) -> Path:
    original = load_suite_release(source)
    assert_release_contains_no_candidates(source)
    if record.is_symlink() or not record.is_dir():
        raise NativeReleaseError("release record must be a real directory")
    names = {"manifest.json", "suite.freeze.json", "qualification.receipt.json"}
    if {path.name for path in record.iterdir()} != names:
        raise NativeReleaseError("release record must contain exactly the three release documents")
    for name in names:
        path = record / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1 << 20:
            raise NativeReleaseError("release record documents must be bounded regular files")
    receipt = json.loads((record / "qualification.receipt.json").read_text())
    if not isinstance(receipt, dict) or receipt.get("source_freeze_sha256") != original.freeze_sha256 or receipt.get("source_suite_semver") != original.suite.suite_semver:
        raise NativeReleaseError("release record does not match the source freeze or version")
    if output.exists() or output.is_symlink():
        raise NativeReleaseError("release output must be a fresh directory")
    destination = output.parent.resolve(strict=True) / output.name
    for protected in (source.resolve(strict=True), record.resolve(strict=True)):
        if destination == protected or protected in destination.parents or destination in protected.parents:
            raise NativeReleaseError("release output must not overlap its inputs")
    created = False
    try:
        with tempfile.TemporaryDirectory(prefix=".native-materialize-", dir=destination.parent) as raw:
            staging = Path(raw) / "suite"
            staging.mkdir()
            for task in original.suite.tasks:
                shutil.copytree(source / task.id, staging / task.id)
            for name in names:
                shutil.copyfile(record / name, staging / name)
            materialized = load_suite_release(staging)
            if _version(materialized.suite.suite_semver) <= _version(original.suite.suite_semver):
                raise NativeReleaseError("materialized release must supersede its source version")
            if [task.id for task in materialized.suite.tasks] != [task.id for task in original.suite.tasks]:
                raise NativeReleaseError("materialized release must preserve the source tasks")
            destination.mkdir()
            created = True
            shutil.copytree(staging, destination, dirs_exist_ok=True)
            load_suite_release(destination)
    except BaseException:
        if created:
            shutil.rmtree(destination)
        raise
    return destination


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ckbbench release")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare")
    for option in ("source", "output", "version", "platform", "agent-image", "verifier-image", "candidate-root", "scratch-root"):
        prepare.add_argument("--" + option, required=True)
    materialize = commands.add_parser("materialize")
    for option in ("record", "source", "output"):
        materialize.add_argument("--" + option, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "materialize":
            result = materialize_release(Path(args.record), Path(args.source), Path(args.output))
        else:
            result = prepare_release(Path(args.source), Path(args.output), version=args.version, platform=args.platform, agent_image=args.agent_image, verifier_image=args.verifier_image, candidate_root=Path(args.candidate_root), scratch_root=Path(args.scratch_root))
    except (NativeReleaseError, SuiteReleaseError, ImageBundleError, CandidateValidationError, OSError, ValueError) as error:
        print(f"FAIL: {error}")
        return 1
    print(f"Prepared qualified release: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
