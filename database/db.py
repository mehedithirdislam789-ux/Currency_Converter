
"""
SQLite database operations for Currency Converter.

Stores conversion history locally and permanently.
"""

import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from config.settings import DATABASE_PATH
from utils.validators import (
    validate_amount,
    validate_currency_pair,
)


class DatabaseError(Exception):
    """Raised when a database operation fails."""


def _connect():
    """Create a connection to the local SQLite database."""

    try:
        DATABASE_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        connection = sqlite3.connect(
            str(DATABASE_PATH),
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        return connection

    except (sqlite3.Error, OSError) as error:
        raise DatabaseError(
            "Unable to connect to the conversion database."
        ) from error


def initialize_database():
    """Create the conversion history table if necessary."""

    connection = _connect()

    try:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversion_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount TEXT NOT NULL,
                    from_currency TEXT NOT NULL,
                    to_currency TEXT NOT NULL,
                    converted_amount TEXT NOT NULL,
                    exchange_rate TEXT NOT NULL,
                    reference_date TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    except sqlite3.Error as error:
        raise DatabaseError(
            "Unable to initialize the database."
        ) from error

    finally:
        connection.close()


def save_conversion(conversion):
    """
    Save a successful conversion.

    Returns the new record ID.
    """

    try:
        amount = validate_amount(conversion["amount"])

        source, target = validate_currency_pair(
            conversion["from_currency"],
            conversion["to_currency"],
        )

        converted_amount = Decimal(
            str(conversion["converted_amount"])
        )

        exchange_rate = Decimal(
            str(conversion["exchange_rate"])
        )

        if (
            not converted_amount.is_finite()
            or converted_amount <= 0
            or not exchange_rate.is_finite()
            or exchange_rate <= 0
        ):
            raise ValueError(
                "Invalid conversion values."
            )

        reference_date = str(conversion["reference_date"])

        datetime.strptime(
            reference_date,
            "%Y-%m-%d",
        )

    except (
        KeyError,
        ValueError,
        TypeError,
        InvalidOperation,
    ) as error:
        raise DatabaseError(
            "Invalid conversion data. Record not saved."
        ) from error

    created_at = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    connection = _connect()

    try:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO conversion_history (
                    amount,
                    from_currency,
                    to_currency,
                    converted_amount,
                    exchange_rate,
                    reference_date,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(amount),
                    source,
                    target,
                    str(converted_amount),
                    str(exchange_rate),
                    reference_date,
                    created_at,
                ),
            )

            return cursor.lastrowid

    except sqlite3.Error as error:
        raise DatabaseError(
            "Unable to save conversion history."
        ) from error

    finally:
        connection.close()


def get_conversion_history():
    """
    Retrieve all saved conversions.

    Newest records appear first.
    """

    connection = _connect()

    try:
        cursor = connection.execute(
            """
            SELECT
                id,
                amount,
                from_currency,
                to_currency,
                converted_amount,
                exchange_rate,
                reference_date,
                created_at
            FROM conversion_history
            ORDER BY id DESC
            """
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    except sqlite3.Error as error:
        raise DatabaseError(
            "Unable to retrieve conversion history."
        ) from error

    finally:
        connection.close()


def delete_conversion(record_id):
    """
    Delete a conversion by its ID.

    Returns True if deleted, otherwise False.
    """

    if (
        isinstance(record_id, bool)
        or not isinstance(record_id, int)
        or record_id <= 0
    ):
        raise DatabaseError(
            "Invalid conversion record ID."
        )

    connection = _connect()

    try:
        with connection:
            cursor = connection.execute(
                """
                DELETE FROM conversion_history
                WHERE id = ?
                """,
                (record_id,),
            )

            return cursor.rowcount > 0

    except sqlite3.Error as error:
        raise DatabaseError(
            "Unable to delete conversion record."
        ) from error

    finally:
        connection.close()
