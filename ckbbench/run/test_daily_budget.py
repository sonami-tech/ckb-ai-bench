from decimal import Decimal

import httpx
import pytest

from ckbbench.run.daily_budget import BudgetUnavailable, parse_allowance, read_allowance


def billing(remaining=117, used=8):
    return {"isValid": True, "unit": "USD", "remaining": remaining,
            "subscription": {"daily_limit_usd": 125, "daily_usage_usd": used},
            "usage": {"total": {"actual_cost": 0.51}}}


def test_shared_usage_and_provider_remaining_both_constrain_budget():
    assert parse_allowance(billing(), Decimal(125)).remaining == 117
    assert parse_allowance(billing(remaining=4), Decimal(125)).remaining == 4
    assert parse_allowance(billing(used=120), Decimal(125)).remaining == 5
    assert parse_allowance(billing(used=126), Decimal(125)).remaining == 0
    assert parse_allowance(billing(), Decimal(100)).remaining == 92
    assert parse_allowance(billing(used=0), Decimal(125)).key_total == Decimal("0.51")


@pytest.mark.parametrize("amount", [True, None, "NaN", "Infinity", -1, {}, []])
def test_unusable_metering_fails_closed(amount):
    with pytest.raises(BudgetUnavailable):
        parse_allowance(billing(remaining=amount), Decimal(125))


def test_currency_and_missing_fields_fail_closed():
    for document in ({}, {**billing(), "unit": "tokens"}, {**billing(), "isValid": False}):
        with pytest.raises(BudgetUnavailable):
            parse_allowance(document, Decimal(125))


def test_bearer_is_sent_only_to_same_origin_and_redirects_are_not_followed():
    requests = []

    def handle(request):
        requests.append(request)
        return httpx.Response(302, headers={"Location": "https://elsewhere.example"})

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(BudgetUnavailable):
            read_allowance("https://proxy.example/v1", "secret-canary", Decimal(125), client=client)
    assert len(requests) == 1
    assert str(requests[0].url) == "https://proxy.example/v1/usage"
    assert requests[0].headers["Authorization"] == "Bearer secret-canary"


def test_untrusted_error_body_and_credentials_are_not_exposed():
    with httpx.Client(transport=httpx.MockTransport(
        lambda request: httpx.Response(500, text="secret-canary")
    )) as client:
        with pytest.raises(BudgetUnavailable) as error:
            read_allowance("https://proxy.example/v1", "secret-canary", Decimal(125), client=client)
    assert "secret-canary" not in str(error.value)
