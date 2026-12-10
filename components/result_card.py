
"""
Result card component for the Currency Converter.

Displays the converted amount, exchange rate,
and reference date.
"""

from decimal import Decimal

import streamlit as st

from config.settings import (
    DISPLAY_DECIMAL_PLACES,
    RATE_DECIMAL_PLACES,
)
from utils.currency_data import (
    get_currency_info,
    get_currency_symbol,
)


def _format_amount(value, decimal_places=2):
    """Format a numeric amount with thousands separators."""

    amount = Decimal(str(value))

    return f"{amount:,.{decimal_places}f}"


def render_result_card(conversion):
    """
    Display the result of a successful currency conversion.

    Args:
        conversion (dict): Conversion result returned by
            services.converter.convert_currency().
    """

    if not conversion:
        return

    source = conversion["from_currency"]
    target = conversion["to_currency"]

    amount = conversion["amount"]
    converted_amount = conversion["converted_amount"]
    exchange_rate = conversion["exchange_rate"]
    reference_date = conversion["reference_date"]

    source_info = get_currency_info(source)
    target_info = get_currency_info(target)

    source_symbol = get_currency_symbol(source)
    target_symbol = get_currency_symbol(target)

    formatted_amount = _format_amount(
        amount,
        DISPLAY_DECIMAL_PLACES,
    )

    formatted_result = _format_amount(
        converted_amount,
        DISPLAY_DECIMAL_PLACES,
    )

    formatted_rate = _format_amount(
        exchange_rate,
        RATE_DECIMAL_PLACES,
    )

    st.markdown(
        "### Conversion Result"
    )

    with st.container(border=True):

        st.caption(
            f"{source_info['flag']} {source_info['name']}"
            f" → {target_info['flag']} {target_info['name']}"
        )

        st.markdown(
            f"**{source_symbol}{formatted_amount} {source}**"
        )

        st.markdown(
            f"## {target_symbol}{formatted_result} {target}"
        )

        st.divider()

        st.write(
            f"**Exchange Rate:** "
            f"1 {source} = {formatted_rate} {target}"
        )

        st.caption(
            f"Reference date: {reference_date}"
        )

        st.caption(
            "Exchange rates are reference rates and "
            "may differ from bank or payment-provider rates."
        )
