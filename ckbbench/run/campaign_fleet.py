from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import time
from decimal import Decimal
from pathlib import Path

from ckbbench.run.campaign_start import start_campaign
from ckbbench.run.daily_budget import BudgetUnavailable, dollars, read_allowance


def save_state(path: Path, state: dict) -> None:
    temporary = path.with_suffix(".pending")
    with temporary.open("w", encoding="utf-8") as stream:
        os.chmod(temporary, 0o600)
        json.dump(state, stream, sort_keys=True, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def run_fleet(plan: dict, state_path: Path, *, start=start_campaign, meter=read_allowance,
              wait=time.sleep) -> dict:
    fingerprint = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    ceiling = dollars(plan["daily_ceiling_usd"])
    reserve = dollars(plan["reserve_usd"])
    if not Decimal(0) < reserve < ceiling <= Decimal(250):
        raise ValueError("daily ceiling must be between zero and 250 dollars, with reserve below it")
    entries = plan["models"]
    if not entries or len({entry["profile"] for entry in entries}) != len(entries):
        raise ValueError("model profiles must be nonempty and unique")
    state = json.loads(state_path.read_text()) if state_path.exists() else {
        "plan_sha256": fingerprint, "status": "ready", "cursor": 0,
        "campaigns": {}, "complete": [], "largest_batch_usd": "0",
    }
    if state["plan_sha256"] != fingerprint:
        raise ValueError("fleet plan differs from its retained checkpoint")
    if state["status"] == "operator_required":
        return state
    for entry in entries:
        credential = json.loads(Path(entry["credential_file"]).read_text())
        from ckbbench.run.model_profile import load_run_profile

        profile = load_run_profile(entry["profile"])
        if credential["api_base"].rstrip("/") != profile.api_base.rstrip("/"):
            raise ValueError("credential and frozen model provider differ")
    while len(state["complete"]) < len(entries):
        index = state["cursor"] % len(entries)
        entry = entries[index]
        name = entry["profile"]
        if name in state["complete"]:
            state["cursor"] = (index + 1) % len(entries)
            continue
        credential = json.loads(Path(entry["credential_file"]).read_text())
        billing = json.loads(Path(entry.get("billing_credential_file", entry["credential_file"])).read_text())
        allowance = None
        try:
            allowance = meter(billing["api_base"], billing["api_key"], ceiling)
        except BudgetUnavailable:
            state["status"] = "meter_wait"
        required = max(reserve, min(ceiling - Decimal(5),
                                   dollars(state["largest_batch_usd"]) * 2 + Decimal(5)))
        if allowance is None or allowance.remaining < required:
            if allowance is not None:
                state.update(status="quota_wait", remaining_usd=str(allowance.remaining))
            save_state(state_path, state)
            wait(300)
            continue
        state.update(status="running", remaining_usd=str(allowance.remaining))
        save_state(state_path, state)

        def checkpoint(manifest, path):
            state["campaigns"][name] = manifest.campaign_id
            save_state(state_path, state)

        def budget_ready():
            try:
                latest = meter(billing["api_base"], billing["api_key"], ceiling)
                state["remaining_usd"] = str(latest.remaining)
                state["status"] = "running" if latest.remaining >= required else "quota_wait"
            except BudgetUnavailable:
                state["status"] = "meter_wait"
            save_state(state_path, state)
            return state["status"] == "running"

        campaign_id = state["campaigns"].get(name)
        previous_key = os.environ.get("CKBBENCH_LLM_API_KEY")
        previous_docker = os.environ.get("CKBBENCH_DOCKER")
        os.environ["CKBBENCH_LLM_API_KEY"] = credential["api_key"]
        os.environ["CKBBENCH_DOCKER"] = "1"
        try:
            result = start(
                profile_selection=name, campaign_id=campaign_id,
                trials_per_task=plan["trials_per_task"],
                task_ids=() if campaign_id else tuple(plan["task_ids"]),
                repository_root=plan["repository_root"], suite=plan["suite"],
                model_qualification=entry["qualification"], authorized_by_user=True,
                max_pairs=1, before_pair=budget_ready, on_manifest_ready=checkpoint,
            )
        except Exception as error:
            state.update(status="operator_required", reason="campaign_start_failed",
                         startup_exception_type=type(error).__name__)
            save_state(state_path, state)
            return state
        finally:
            for key, previous in (("CKBBENCH_LLM_API_KEY", previous_key),
                                  ("CKBBENCH_DOCKER", previous_docker)):
                if previous is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = previous
        if any(row.result.outcome == "infra_fail" or row.receipts[-1].status != "complete"
               for row in result.envelopes):
            state.update(status="operator_required", reason="infrastructure_failure")
            save_state(state_path, state)
            return state
        if not result.envelopes and not result.complete:
            wait(300)
            continue
        try:
            after = meter(billing["api_base"], billing["api_key"], ceiling)
            spent = max(Decimal(0), after.key_total - allowance.key_total)
            state["largest_batch_usd"] = str(max(dollars(state["largest_batch_usd"]), spent))
            state["remaining_usd"] = str(after.remaining)
        except BudgetUnavailable:
            pass
        if result.complete:
            state["complete"].append(name)
        state["cursor"] = (index + 1) % len(entries)
        state["status"] = "ready"
        save_state(state_path, state)
    state["status"] = "complete"
    save_state(state_path, state)
    return state


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--authorized-by-user", action="store_true")
    args = parser.parse_args()
    if not args.authorized_by_user:
        parser.error("live fleet execution requires user authorization")
    args.state.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with args.state.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = run_fleet(json.loads(args.plan.read_text()), args.state)
    print(json.dumps({"status": state["status"], "completed_models": len(state["complete"])}))
    return 0 if state["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
