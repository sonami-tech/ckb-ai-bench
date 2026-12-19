import hashlib
import json
from pathlib import Path

import pytest

from ckbbench.run.suite_release import SuiteReleaseError, load_suite_release
from scripts import prepare_native_release as native


@pytest.fixture
def preparation(tmp_path, monkeypatch):
    candidates = tmp_path / "private"
    candidates.mkdir()
    (candidates / "candidate.txt").write_text("private fixture")
    calls = []
    monkeypatch.setattr(native, "inspect_daemon_platform", lambda **_: ("linux", "amd64"))
    monkeypatch.setattr(native, "_inspect_image", lambda image, **_: calls.append(image))

    def qualify(suite, root, **kwargs):
        assert root == candidates
        assert kwargs["repetitions"] == 3
        assert not (suite / "suite.freeze.json").exists()
        manifest = json.loads((suite / "manifest.json").read_text())
        assert manifest["image_platform"] == "linux/amd64"
        assert manifest["qualification_bundle_sha256"] == native.qualification_bundle_sha256(candidates)
        return 30, 60, 30

    monkeypatch.setattr(native, "validate_suite_candidates", qualify)
    options = dict(source=Path("suites/ckb-core-v3"), output=tmp_path / "new-release", version="7.0.0", platform="linux/amd64", agent_image="sha256:" + "1" * 64, verifier_image="sha256:" + "2" * 64, candidate_root=candidates, scratch_root=tmp_path / "scratch")
    return options, calls


def test_prepare_freezes_only_after_repeated_qualification(preparation):
    options, calls = preparation
    before = load_suite_release(options["source"]).freeze_sha256
    output = native.prepare_release(**options)
    release = load_suite_release(output)
    assert release.suite.suite_semver == "7.0.0"
    assert release.suite.pins.resolved_image_platform == ("linux", "amd64")
    assert len(release.suite.tasks) == 25
    assert [image.role for image in calls] == ["agent", "verifier"]
    receipt = (output / "qualification.receipt.json").read_bytes()
    assert release.suite.pins.extra["qualification_evidence_sha256"] == hashlib.sha256(receipt).hexdigest()
    assert json.loads(receipt)["repetitions"] == 3
    assert load_suite_release(options["source"]).freeze_sha256 == before
    assert not list(output.rglob("candidate.txt"))


@pytest.mark.parametrize("version", ["6.0.0", "5.9.9", "v7.0.0", "7.0", "07.0.0"])
def test_prepare_refuses_reused_or_invalid_version(preparation, version):
    options, calls = preparation
    with pytest.raises(native.NativeReleaseError, match="version"):
        native.prepare_release(**{**options, "version": version})
    assert not options["output"].exists()
    assert not calls


def test_prepare_preserves_existing_output(preparation):
    options, _ = preparation
    options["output"].mkdir()
    marker = options["output"] / "keep"
    marker.write_text("preserve")
    with pytest.raises(native.NativeReleaseError, match="fresh"):
        native.prepare_release(**options)
    assert marker.read_text() == "preserve"


def test_qualification_failure_does_not_publish_release(preparation, monkeypatch):
    options, _ = preparation

    def fail(*args, **kwargs):
        raise native.CandidateValidationError("reference did not pass")

    monkeypatch.setattr(native, "validate_suite_candidates", fail)
    with pytest.raises(native.CandidateValidationError, match="reference"):
        native.prepare_release(**options)
    assert not options["output"].exists()
    assert not list(options["output"].parent.glob(".native-release-*"))


def test_missing_private_bundle_does_not_start_docker(preparation):
    options, calls = preparation
    with pytest.raises(native.CandidateValidationError, match="regular directory"):
        native.prepare_release(**{**options, "candidate_root": options["candidate_root"] / "missing"})
    assert not calls
    assert not options["output"].exists()


def test_bundle_mutation_does_not_publish_release(preparation, monkeypatch):
    options, _ = preparation

    def mutate(*args, **kwargs):
        (options["candidate_root"] / "candidate.txt").write_text("changed")
        return 30, 60, 30

    monkeypatch.setattr(native, "validate_suite_candidates", mutate)
    with pytest.raises(native.NativeReleaseError, match="bundle changed"):
        native.prepare_release(**options)
    assert not options["output"].exists()


def test_native_release_refuses_emulated_platform(preparation, monkeypatch):
    options, calls = preparation
    monkeypatch.setattr(native, "inspect_daemon_platform", lambda **_: ("linux", "arm64"))
    with pytest.raises(native.NativeReleaseError, match="daemon platform"):
        native.prepare_release(**options)
    assert not calls
    assert not options["output"].exists()


def test_release_loader_refuses_missing_or_tampered_receipt(preparation):
    options, _ = preparation
    output = native.prepare_release(**options)
    path = output / "qualification.receipt.json"
    original = path.read_bytes()
    path.write_bytes(original + b" ")
    with pytest.raises(SuiteReleaseError, match="pinned digest"):
        load_suite_release(output)
    path.unlink()
    with pytest.raises(SuiteReleaseError, match="qualification evidence"):
        load_suite_release(output)


@pytest.mark.parametrize("patch", [{"image_platform": "linux/arm64"}, {"candidate_count": 0}, {"repetitions": 1}, {"correct_passes": 59}])
def test_rehashed_receipt_still_must_match_release_and_complete_outcomes(preparation, patch):
    options, _ = preparation
    output = native.prepare_release(**options)
    path = output / "qualification.receipt.json"
    receipt = json.loads(path.read_bytes())
    receipt.update(patch)
    payload = native.canonical_json_bytes(receipt)
    path.write_bytes(payload)
    manifest_path = output / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    manifest["qualification_evidence_sha256"] = hashlib.sha256(payload).hexdigest()
    manifest_path.write_text(json.dumps(manifest))
    native.write_freeze(native.freeze(native.load_suite(output), output), output)
    with pytest.raises(SuiteReleaseError, match="qualification evidence"):
        load_suite_release(output)


@pytest.mark.parametrize("patch", [
    {"platform": "linux/x86_64"},
    {"platform": "windows/amd64"},
    {"agent_image": "ckbbench-agent:latest"},
    {"agent_image": "sha256:" + "0" * 64},
    {"verifier_image": "sha256:" + "1" * 64},
])
def test_prepare_refuses_mutable_or_inconsistent_image_identity(preparation, patch):
    options, calls = preparation
    with pytest.raises(native.NativeReleaseError):
        native.prepare_release(**{**options, **patch})
    assert not calls
    assert not options["output"].exists()


@pytest.fixture
def derivative_record(preparation, tmp_path):
    import shutil

    options, _ = preparation
    release = native.prepare_release(**options)
    record = tmp_path / "release-record"
    record.mkdir()
    for name in ("manifest.json", "suite.freeze.json", "qualification.receipt.json"):
        shutil.copyfile(release / name, record / name)
    return record, options["source"], tmp_path / "materialized"


def test_materialize_reproduces_the_qualified_freeze_without_private_candidates(derivative_record):
    record, source, output = derivative_record
    result = native.materialize_release(record, source, output)
    release = load_suite_release(result)
    assert release.suite.suite_semver == "7.0.0"
    assert len(release.suite.tasks) == 25
    assert (output / "suite.freeze.json").read_bytes() == (record / "suite.freeze.json").read_bytes()
    assert not list(output.rglob("candidate.txt"))


@pytest.mark.parametrize("field,value", [("source_freeze_sha256", "a" * 64), ("source_suite_semver", "5.0.0")])
def test_materialize_refuses_a_record_for_another_source(derivative_record, field, value):
    record, source, output = derivative_record
    path = record / "qualification.receipt.json"
    data = json.loads(path.read_text())
    data[field] = value
    path.write_text(json.dumps(data))
    with pytest.raises(native.NativeReleaseError, match="source freeze"):
        native.materialize_release(record, source, output)
    assert not output.exists()


@pytest.mark.parametrize("name", ["manifest.json", "suite.freeze.json", "qualification.receipt.json"])
def test_materialize_rejects_tampered_records_without_leaving_output(derivative_record, name):
    record, source, output = derivative_record
    (record / name).write_text("{}")
    with pytest.raises((native.NativeReleaseError, SuiteReleaseError, ValueError)):
        native.materialize_release(record, source, output)
    assert not output.exists()


def test_materialize_rejects_private_extras_and_symlinked_records(derivative_record):
    record, source, output = derivative_record
    extra = record / "answer.txt"
    extra.write_text("private input")
    with pytest.raises(native.NativeReleaseError, match="exactly"):
        native.materialize_release(record, source, output)
    extra.unlink()
    path = record / "manifest.json"
    contents = path.read_bytes()
    path.unlink()
    extra.write_bytes(contents)
    path.symlink_to(extra)
    with pytest.raises(native.NativeReleaseError):
        native.materialize_release(record, source, output)
    assert not output.exists()


def test_materialize_preserves_an_existing_output(derivative_record):
    record, source, output = derivative_record
    output.mkdir()
    marker = output / "keep"
    marker.write_text("existing release")
    with pytest.raises(native.NativeReleaseError, match="fresh"):
        native.materialize_release(record, source, output)
    assert marker.read_text() == "existing release"
