"""
Business calculations for KPIs and aggregations.
"""

from __future__ import annotations

import logging
from typing import Dict, List

import pandas as pd

logger = logging.getLogger(__name__)


def calculate_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Compute KPI metrics from dataset."""
    kpis: Dict[str, float] = {}

    if "TotalSalesR" in df.columns:
        kpis["total_revenue"] = float(df["TotalSalesR"].sum())
        kpis["avg_revenue_per_record"] = float(df["TotalSalesR"].mean())

    if "CharcoalproducedKgs" in df.columns:
        kpis["total_charcoal_produced"] = float(df["CharcoalproducedKgs"].sum())

    if "WoodSaleskg" in df.columns:
        kpis["total_firewood_sold"] = float(df["WoodSaleskg"].sum())

    if "Hectaresclearedha" in df.columns:
        kpis["total_hectares_cleared"] = float(df["Hectaresclearedha"].sum())

    if "Kilnsburned" in df.columns:
        kpis["total_kilns_burned"] = float(df["Kilnsburned"].sum())

    if "Producer" in df.columns:
        kpis["unique_producers"] = float(df["Producer"].nunique())

    if "Province" in df.columns:
        kpis["unique_provinces"] = float(df["Province"].nunique())

    logger.info("Calculated KPI metrics: %s", list(kpis.keys()))
    return kpis


def calculate_aggregates(df: pd.DataFrame, group_by: str, agg_columns: List[str]) -> pd.DataFrame:
    """Aggregate values by group."""
    if group_by not in df.columns:
        logger.warning("Group-by column '%s' missing", group_by)
        return pd.DataFrame()
    existing = [col for col in agg_columns if col in df.columns]
    if not existing:
        logger.warning("No aggregatable columns found")
        return pd.DataFrame()
    return df.groupby(group_by)[existing].sum().reset_index()


def calculate_time_series(df: pd.DataFrame, metric: str, freq: str = "M") -> pd.DataFrame:
    """Generate resampled time-series aggregates."""
    if metric not in df.columns or "Datestart" not in df.columns:
        return pd.DataFrame()
    ts = df.set_index("Datestart")[metric].resample(freq).sum()
    return ts.reset_index()


def calculate_top_n(df: pd.DataFrame, group_col: str, value_col: str, n: int = 10) -> pd.DataFrame:
    """Return top N performers by value column."""
    if group_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()
    top = df.groupby(group_col)[value_col].sum().nlargest(n)
    return top.reset_index()


def calculate_growth_rate(df: pd.DataFrame, metric: str, period_col: str = "YearMonth") -> pd.DataFrame:
    """Compute period-over-period growth rates."""
    if period_col not in df.columns or metric not in df.columns:
        return pd.DataFrame()
    grouped = df.groupby(period_col)[metric].sum().reset_index()
    grouped["growth_rate"] = grouped[metric].pct_change().fillna(0) * 100
    return grouped


def calculate_summary_stats(df: pd.DataFrame, metric: str) -> Dict[str, float]:
    """Return summary statistics for metric."""
    if metric not in df.columns:
        return {}
    series = df[metric].dropna()
    if series.empty:
        return {}
    return {
        "count": float(series.count()),
        "sum": float(series.sum()),
        "mean": float(series.mean()),
        "median": float(series.median()),
        "std": float(series.std()),
        "min": float(series.min()),
        "max": float(series.max()),
    }

