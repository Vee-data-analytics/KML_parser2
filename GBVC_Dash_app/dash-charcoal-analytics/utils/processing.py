"""
Data processing utilities.
"""

from __future__ import annotations

import logging
from typing import Dict

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def process_data(df: pd.DataFrame) -> pd.DataFrame:
    """Transform validated data with derived metrics."""
    processed = df.copy()
    processed = _add_time_features(processed)
    processed = _calculate_derived_metrics(processed)
    processed = _add_primary_product(processed)
    processed = _standardize_numeric_precision(processed)
    return processed


def _add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    if "Datestart" in df.columns:
        # Ensure Datestart is datetime and handle NaT values
        date_col = pd.to_datetime(df["Datestart"], errors='coerce')
        valid_dates = date_col.notna()
        
        # Only add time features for rows with valid dates
        df.loc[valid_dates, "Year"] = date_col[valid_dates].dt.year
        df.loc[valid_dates, "Month"] = date_col[valid_dates].dt.month
        df.loc[valid_dates, "Quarter"] = date_col[valid_dates].dt.quarter
        df.loc[valid_dates, "Week"] = date_col[valid_dates].dt.isocalendar().week
        df.loc[valid_dates, "YearMonth"] = date_col[valid_dates].dt.strftime("%Y-%m")
        
        # Fill NaN values for time features
        time_cols = ["Year", "Month", "Quarter", "Week", "YearMonth"]
        for col in time_cols:
            if col in df.columns:
                df[col] = df[col].fillna('' if col == "YearMonth" else 0)
    return df


def _calculate_derived_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if {"CharcoalSalesR", "CharcoalSaleskg"}.issubset(df.columns):
        df["CharcoalAvgPrice"] = np.where(
            df["CharcoalSaleskg"] > 0,
            df["CharcoalSalesR"] / df["CharcoalSaleskg"],
            0,
        )

    if {"WoodSalesR", "WoodSaleskg"}.issubset(df.columns):
        df["WoodAvgPrice"] = np.where(
            df["WoodSaleskg"] > 0,
            df["WoodSalesR"] / df["WoodSaleskg"],
            0,
        )

    if {"CharcoalproducedKgs", "Kilnsburned"}.issubset(df.columns):
        df["CharcoalPerKiln"] = np.where(
            df["Kilnsburned"] > 0, df["CharcoalproducedKgs"] / df["Kilnsburned"], 0
        )

    if {"CharcoalproducedKgs", "Hectaresclearedha"}.issubset(df.columns):
        df["CharcoalPerHectare"] = np.where(
            df["Hectaresclearedha"] > 0,
            df["CharcoalproducedKgs"] / df["Hectaresclearedha"],
            0,
        )

    revenue_columns = [
        "CharcoalSalesR",
        "WoodSalesR",
        "AnimalFeedSalesR",
        "PotatosSalesR",
        "BiocharSalesR",
    ]
    existing_revenue = [col for col in revenue_columns if col in df.columns]
    if existing_revenue:
        df["TotalProductionRevenue"] = df[existing_revenue].sum(axis=1)

    return df


def _add_primary_product(df: pd.DataFrame) -> pd.DataFrame:
    revenue_map: Dict[str, str] = {
        "Charcoal": "CharcoalSalesR",
        "Firewood": "WoodSalesR",
        "Animal Feed": "AnimalFeedSalesR",
        "Potatoes": "PotatosSalesR",
        "Biochar": "BiocharSalesR",
    }
    available = {label: col for label, col in revenue_map.items() if col in df.columns}
    if available:
        revenue_df = df[list(available.values())]
        df["PrimaryProduct"] = revenue_df.idxmax(axis=1).map(
            {col: label for label, col in available.items()}
        )
    return df


def _standardize_numeric_precision(df: pd.DataFrame) -> pd.DataFrame:
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    for column in numeric_columns:
        if any(keyword in column.lower() for keyword in ("kg", "hectare")):
            df[column] = df[column].round(2)
        elif any(keyword in column.lower() for keyword in ("price", "sales", "revenue")):
            df[column] = df[column].round(2)
    return df


def filter_data(df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
    """Apply filter dictionary to dataframe."""
    filtered = df.copy()

    if filters.get("start_date") and "Datestart" in filtered.columns:
        start_date = pd.to_datetime(filters["start_date"])
        # Ensure Datestart column is datetime and filter out NaT values
        date_col = pd.to_datetime(filtered["Datestart"], errors='coerce')
        valid_dates = date_col.notna()
        filtered = filtered[valid_dates & (date_col >= start_date)]
        
    if filters.get("end_date") and "Datestart" in filtered.columns:
        end_date = pd.to_datetime(filters["end_date"])
        # Ensure Datestart column is datetime and filter out NaT values
        date_col = pd.to_datetime(filtered["Datestart"], errors='coerce')
        valid_dates = date_col.notna()
        filtered = filtered[valid_dates & (date_col <= end_date)]
        
    if filters.get("provinces") and "Province" in filtered.columns:
        filtered = filtered[filtered["Province"].isin(filters["provinces"])]
    if filters.get("producers") and "Producer" in filtered.columns:
        filtered = filtered[filtered["Producer"].isin(filters["producers"])]
    if filters.get("product_type") and filters["product_type"] != "all":
        if "PrimaryProduct" in filtered.columns:
            filtered = filtered[filtered["PrimaryProduct"] == filters["product_type"]]

    search_term = filters.get("search_text")
    if search_term:
        search_columns = [
            col for col in ["Producer", "Province", "CharcoalClient", "WoodClient", "Comments"]
            if col in filtered.columns
        ]
        if search_columns:
            mask = filtered[search_columns].astype(str).apply(
                lambda series: series.str.contains(search_term, case=False, na=False)
            ).any(axis=1)
            filtered = filtered[mask]

    logger.info("Filtered dataset from %s to %s rows", len(df), len(filtered))
    return filtered

