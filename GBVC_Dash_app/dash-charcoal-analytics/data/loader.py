"""
Data Loader Module.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List

import pandas as pd

from config.settings import Settings

logger = logging.getLogger(__name__)


class DataLoader:
    """Load data from Excel or Google Sheets."""

    def __init__(self) -> None:
        self.source = Settings.DATA_SOURCE

    def load_data(self) -> pd.DataFrame:
        """Load data from configured source."""
        logger.info("Loading data using source '%s'", self.source)

        if self.source == "local":
            return self._load_from_excel()
        if self.source == "google_sheets":
            return self._load_from_google_sheets()

        raise ValueError(f"Unsupported data source: {self.source}")

    def _load_from_excel(self) -> pd.DataFrame:
        """Load data from local Excel workbook."""
        file_path = Path(Settings.EXCEL_FILE_PATH)
        if not file_path.exists():
            raise FileNotFoundError(f"Excel file not found: {file_path}")

        dfs: List[pd.DataFrame] = []
        for sheet_name in Settings.SHEET_NAMES:
            try:
                # Load with optimized settings for large files
                df = pd.read_excel(
                    file_path, 
                    sheet_name=sheet_name,
                    dtype=str,  # Read all as string first to avoid mixed type inference
                    na_values=['', 'NULL', 'N/A', 'null'],
                    keep_default_na=False
                )
                df["Source_Sheet"] = sheet_name
                dfs.append(df)
                logger.info("Loaded %s rows from sheet '%s'", len(df), sheet_name)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning(
                    "Skipping sheet '%s' due to error: %s", sheet_name, exc, exc_info=True
                )

        if not dfs:
            raise ValueError("No sheets could be loaded from the Excel file")

        # Combine efficiently
        combined = pd.concat(dfs, ignore_index=True, copy=False)
        logger.info("Combined dataframe contains %s rows", len(combined))
        return combined

    def _load_from_google_sheets(self) -> pd.DataFrame:
        """Load data from Google Sheets."""
        try:
            import gspread
            from google.oauth2.service_account import Credentials  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "Google Sheets dependencies are missing. Install gspread and google-auth."
            ) from exc

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets.readonly",
            "https://www.googleapis.com/auth/drive.readonly",
        ]
        credentials = Credentials.from_service_account_file(
            Settings.GOOGLE_CREDENTIALS_PATH, scopes=scopes
        )
        client = gspread.authorize(credentials)
        spreadsheet = client.open_by_key(Settings.GOOGLE_SHEET_ID)

        dfs: List[pd.DataFrame] = []
        for sheet_name in Settings.SHEET_NAMES:
            try:
                worksheet = spreadsheet.worksheet(sheet_name)
                data = worksheet.get_all_records()
                df = pd.DataFrame(data)
                df["Source_Sheet"] = sheet_name
                dfs.append(df)
                logger.info("Loaded %s rows from sheet '%s'", len(df), sheet_name)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning(
                    "Skipping sheet '%s' due to error: %s", sheet_name, exc, exc_info=True
                )

        if not dfs:
            raise ValueError("No sheets could be loaded from Google Sheets")

        combined = pd.concat(dfs, ignore_index=True)
        logger.info("Combined dataframe contains %s rows", len(combined))
        return combined

    def get_sheet_names(self) -> List[str]:
        """Return available sheet names."""
        if self.source == "local":
            file_path = Path(Settings.EXCEL_FILE_PATH)
            return pd.ExcelFile(file_path).sheet_names  # type: ignore[no-untyped-call]
        if self.source == "google_sheets":
            try:
                import gspread
                from google.oauth2.service_account import Credentials  # type: ignore
            except ImportError as exc:
                raise ImportError(
                    "Google Sheets dependencies are missing. Install gspread and google-auth."
                ) from exc

            credentials = Credentials.from_service_account_file(
                Settings.GOOGLE_CREDENTIALS_PATH,
                scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"],
            )
            client = gspread.authorize(credentials)
            spreadsheet = client.open_by_key(Settings.GOOGLE_SHEET_ID)
            return [ws.title for ws in spreadsheet.worksheets()]
        return []


def load_and_process_data() -> pd.DataFrame:
    """Load, validate, and process data."""
    from utils.validation import validate_data
    from utils.processing import process_data

    loader = DataLoader()
    raw_df = loader.load_data()
    validated = validate_data(raw_df)
    processed = process_data(validated)
    return processed

