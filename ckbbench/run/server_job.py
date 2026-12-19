from __future__ import annotations

import argparse
from collections import deque
import json
import os
from pathlib import Path
import re
import subprocess
import sys


ALLOWED_COMMANDS = frozenset({"campaign", "qualify", "test", "release", "images", "status", "models"})


class ServerJobError(ValueError):
    pass


def unit_name(name: str) -> str:
    if not isinstance(name, str) or re.fullmatch(r"[a-z0-9][a-z0-9-]{0,47}", name) is None:
        raise ServerJobError("job name must contain 1 to 48 lowercase letters, digits or hyphens")
    return f"ckbbench-{name}.service"


def start_job(root: Path, name: str, arguments: list[str], *, run=subprocess.run) -> Path:
    unit = unit_name(name)
    if not arguments or arguments[0] not in ALLOWED_COMMANDS:
        raise ServerJobError("job must invoke a supported bench command")
    root = root.resolve(strict=True)
    if not (root / "bench").is_file():
        raise ServerJobError("benchmark checkout is missing its operator entrypoint")
    directory = root / "benchmark-output" / "server-jobs" / name
    directory.parent.mkdir(parents=True, exist_ok=True)
    try:
        directory.mkdir(mode=0o700)
    except FileExistsError:
        raise ServerJobError("job name already has records; choose a new name") from None
    log = directory / "output.log"
    log.touch(mode=0o600)
    receipt = {"unit": unit, "arguments": arguments, "working_directory": str(root), "automatic_restart": False}
    (directory / "request.json").write_text(json.dumps(receipt, indent=2) + "\n")
    (directory / "request.json").chmod(0o600)
    command = [
        "sudo", "-n", "systemd-run", "--quiet", "--no-block", f"--unit={unit}",
        f"--uid={os.getuid()}", f"--gid={os.getgid()}",
        f"--working-directory={root}", "--property=Type=oneshot",
        "--property=RemainAfterExit=yes", "--property=Restart=no",
        "--property=TimeoutStartSec=infinity", "--property=SupplementaryGroups=docker",
        f"--property=StandardOutput=append:{log}", f"--property=StandardError=append:{log}",
        "--", str(root / "bench"), *arguments,
    ]
    try:
        result = run(command, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        raise ServerJobError(f"could not submit server job ({type(error).__name__}); records retained") from None
    if result.returncode:
        raise ServerJobError("systemd refused the job; request and log records were retained")
    return directory


def job_status(name: str, *, run=subprocess.run) -> str:
    result = run(["systemctl", "show", unit_name(name), "--property=LoadState,ActiveState,SubState,Result,ExecMainStatus"], capture_output=True, text=True, timeout=30, check=False)
    if result.returncode:
        raise ServerJobError("could not read server job status")
    return result.stdout.strip()


def job_logs(root: Path, name: str, lines: int = 100) -> str:
    unit_name(name)
    if type(lines) is not int or not 1 <= lines <= 1000:
        raise ServerJobError("log line count must be between 1 and 1000")
    path = root / "benchmark-output" / "server-jobs" / name / "output.log"
    with path.open() as source:
        return "".join(deque(source, maxlen=lines))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ckbbench server-job")
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start")
    start.add_argument("name")
    start.add_argument("arguments", nargs=argparse.REMAINDER)
    status = commands.add_parser("status")
    status.add_argument("name")
    logs = commands.add_parser("logs")
    logs.add_argument("name")
    logs.add_argument("--lines", type=int, default=100)
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[2]
    try:
        if sys.platform != "linux":
            raise ServerJobError("server jobs must be managed on the Linux execution host")
        if args.command == "start":
            arguments = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
            print(start_job(root, args.name, arguments))
        elif args.command == "status":
            print(job_status(args.name))
        else:
            print(job_logs(root, args.name, args.lines), end="")
    except (ServerJobError, OSError, subprocess.SubprocessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
