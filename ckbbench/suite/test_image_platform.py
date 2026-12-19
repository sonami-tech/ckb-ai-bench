from dataclasses import replace
import json
import subprocess
from pathlib import Path

import pytest

from ckbbench.suite.freeze import freeze, freeze_sha256
from ckbbench.suite.model import SuitePins
from ckbbench.suite.registry import RegistryError, load_suite
from ckbbench.suite.test_registry import build_registry
from ckbbench.run.campaign_runtime import CampaignRuntimeError, _verify_image
from ckbbench.run.image_bundle import FrozenImage, ImageBundleError, ImageBundleManifest, _release_images, inspect_daemon_platform
from ckbbench.run.suite_release import SuiteRelease, load_suite_release


@pytest.mark.parametrize("platform", ["linux/arm64", "linux/amd64"])
def test_registry_binds_platform_to_freeze(tmp_path, platform):
    root = build_registry(tmp_path, manifest_overrides={"image_platform": platform})
    suite = load_suite(root)
    assert suite.pins.resolved_image_platform == tuple(platform.split("/"))
    document = freeze(suite, root)
    assert document["pins"]["image_platform"] == platform
    other = replace(suite, pins=replace(suite.pins, image_platform="linux/amd64" if platform.endswith("arm64") else "linux/arm64"))
    assert freeze_sha256(document) != freeze_sha256(freeze(other, root))


@pytest.mark.parametrize("platform", [None, "", "amd64", "linux/x86_64", "windows/amd64", "linux/riscv64", [], {}])
def test_registry_refuses_invalid_explicit_platform(tmp_path, platform):
    root = build_registry(tmp_path, manifest_overrides={"image_platform": platform})
    with pytest.raises(RegistryError, match="image_platform"):
        load_suite(root)


def test_released_arm64_freeze_stays_identical():
    root = Path("suites/ckb-core-v3")
    suite = load_suite(root)
    assert suite.pins.image_platform is None
    assert suite.pins.resolved_image_platform == ("linux", "arm64")
    assert freeze(suite, root) == json.loads((root / "suite.freeze.json").read_text())


@pytest.mark.parametrize("architecture", ["arm64", "amd64"])
def test_image_bundle_and_runtime_use_the_release_platform(tmp_path, monkeypatch, architecture):
    original = load_suite_release(Path("suites/ckb-core-v3"))
    root = original.registry_root
    suite = replace(original.suite, pins=replace(original.suite.pins, image_platform=f"linux/{architecture}"))
    document = freeze(suite, root)
    release = SuiteRelease(root, suite, document, freeze_sha256(document), original.budget_basis)
    monkeypatch.setattr("ckbbench.run.image_bundle.load_suite_release", lambda _: release)
    _, _, images = _release_images(root)
    assert {image.architecture for image in images} == {architecture}
    ImageBundleManifest("a" * 64, suite.suite_semver, freeze_sha256(document), images)
    row = {"Id": images[0].image_id, "Os": "linux", "Architecture": architecture, "Config": {"Labels": {"org.ckbbench.role": "agent", "org.ckbbench.release-family": "independent-task-suite-v1"}}}
    monkeypatch.setattr("ckbbench.run.campaign_runtime._docker_json", lambda *_: [row])
    _verify_image(root, images[0].image_id, role="agent", platform=suite.pins.resolved_image_platform)
    row["Architecture"] = "amd64" if architecture == "arm64" else "arm64"
    with pytest.raises(CampaignRuntimeError, match="platform"):
        _verify_image(root, images[0].image_id, role="agent", platform=suite.pins.resolved_image_platform)


def test_image_bundle_refuses_mixed_role_platforms():
    images = (FrozenImage("agent", "sha256:" + "1" * 64, architecture="amd64"), FrozenImage("verifier", "sha256:" + "2" * 64))
    with pytest.raises(ImageBundleError, match="mixes role platforms"):
        ImageBundleManifest("a" * 64, "7.0.0", "b" * 64, images)


def test_programmatic_pins_refuse_unsupported_platform():
    with pytest.raises(ValueError, match="unsupported"):
        _ = SuitePins(image_platform="linux/riscv64").resolved_image_platform


@pytest.mark.parametrize("observed,expected", [("x86_64", "amd64"), ("amd64", "amd64"), ("aarch64", "arm64"), ("arm64", "arm64")])
def test_daemon_architecture_aliases_are_normalized(observed, expected):
    def run(argv, **kwargs):
        assert argv == ["docker", "info", "--format", "{{json .}}"]
        return subprocess.CompletedProcess(argv, 0, json.dumps({"Architecture": observed, "OSType": "linux"}))
    assert inspect_daemon_platform(run=run) == ("linux", expected)


@pytest.mark.parametrize("output", ["[]", "not json", '{"Architecture":"riscv64","OSType":"linux"}', '{"Architecture":"amd64","OSType":"windows"}'])
def test_daemon_inspection_fails_closed(output):
    with pytest.raises(ImageBundleError, match="platform"):
        inspect_daemon_platform(run=lambda argv, **_: subprocess.CompletedProcess(argv, 0, output))
