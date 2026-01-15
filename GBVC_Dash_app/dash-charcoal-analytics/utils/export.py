"""
Data export helpers.
"""

from __future__ import annotations

import logging
from datetime import datetime
from io import BytesIO
from typing import Iterable, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


def export_to_csv(df: pd.DataFrame, filename: Optional[str] = None) -> str:
    """Return CSV string for download."""
    filename = filename or _timestamped_filename("csv")
    logger.info("Preparing CSV export '%s' with %s rows", filename, len(df))
    return df.to_csv(index=False)


def export_to_excel(df: pd.DataFrame, filename: Optional[str] = None) -> BytesIO:
    """Return Excel bytes for download."""
    filename = filename or _timestamped_filename("xlsx")
    logger.info("Preparing Excel export '%s' with %s rows", filename, len(df))
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    output.seek(0)
    return output


def prepare_export_dataframe(df: pd.DataFrame, columns: Optional[Iterable[str]] = None) -> pd.DataFrame:
    """Select and format dataframe for export."""
    export_df = df.copy()
    if columns:
        existing = [col for col in columns if col in export_df.columns]
        export_df = export_df[existing]
    for column in export_df.select_dtypes(include=["datetime64[ns]"]).columns:
        export_df[column] = export_df[column].dt.strftime("%Y-%m-%d")
    for column in export_df.select_dtypes(include=["float", "int"]).columns:
        export_df[column] = export_df[column].round(2)
    return export_df


def get_export_columns() -> List[str]:
    """Recommended column order for exports."""
    return [
        "Datestart",
        "Producer",
        "Province",
        "CharcoalproducedKgs",
        "CharcoalSaleskg",
        "CharcoalSalesR",
        "WoodSaleskg",
        "WoodSalesR",
        "TotalSalesR",
        "Hectaresclearedha",
        "Kilnsburned",
        "Comments",
        "Source_Sheet",
    ]


def _timestamped_filename(extension: str) -> str:
    return f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{extension}"

