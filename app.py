
"""
Currency Converter - Main Streamlit Application.

Connects the user interface, exchange rate service,
currency conversion logic, and SQLite history.
"""

import streamlit as st

from config.settings import (
    APP_ICON,
    APP_LAYOUT,
    APP_TITLE,
    BASE_DIR,
)

from components.header import render_header
from components.converter_form import render_converter_form
from components.result_card import render_result_card
from components.history import render_history

from database.db import (
    DatabaseError,
    initialize_database,
    save_conversion,
)

from services.converter import convert_currency
from services.exchange_rate import ExchangeRateError


def load_custom_css():
    """Load the application's custom CSS stylesheet."""

    css_path = BASE_DIR / "assets" / "style.css"

    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True,
        )


def initialize_session():
    """Initialize application session variables."""

    if "conversion_result" not in st.session_state:
        st.session_state["conversion_result"] = None


def main():
    """Run the Currency Converter application."""

    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout=APP_LAYOUT,
        initial_sidebar_state="collapsed",
    )

    load_custom_css()
    initialize_session()

    try:
        initialize_database()

    except DatabaseError as error:
        st.error(str(error))
        st.stop()

    render_header()

    st.divider()

    action, amount, source, target = (
        render_converter_form()
    )

    if action == "clear":
        st.session_state["conversion_result"] = None

    elif action == "convert":
        try:
            result = convert_currency(
                amount,
                source,
                target,
            )

            record_id = save_conversion(result)

            st.session_state["conversion_result"] = result

            st.success(
                f"Conversion completed successfully. "
                f"Saved as record #{record_id}."
            )

        except (
            ValueError,
            ExchangeRateError,
            DatabaseError,
        ) as error:
            st.session_state["conversion_result"] = None
            st.error(str(error))

    if st.session_state["conversion_result"]:
        st.divider()

        render_result_card(
            st.session_state["conversion_result"]
        )

    st.divider()

    render_history()

    st.divider()

    st.caption(
        "Currency Converter | "
        "Exchange rates provided by Frankfurter API | "
        "Conversion history stored locally."
    )


if __name__ == "__main__":
    main()
