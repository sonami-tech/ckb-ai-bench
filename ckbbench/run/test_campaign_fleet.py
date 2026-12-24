import json
import os
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ckbbench.run.campaign_fleet import run_fleet
from ckbbench.run.daily_budget import BudgetUnavailable, DailyAllowance


def setup(tmp_path, monkeypatch):
    credential = tmp_path / "credential.json"
    credential.write_text(json.dumps({"api_base": "https://proxy.example/v1", "api_key": "private-canary"}))
    monkeypatch.setattr("ckbbench.run.model_profile.load_run_profile",
                        lambda name: SimpleNamespace(api_base="https://proxy.example/v1"))
    return {"daily_ceiling_usd": 125, "reserve_usd": 15,
            "models": [{"profile": name, "qualification": "record.json", "credential_file": str(credential)}
                       for name in ("one", "two")], "trials_per_task": 3,
            "task_ids": ["task-01-tip"], "repository_root": str(tmp_path), "suite": "suite"}


def test_round_robin_resumes_saved_campaigns_and_waits_across_refill(tmp_path, monkeypatch):
    plan = setup(tmp_path, monkeypatch)
    path = tmp_path / "state.json"
    calls, waits = [], []
    reads = 0

    def meter(*args):
        nonlocal reads
        reads += 1
        if reads == 1:
            raise BudgetUnavailable("unavailable")
        return DailyAllowance(Decimal(4 if reads == 2 else 120), Decimal(1))

    def start(**kwargs):
        name = kwargs["profile_selection"]
        calls.append((name, kwargs["campaign_id"], kwargs["task_ids"]))
        kwargs["on_manifest_ready"](SimpleNamespace(campaign_id="campaign-" + name), None)
        assert json.loads(path.read_text())["campaigns"][name] == "campaign-" + name
        assert kwargs["max_pairs"] == 1
        assert os.environ["CKBBENCH_LLM_API_KEY"] == "private-canary"
        return SimpleNamespace(complete=kwargs["campaign_id"] is not None, envelopes=[
            SimpleNamespace(result=SimpleNamespace(outcome="pass"),
                            receipts=[SimpleNamespace(status="complete")])
        ])

    monkeypatch.setenv("CKBBENCH_LLM_API_KEY", "original")
    state = run_fleet(plan, path, start=start, meter=meter, wait=waits.append)
    assert waits == [300, 300]
    assert calls == [("one", None, ("task-01-tip",)), ("two", None, ("task-01-tip",)),
                     ("one", "campaign-one", ()), ("two", "campaign-two", ())]
    assert state["status"] == "complete"
    assert "private-canary" not in path.read_text()
    assert os.environ["CKBBENCH_LLM_API_KEY"] == "original"
    run_fleet(plan, path, start=lambda **kwargs: pytest.fail("completed run restarted"), meter=meter)


def test_infrastructure_failure_stops_without_repeated_paid_attempts(tmp_path, monkeypatch):
    plan = setup(tmp_path, monkeypatch)
    path = tmp_path / "state.json"

    def fail(**kwargs):
        kwargs["on_manifest_ready"](SimpleNamespace(campaign_id="retained"), None)
        raise RuntimeError("private-canary")

    meter = lambda *args: DailyAllowance(Decimal(120), Decimal(1))
    state = run_fleet(plan, path, start=fail, meter=meter)
    assert state["status"] == "operator_required"
    assert state["campaigns"]["one"] == "retained"
    assert "private-canary" not in path.read_text()
    assert run_fleet(plan, path, start=lambda **kwargs: pytest.fail("unsafe retry"), meter=meter) == state
    plan["trials_per_task"] = 4
    with pytest.raises(ValueError, match="differs"):
        run_fleet(plan, path, meter=meter)


def test_separate_billing_key_never_reaches_generation(tmp_path, monkeypatch):
    plan = setup(tmp_path, monkeypatch)
    billing = tmp_path / "billing.json"
    billing.write_text(json.dumps({"api_base": "https://billing.example/v1", "api_key": "billing-canary"}))
    for entry in plan["models"]:
        entry["billing_credential_file"] = str(billing)

    def meter(api_base, api_key, ceiling):
        assert api_base == "https://billing.example/v1"
        assert api_key == "billing-canary"
        return DailyAllowance(Decimal(120), Decimal(1))

    def start(**kwargs):
        assert os.environ["CKBBENCH_LLM_API_KEY"] == "private-canary"
        kwargs["on_manifest_ready"](SimpleNamespace(campaign_id=kwargs["profile_selection"]), None)
        return SimpleNamespace(complete=True, envelopes=[])

    assert run_fleet(plan, tmp_path / "state.json", start=start, meter=meter)["status"] == "complete"


def test_allowance_is_rechecked_after_preparation_before_reserving_a_pair(tmp_path, monkeypatch):
    plan = setup(tmp_path, monkeypatch)
    plan["models"] = plan["models"][:1]
    waits, calls = [], []
    reads = 0

    def meter(*args):
        nonlocal reads
        reads += 1
        return DailyAllowance(Decimal(4 if reads == 2 else 120), Decimal(1))

    def start(**kwargs):
        calls.append(kwargs["campaign_id"])
        kwargs["on_manifest_ready"](SimpleNamespace(campaign_id="retained"), None)
        ready = kwargs["before_pair"]()
        return SimpleNamespace(complete=ready, envelopes=[])

    state = run_fleet(plan, tmp_path / "state.json", start=start, meter=meter, wait=waits.append)
    assert state["status"] == "complete"
    assert waits == [300]
    assert calls == [None, "retained"]


@pytest.mark.parametrize("ceiling", [125, 250])
def test_owner_ceiling_reaches_meter_without_disabling_pair_guard(tmp_path, monkeypatch, ceiling):
    plan = setup(tmp_path, monkeypatch)
    plan["daily_ceiling_usd"] = ceiling
    plan["models"] = plan["models"][:1]
    observed = []

    def meter(api_base, api_key, configured_ceiling):
        observed.append(configured_ceiling)
        return DailyAllowance(Decimal(ceiling - 1), Decimal(1))

    def start(**kwargs):
        kwargs["on_manifest_ready"](SimpleNamespace(campaign_id="retained"), None)
        assert kwargs["before_pair"]()
        return SimpleNamespace(complete=True, envelopes=[])

    state = run_fleet(plan, tmp_path / "state.json", start=start, meter=meter)
    assert state["status"] == "complete"
    assert observed == [Decimal(ceiling)] * 3


@pytest.mark.parametrize("ceiling,reserve", [(251, 15), (0, 15), (250, 0), (250, 250)])
def test_invalid_owner_budget_is_rejected_before_provider_access(tmp_path, monkeypatch, ceiling, reserve):
    plan = setup(tmp_path, monkeypatch)
    plan.update(daily_ceiling_usd=ceiling, reserve_usd=reserve)

    def unexpected(*args, **kwargs):
        pytest.fail("invalid budget reached a provider")

    with pytest.raises(ValueError, match="daily ceiling"):
        run_fleet(plan, tmp_path / "state.json", start=unexpected, meter=unexpected)
