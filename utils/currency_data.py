
"""
Currency metadata and display helpers.
"""

from config.settings import SUPPORTED_CURRENCIES


CURRENCY_DATA = {
    "USD": {
        "name": "US Dollar",
        "symbol": "$",
        "flag": "🇺🇸",
    },
    "BDT": {
        "name": "Bangladeshi Taka",
        "symbol": "৳",
        "flag": "🇧🇩",
    },
    "EUR": {
        "name": "Euro",
        "symbol": "€",
        "flag": "🇪🇺",
    },
    "GBP": {
        "name": "British Pound",
        "symbol": "£",
        "flag": "🇬🇧",
    },
    "INR": {
        "name": "Indian Rupee",
        "symbol": "₹",
        "flag": "🇮🇳",
    },
    "PKR": {
        "name": "Pakistani Rupee",
        "symbol": "₨",
        "flag": "🇵🇰",
    },
    "AED": {
        "name": "UAE Dirham",
        "symbol": "د.إ",
        "flag": "🇦🇪",
    },
    "SAR": {
        "name": "Saudi Riyal",
        "symbol": "﷼",
        "flag": "🇸🇦",
    },
}


def get_currency_codes():
    """Return all supported currency codes."""
    return list(SUPPORTED_CURRENCIES)


def get_currency_info(code):
    """Return metadata for a supported currency."""
    code = str(code).strip().upper()

    if code not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {code}")

    return CURRENCY_DATA[code].copy()


def get_currency_label(code):
    """Return a formatted label for the interface."""
    info = get_currency_info(code)

    return (
        f"{info['flag']} {code} — "
        f"{info['name']} ({info['symbol']})"
    )


def get_currency_symbol(code):
    """Return the symbol for a currency."""
    return get_currency_info(code)["symbol"]
