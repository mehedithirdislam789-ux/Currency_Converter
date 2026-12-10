
"""
Header component for the Currency Converter application.
"""

import streamlit as st

from config.settings import APP_TITLE


def render_header():
    """Display the application header."""

    st.markdown(
        '<div class="app-header">',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <h1 class="app-title">
            💱 {APP_TITLE}
        </h1>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <p class="app-subtitle">
            Convert currencies with reliable exchange rates,
            accurate calculations, and saved conversion history.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )
