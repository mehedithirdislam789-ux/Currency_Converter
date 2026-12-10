
"""
Central configuration for the Currency Converter application.
"""

import os
import sys
from pathlib import Path

# Project directories
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

# Store database in a writable Windows user folder
if os.name == "nt":
    USER_DATA_DIR = (
        Path(os.environ["LOCALAPPDATA"])
        / "CurrencyConverter"
    )
else:
    USER_DATA_DIR = Path.home() / ".currency_converter"

DATABASE_DIR = USER_DATA_DIR
DATABASE_PATH = DATABASE_DIR / "currency_history.db"

# Frankfurter API v2
API_BASE_URL = "https://api.frankfurter.dev/v2"
API_TIMEOUT = 10

# Cache exchange rates for 1 hour (seconds)
CACHE_TTL = 3600

# Supported currencies
SUPPORTED_CURRENCIES = (
    "USD",
    "BDT",
    "EUR",
    "GBP",
    "INR",
    "PKR",
    "AED",
    "SAR",
)

# Default converter selections
DEFAULT_FROM_CURRENCY = "USD"
DEFAULT_TO_CURRENCY = "BDT"

# Decimal precision for display
DISPLAY_DECIMAL_PLACES = 2
RATE_DECIMAL_PLACES = 6

# Application information
APP_TITLE = "Currency Converter"
APP_ICON = "💱"
APP_LAYOUT = "wide"
