
"""
Currency conversion service.

Uses Decimal for accurate financial calculations
and retrieves reference rates from Frankfurter.
"""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

from config.settings import DISPLAY_DECIMAL_PLACES
from services.exchange_rate import get_exchange_rate
from utils.validators import (
    validate_amount,
    validate_currency_pair,
)


def convert_currency(amount, from_currency, to_currency):
    """
    Convert an amount between two supported currencies.

    Returns a dictionary containing:
    - original amount
    - source currency
    - target currency
    - converted amount
    - exchange rate
    - reference date
    """

    # Validate the amount.
    validated_amount = validate_amount(amount)

    # Validate the currency pair.
    source, target = validate_currency_pair(
        from_currency,
        to_currency,
    )

    # Retrieve the exchange rate.
    rate_data = get_exchange_rate(source, target)

    exchange_rate = rate_data["rate"]

    # Calculate the converted amount.
    converted_amount = validated_amount * exchange_rate

    # Round the result for display.
    decimal_places = Decimal(
        "1." + ("0" * DISPLAY_DECIMAL_PLACES)
    )

    try:
        converted_amount = converted_amount.quantize(
            decimal_places,
            rounding=ROUND_HALF_UP,
        )
    except InvalidOperation as error:
        raise ValueError(
            "The amount is too large to convert."
        ) from error

    return {
        "amount": validated_amount,
        "from_currency": source,
        "to_currency": target,
        "converted_amount": converted_amount,
        "exchange_rate": exchange_rate,
        "reference_date": rate_data["date"],
    }
