"""
Callbacks related to filtering and KPI computation.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import pandas as pd
from dash import Input, Output, State, callback, ctx, no_update
import dash_bootstrap_components as dbc

from components import create_kpi_cards_grid
from utils.calculations import calculate_kpis
from utils.processing import filter_data
from utils.validation import validate_date_range

logger = logging.getLogger(__name__)


def register_filter_callbacks(app) -> None:
    """Register callbacks handling filter interactions."""

    @app.callback(
        Output("province-filter", "options"),
        Output("producer-filter", "options"),
        Input("data-store", "data"),
        prevent_initial_call=False,
    )
    def populate_filter_options(data_payload):
        df = _deserialize_dataframe(data_payload)
        if df.empty:
            return [], []
        provinces = sorted(filter(None, df.get("Province", pd.Series()).unique()))
        producers = sorted(filter(None, df.get("Producer", pd.Series()).unique()))
        return (
            [{"label": prov, "value": prov} for prov in provinces],
            [{"label": prod, "value": prod} for prod in producers],
        )

    @app.callback(
        Output("filtered-data-store", "data"),
        Output("kpi-cards-container", "children"),
        Output("province-filter", "value"),
        Output("producer-filter", "value"),
        Output("product-type-filter", "value"),
        Output("search-filter", "value"),
        Input("data-store", "data"),
        Input("apply-filters-button", "n_clicks"),
        Input("reset-filters-button", "n_clicks"),
        State("date-range-filter", "start_date"),
        State("date-range-filter", "end_date"),
        State("province-filter", "value"),
        State("producer-filter", "value"),
        State("product-type-filter", "value"),
        State("search-filter", "value"),
        prevent_initial_call=False,
    )
    def update_filtered_store(
        data_payload,
        _apply_clicks,
        _reset_clicks,
        start_date,
        end_date,
        provinces,
        producers,
        product_type,
        search_text,
    ):
        trigger = ctx.triggered_id or "initial"
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            message = data_payload.get("error") if isinstance(data_payload, dict) else "No data available"
            alert = dbc.Alert(message, color="warning", className="mb-3")
            return {"data": None, "error": message}, alert, [], [], "all", ""

        if trigger == "reset-filters-button":
            filtered_df = df
            kpi_children = create_kpi_cards_grid(calculate_kpis(filtered_df))
            payload = {"data": _serialize_dataframe(filtered_df), "error": None}
            return payload, kpi_children, [], [], "all", ""

        # Normal apply or initial render
        start_date, end_date = validate_date_range(start_date, end_date)
        filters = {
            "start_date": start_date,
            "end_date": end_date,
            "provinces": provinces,
            "producers": producers,
            "product_type": product_type,
            "search_text": search_text,
        }
        filtered_df = filter_data(df, filters)
        payload = {"data": _serialize_dataframe(filtered_df), "error": None}
        kpi_children = create_kpi_cards_grid(calculate_kpis(filtered_df))

        # Preserve input values when apply is pressed
        if trigger in ("apply-filters-button", "data-store"):
            return (
                payload,
                kpi_children,
                no_update,
                no_update,
                no_update,
                no_update,
            )

        return payload, kpi_children, provinces, producers, product_type, search_text


def _deserialize_dataframe(data_payload: Optional[Dict[str, Any]]) -> pd.DataFrame:
    if not data_payload or data_payload.get("data") is None:
        return pd.DataFrame()
    try:
        return pd.read_json(data_payload["data"], orient="split", convert_dates=True)
    except ValueError as exc:
        logger.error("Failed to deserialize dataframe: %s", exc)
        return pd.DataFrame()


def _serialize_dataframe(df: pd.DataFrame) -> str:
    return df.to_json(date_format="iso", orient="split")

