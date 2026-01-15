"""
Callbacks related to exporting data.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd
from dash import Input, Output, State, callback
from dash import no_update

from utils.export import prepare_export_dataframe, export_to_csv, get_export_columns

logger = logging.getLogger(__name__)


def register_export_callbacks(app) -> None:
    """Register download/export callbacks."""

    @app.callback(
        Output("download-csv", "data"),
        Input("export-csv-button", "n_clicks"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def export_filtered_csv(n_clicks, data_payload):
        if not n_clicks:
            return no_update
        df = _deserialize_dataframe(data_payload)
        if df.empty:
            logger.warning("CSV export requested with empty dataset")
            return no_update
        export_df = prepare_export_dataframe(df, get_export_columns())
        csv_content = export_to_csv(export_df)
        return dict(content=csv_content, filename="filtered_data.csv")


def _deserialize_dataframe(data_payload: Dict[str, Any]) -> pd.DataFrame:
    if not data_payload or data_payload.get("data") is None:
        return pd.DataFrame()
    try:
        return pd.read_json(data_payload["data"], orient="split", convert_dates=True)
    except ValueError as exc:
        logger.error("Failed to deserialize data for export: %s", exc)
        return pd.DataFrame()

