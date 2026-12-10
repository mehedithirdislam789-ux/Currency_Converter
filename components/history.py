
"""
Conversion history component.

Displays saved conversions in a table and
allows individual records to be deleted.
"""

from datetime import datetime
from decimal import Decimal, InvalidOperation

import pandas as pd
import streamlit as st

from database.db import (
    DatabaseError,
    delete_conversion,
    get_conversion_history,
)


def _format_number(value, decimal_places=2):
    """Format a stored decimal value for display."""

    try:
        number = Decimal(str(value))
        return f"{number:,.{decimal_places}f}"

    except (InvalidOperation, ValueError, TypeError):
        return str(value)


def _format_timestamp(value):
    """Convert an ISO timestamp to readable UTC time."""

    try:
        timestamp = datetime.fromisoformat(str(value))

        return timestamp.strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )

    except (ValueError, TypeError):
        return str(value)


def render_history():
    """Display conversion history and delete controls."""

    st.markdown("### Conversion History")

    try:
        records = get_conversion_history()

    except DatabaseError as error:
        st.error(str(error))
        return

    if not records:
        st.info(
            "No conversion history yet. "
            "Your successful conversions will appear here."
        )
        return

    table_rows = []

    for record in records:
        table_rows.append(
            {
                "ID": record["id"],
                "Date & Time": _format_timestamp(
                    record["created_at"]
                ),
                "Amount": _format_number(
                    record["amount"]
                ),
                "From": record["from_currency"],
                "To": record["to_currency"],
                "Converted Amount": _format_number(
                    record["converted_amount"]
                ),
                "Exchange Rate": _format_number(
                    record["exchange_rate"],
                    6,
                ),
                "Rate Date": record["reference_date"],
            }
        )

    dataframe = pd.DataFrame(table_rows)

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        f"Total saved conversions: {len(records)}"
    )

    st.markdown("#### Delete a History Record")

    record_ids = [
        record["id"]
        for record in records
    ]

    selected_id = st.selectbox(
        "Select a record to delete",
        options=record_ids,
        format_func=lambda record_id: (
            f"Record #{record_id}"
        ),
        key="history_delete_record_id",
    )

    if st.button(
        "Delete Selected Record",
        key="history_delete_button",
        use_container_width=True,
    ):
        try:
            deleted = delete_conversion(selected_id)

            if deleted:
                st.success(
                    f"Record #{selected_id} deleted successfully."
                )
            else:
                st.warning(
                    "The selected record was not found."
                )

            st.rerun()

        except DatabaseError as error:
            st.error(str(error))
