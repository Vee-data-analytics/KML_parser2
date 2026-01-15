"""
Application Settings and Configuration.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables if present
load_dotenv()


class Settings:
    """Application configuration settings."""

    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"
    CREDENTIALS_DIR = BASE_DIR / "credentials"

    # Data Source Configuration
    DATA_SOURCE = os.getenv("DATA_SOURCE", "local")  # 'local' or 'google_sheets'
    EXCEL_FILE_PATH = os.getenv(
        "EXCEL_FILE_PATH", str(BASE_DIR / "assets" / "data to transfer.xlsx")
    )

    # Google Sheets Configuration
    GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")
    GOOGLE_CREDENTIALS_PATH = os.getenv(
        "GOOGLE_CREDENTIALS_PATH", str(CREDENTIALS_DIR / "google_sheets_credentials.json")
    )

    # Sheet Names
    SHEET_NAMES = [
        sheet.strip()
        for sheet in os.getenv(
            "SHEET_NAMES", "Matatiele old cohort,limpopo,nw mp,Nedbank"
        ).split(",")
        if sheet.strip()
    ]

    # App Configuration
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8050))

    # Cache Configuration
    CACHE_TYPE = os.getenv("CACHE_TYPE", "SimpleCache")  # 'SimpleCache' or 'RedisCache'
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", 300))  # seconds
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Auto-Refresh Settings
    AUTO_REFRESH_ENABLED = os.getenv("AUTO_REFRESH_ENABLED", "True").lower() == "true"
    AUTO_REFRESH_INTERVAL = int(os.getenv("AUTO_REFRESH_INTERVAL", 300000))  # ms

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Data Validation
    REQUIRED_COLUMNS = ["Datestart", "Producer", "Province"]

    NUMERIC_COLUMNS = [
        "Hectaresclearedha",
        "Woodharvestedkgs",
        "Totalwatersavedlitres",
        "Noofkilnsavailable",
        "Kilnsburned",
        "CharcoalproducedKgs",
        "PotatosProducedKgs",
        "AnimalFeedProducedKgs",
        "BiocharProduedKgs",
        "CharcoalSaleskg",
        "CharcoalSalesR",
        "CharcoalPricekg",
        "WoodSaleskg",
        "WoodSalesR",
        "WoodPricekg",
        "AnimalFeedSalesKg",
        "AnimalFeedSalesR",
        "AnimalFeedPriceKg",
        "PotatosSaleskg",
        "PotatosSalesR",
        "PotatosPricekg",
        "BiocharSaleskg",
        "BiocharSalesR",
        "BiocharPricekg",
        "TotalSalesR",
    ]

    DATE_COLUMNS = ["Datestart"]

    @classmethod
    def validate(cls) -> bool:
        """Validate configuration settings."""
        errors = []

        if cls.DATA_SOURCE == "local":
            excel_path = Path(cls.EXCEL_FILE_PATH)
            if not excel_path.exists():
                errors.append(f"Excel file not found: {excel_path}")
        elif cls.DATA_SOURCE == "google_sheets":
            if not cls.GOOGLE_SHEET_ID:
                errors.append("GOOGLE_SHEET_ID is required for Google Sheets data source")
            credentials_path = Path(cls.GOOGLE_CREDENTIALS_PATH)
            if not credentials_path.exists():
                errors.append(
                    f"Google credentials file not found: {credentials_path}"
                )
        else:
            errors.append(
                f"Invalid DATA_SOURCE: {cls.DATA_SOURCE}. Must be 'local' or 'google_sheets'"
            )

        if errors:
            raise ValueError(
                "Configuration errors:\n" + "\n".join(f"  - {err}" for err in errors)
            )

        return True

