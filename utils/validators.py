
"""
Input validation for the Currency Converter.
"""

from decimal import Decimal, InvalidOperation

from config.settings import SUPPORTED_CURRENCIES


def validate_amount(amount):
    """
    Validate and return a positive Decimal amount.

    Raises ValueError for invalid inputs.
    """
    if isinstance(amount, bool):
        raise ValueError("Please enter a valid numeric amount.")

    if amount is None:
        raise ValueError("Please enter an amount.")

    if isinstance(amount, float):
        raise ValueError(
            "Please enter the amount as text to preserve precision."
        )

    amount_text = str(amount).strip()

    if not amount_text:
        raise ValueError("Amount cannot be empty.")

    try:
        validated_amount = Decimal(amount_text)
    except (InvalidOperation, ValueError):
        raise ValueError(
            "Please enter a valid numeric amount."
        ) from None

    if not validated_amount.is_finite():
        raise ValueError(
            "Amount must be a finite number."
        )

    if validated_amount <= 0:
        raise ValueError(
            "Amount must be greater than zero."
        )

    return validated_amount


def validate_currency(code):
    """
    Validate a supported currency code.

    Returns the normalized uppercase code.
    """
    if not isinstance(code, str):
        raise ValueError("Currency code must be text.")

    normalized_code = code.strip().upper()

    if normalized_code not in SUPPORTED_CURRENCIES:
        raise ValueError(
            f"Unsupported currency: {normalized_code}"
        )

    return normalized_code


def validate_currency_pair(from_currency, to_currency):
    """
    Validate source and target currencies.

    Returns normalized currency codes.
    """
    source = validate_currency(from_currency)
    target = validate_currency(to_currency)

    if source == target:
        raise ValueError(
            "Please select two different currencies."
        )

    return source, target
