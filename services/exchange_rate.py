
"""
Exchange-rate service using Frankfurter API v2.
"""

import json
import time
from datetime import date
from decimal import Decimal, InvalidOperation

import requests

from config.settings import (
    API_BASE_URL,
    API_TIMEOUT,
    CACHE_TTL,
    SUPPORTED_CURRENCIES,
)
from utils.validators import validate_currency_pair


class ExchangeRateError(Exception):
    """Custom exception for exchange-rate errors."""


_cache = {}


def _request_api(endpoint):
    """Request JSON data from Frankfurter API."""

    url = f"{API_BASE_URL.rstrip('/')}/{endpoint}"

    try:
        response = requests.get(
            url,
            timeout=API_TIMEOUT,
        )

        response.raise_for_status()

        return json.loads(
            response.content,
            parse_float=Decimal,
        )

    except requests.exceptions.Timeout as error:
        raise ExchangeRateError(
            "The API request timed out."
        ) from error

    except requests.exceptions.RequestException as error:
        raise ExchangeRateError(
            f"Unable to retrieve exchange rates: {error}"
        ) from error

    except (ValueError, UnicodeError) as error:
        raise ExchangeRateError(
            "The API returned invalid data."
        ) from error


def _get_cached(key):
    """Return cached data if it has not expired."""

    entry = _cache.get(key)

    if entry is None:
        return None

    expiry, value = entry

    if time.monotonic() >= expiry:
        del _cache[key]
        return None

    return value


def _save_cache(key, value):
    """Save a successful API response temporarily."""

    _cache[key] = (
        time.monotonic() + CACHE_TTL,
        value,
    )


def get_api_supported_currencies():
    """Retrieve supported currency codes."""

    cached = _get_cached("currencies")

    if cached is not None:
        return set(cached)

    data = _request_api("currencies")

    if not isinstance(data, list):
        raise ExchangeRateError(
            "Unexpected currency list from API."
        )

    codes = set()

    for item in data:
        if not isinstance(item, dict):
            raise ExchangeRateError(
                "Invalid currency information."
            )

        code = item.get("iso_code")

        if not isinstance(code, str):
            raise ExchangeRateError(
                "Invalid currency code from API."
            )

        codes.add(code.upper())

    if not codes:
        raise ExchangeRateError(
            "The API returned no currencies."
        )

    _save_cache("currencies", frozenset(codes))

    return codes


def check_supported_currencies():
    """Check whether our eight currencies are available."""

    available = get_api_supported_currencies()

    return {
        code: code in available
        for code in SUPPORTED_CURRENCIES
    }


def get_exchange_rate(from_currency, to_currency):
    """Retrieve the rate and reference date for a pair."""

    source, target = validate_currency_pair(
        from_currency,
        to_currency,
    )

    cache_key = (source, target)

    cached = _get_cached(cache_key)

    if cached is not None:
        return cached.copy()

    supported = get_api_supported_currencies()

    if source not in supported or target not in supported:
        raise ExchangeRateError(
            f"{source}/{target} is not supported by the API."
        )

    data = _request_api(f"rate/{source}/{target}")

    if not isinstance(data, dict):
        raise ExchangeRateError(
            "Unexpected exchange-rate response."
        )

    if (
        data.get("base") != source
        or data.get("quote") != target
    ):
        raise ExchangeRateError(
            "The API returned the wrong currency pair."
        )

    raw_rate = data.get("rate")

    if isinstance(raw_rate, bool) or raw_rate is None:
        raise ExchangeRateError(
            "Invalid exchange rate received."
        )

    try:
        rate = Decimal(str(raw_rate))
    except (InvalidOperation, ValueError, TypeError) as error:
        raise ExchangeRateError(
            "Invalid exchange rate received."
        ) from error

    if not rate.is_finite() or rate <= 0:
        raise ExchangeRateError(
            "Exchange rate must be positive and finite."
        )

    reference_date = data.get("date")

    try:
        parsed_date = date.fromisoformat(reference_date)
    except (TypeError, ValueError) as error:
        raise ExchangeRateError(
            "Invalid exchange-rate reference date."
        ) from error

    if parsed_date > date.today():
        raise ExchangeRateError(
            "The API returned a future reference date."
        )

    result = {
        "base": source,
        "quote": target,
        "rate": rate,
        "date": parsed_date.isoformat(),
    }

    _save_cache(cache_key, result.copy())

    return result
