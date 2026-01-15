"""
Data validation utilities.
"""

from __future__ import annotations

import logging
from typing import Tuple

import numpy as np
import pandas as pd

from config.settings import Settings

logger = logging.getLogger(__name__)


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and clean raw data according to rules."""
    logger.info("Validating %s rows", len(df))
    validated = df.copy()

    original_len = len(validated)
    validated = _validate_dates(validated)
    validated = _validate_numeric_columns(validated)
    validated = _normalize_text(validated)
    _ensure_required_columns(validated)

    validated.dropna(how="all", inplace=True)
    removed = original_len - len(validated)
    if removed > 0:
        logger.warning("Removed %s rows during validation", removed)

    logger.info("Validation complete: %s rows remain", len(validated))
    return validated


def _validate_dates(df: pd.DataFrame) -> pd.DataFrame:
    for column in Settings.DATE_COLUMNS:
        if column in df.columns:
            # Convert mixed date formats more leniently
            original_count = len(df)
            
            # Try multiple date formats
            df[column] = pd.to_datetime(df[column], errors='coerce', infer_datetime_format=True)
            
            # For remaining invalid dates, try manual parsing
            invalid_mask = df[column].isna()
            if invalid_mask.any():
                # Try common date formats manually
                date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S', '%d-%m-%Y']
                for fmt in date_formats:
                    still_invalid = df[column].isna() & invalid_mask
                    if still_invalid.any():
                        df.loc[still_invalid, column] = pd.to_datetime(
                            df.loc[still_invalid, column], format=fmt, errors='coerce'
                        )
            
            # Final count of invalid dates
            invalid = df[column].isna().sum()
            if invalid > 0:
                logger.warning("Column '%s' contains %s invalid dates (keeping them as NaT)", column, invalid)
                # Don't remove rows with invalid dates - keep them as NaT
                # They will be filtered out later when needed
            
            logger.info("Date validation: %s valid dates out of %s rows", original_count - invalid, original_count)
    return df


def _validate_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    for column in Settings.NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0.0)
            if any(keyword in column.lower() for keyword in ("kg", "sales", "hectares")):
                df[column] = df[column].clip(lower=0)
    return df


def _normalize_text(df: pd.DataFrame) -> pd.DataFrame:
    text_columns = [
        "Producer",
        "Province",
        "CharcoalClient",
        "WoodClient",
        "Comments",
        "Reason",
    ]
    for column in text_columns:
        if column in df.columns:
            df[column] = (
                df[column].astype(str).replace("nan", "").str.strip()
            )
            if column == "Province":
                df[column] = df[column].str.title()
    return df


def _ensure_required_columns(df: pd.DataFrame) -> None:
    missing = [col for col in Settings.REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def validate_date_range(start_date, end_date) -> Tuple:
    """Ensure start date is not after end date."""
    if start_date and end_date:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        if start > end:
            logger.warning("Start date after end date; swapping values")
            return end, start
    return start_date, end_date


def validate_numeric_input(value, default=0.0) -> float:
    """Return validated numeric input."""
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        logger.warning("Invalid numeric input '%s'; using default %s", value, default)
        return default

