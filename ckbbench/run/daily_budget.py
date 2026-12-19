from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

import httpx


class BudgetUnavailable(RuntimeError):
    pass


def dollars(value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise BudgetUnavailable("invalid billing amount")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise BudgetUnavailable("invalid billing amount") from None
    if not result.is_finite() or result < 0:
        raise BudgetUnavailable("invalid billing amount")
    return result


@dataclass(frozen=True)
class DailyAllowance:
    remaining: Decimal
    key_total: Decimal


def parse_allowance(document: object, ceiling: Decimal) -> DailyAllowance:
    try:
        if not isinstance(document, dict) or document.get("isValid") is not True:
            raise BudgetUnavailable("billing access is invalid")
        if document.get("unit") != "USD":
            raise BudgetUnavailable("billing currency must be USD")
        subscription = document["subscription"]
        used = dollars(subscription["daily_usage_usd"])
        limit = min(dollars(subscription["daily_limit_usd"]), dollars(ceiling))
        remaining = min(dollars(document["remaining"]), max(Decimal(0), limit - used))
        return DailyAllowance(remaining, dollars(document["usage"]["total"]["actual_cost"]))
    except (KeyError, TypeError):
        raise BudgetUnavailable("billing response is incomplete") from None


def read_allowance(api_base: str, api_key: str, ceiling: Decimal, *, client=None) -> DailyAllowance:
    parsed = urlsplit(api_base)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise BudgetUnavailable("billing requires a secure provider origin")
    url = f"https://{parsed.netloc}/v1/usage"
    owned = client is None
    transport = httpx.Client(timeout=20, follow_redirects=False) if owned else client
    try:
        response = transport.get(url, headers={"Authorization": f"Bearer {api_key}"}, follow_redirects=False)
        if response.status_code != 200:
            raise BudgetUnavailable("billing endpoint is unavailable")
        return parse_allowance(response.json(), ceiling)
    except (httpx.HTTPError, ValueError):
        raise BudgetUnavailable("billing endpoint is unavailable") from None
    finally:
        if owned:
            transport.close()
