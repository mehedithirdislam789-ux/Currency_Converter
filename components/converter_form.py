
"""
Currency conversion form component.

Provides amount input, currency selectors,
swap functionality, and action buttons.
"""

import streamlit as st

from config.settings import (
    DEFAULT_FROM_CURRENCY,
    DEFAULT_TO_CURRENCY,
)
from utils.currency_data import (
    get_currency_codes,
    get_currency_label,
)


def _initialize_form_state():
    """Initialize default form values."""

    defaults = {
        "converter_amount": "100",
        "converter_from": DEFAULT_FROM_CURRENCY,
        "converter_to": DEFAULT_TO_CURRENCY,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _swap_currencies():
    """Exchange the selected source and target currencies."""

    source = st.session_state["converter_from"]
    target = st.session_state["converter_to"]

    st.session_state["converter_from"] = target
    st.session_state["converter_to"] = source


def _clear_form():
    """Reset the converter to its default values."""

    st.session_state["converter_amount"] = ""
    st.session_state["converter_from"] = DEFAULT_FROM_CURRENCY
    st.session_state["converter_to"] = DEFAULT_TO_CURRENCY


def render_converter_form():
    """
    Display the currency converter form.

    Returns:
        tuple:
            (action, amount, from_currency, to_currency)

        action is "convert", "clear", or None.
    """

    _initialize_form_state()

    currency_codes = get_currency_codes()

    st.markdown(
        "### Currency Conversion"
    )

    st.text_input(
        "Amount",
        key="converter_amount",
        placeholder="Enter an amount",
        help="Enter a positive amount to convert.",
    )

    source_column, swap_column, target_column = st.columns(
        [5, 1, 5],
        vertical_alignment="bottom",
    )

    with source_column:
        st.selectbox(
            "From currency",
            options=currency_codes,
            format_func=get_currency_label,
            key="converter_from",
        )

    with swap_column:
        st.button(
            "⇄",
            key="swap_currencies_button",
            on_click=_swap_currencies,
            help="Swap currencies",
            use_container_width=True,
        )

    with target_column:
        st.selectbox(
            "To currency",
            options=currency_codes,
            format_func=get_currency_label,
            key="converter_to",
        )

    convert_column, clear_column = st.columns(
        [3, 1]
    )

    with convert_column:
        convert_clicked = st.button(
            "Convert Currency",
            key="convert_currency_button",
            type="primary",
            use_container_width=True,
        )

    with clear_column:
        clear_clicked = st.button(
            "Clear",
            key="clear_converter_button",
            on_click=_clear_form,
            use_container_width=True,
        )

    if clear_clicked:
        action = "clear"

    elif convert_clicked:
        action = "convert"

    else:
        action = None

    return (
        action,
        st.session_state["converter_amount"],
        st.session_state["converter_from"],
        st.session_state["converter_to"],
    )
