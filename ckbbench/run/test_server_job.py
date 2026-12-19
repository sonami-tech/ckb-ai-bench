import json
from pathlib import Path
import subprocess

import pytest

from ckbbench.run.server_job import ServerJobError, job_logs, job_status, start_job, unit_name


@pytest.fixture
def checkout(tmp_path):
    (tmp_path / "bench").write_text("entrypoint fixture")
    return tmp_path


def test_job_is_owned_by_systemd_and_never_automatically_retried(checkout):
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        if "--no-block" not in command:
            raise subprocess.TimeoutExpired(command, 30)
        return subprocess.CompletedProcess(command, 0, "", "")

    record = start_job(checkout, "inventory", ["campaign", "tasks", "--suite", "suites/ckb-core-v3"], run=run)
    command = calls[0]
    assert command[:4] == ["sudo", "-n", "systemd-run", "--quiet"]
    assert "--property=Restart=no" in command
    assert "--property=RemainAfterExit=yes" in command
    assert "--property=TimeoutStartSec=infinity" in command
    assert "--property=StandardOutput=append:" + str(record / "output.log") in command
    assert command[command.index("--") + 1:] == [str(checkout / "bench"), "campaign", "tasks", "--suite", "suites/ckb-core-v3"]
    assert json.loads((record / "request.json").read_text())["automatic_restart"] is False
    assert record.stat().st_mode & 0o777 == 0o700
    assert (record / "output.log").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("name", ["../other", "--unit=other", "unsafe;echo", "", "a" * 49, "Upper"])
def test_job_names_cannot_escape_the_unit_or_record_directory(name):
    with pytest.raises(ServerJobError):
        unit_name(name)


def test_jobs_cannot_launch_an_arbitrary_shell(checkout):
    with pytest.raises(ServerJobError, match="supported"):
        start_job(checkout, "invalid", ["sh", "-c", "false"])
    assert not (checkout / "benchmark-output").exists()


def test_reusing_a_job_name_preserves_its_records(checkout):
    run = lambda command, **_: subprocess.CompletedProcess(command, 0)
    record = start_job(checkout, "once", ["models"], run=run)
    (record / "output.log").write_text("keep this log")
    with pytest.raises(ServerJobError, match="already has records"):
        start_job(checkout, "once", ["models"], run=run)
    assert (record / "output.log").read_text() == "keep this log"


def test_failed_submission_retains_request_without_retry(checkout):
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 1)

    with pytest.raises(ServerJobError, match="retained"):
        start_job(checkout, "failure", ["models"], run=run)
    assert len(calls) == 1
    assert (checkout / "benchmark-output/server-jobs/failure/request.json").is_file()


def test_job_status_and_bounded_logs(checkout):
    record = start_job(checkout, "logs", ["models"], run=lambda command, **_: subprocess.CompletedProcess(command, 0))
    (record / "output.log").write_text("first\nsecond\nthird\n")
    assert job_logs(checkout, "logs", 2) == "second\nthird\n"
    assert job_status("logs", run=lambda command, **_: subprocess.CompletedProcess(command, 0, "Result=success\nExecMainStatus=0\n")) == "Result=success\nExecMainStatus=0"
