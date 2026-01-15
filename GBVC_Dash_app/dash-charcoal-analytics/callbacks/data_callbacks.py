"""
Callbacks responsible for loading and storing data.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Callable

import pandas as pd
from dash import Input, Output, callback, ctx, no_update

from config.settings import Settings
from data.loader import load_and_process_data

logger = logging.getLogger(__name__)


def register_data_callbacks(app, cache) -> None:
    """Register callbacks that load data into dcc.Store components."""
    loader = _build_loader(cache)

    @app.callback(
        Output("data-store", "data"),
        Output("loading-output", "children"),
        Input("interval-component", "n_intervals"),
        Input("refresh-button", "n_clicks"),
        prevent_initial_call=False,
    )
    def refresh_data(_interval, _n_clicks):
        trigger = ctx.triggered_id or "initial"
        logger.info("Refreshing dataset via trigger '%s'", trigger)

        try:
            df = loader()
        except Exception as exc:  # pylint: disable=broad-except
            logger.exception("Failed to load dataset: %s", exc)
            return {"data": None, "error": str(exc)}, _format_timestamp("Load failed")

        payload = {"data": _serialize_dataframe(df), "error": None}
        return payload, _format_timestamp("Last refreshed")


def _build_loader(cache) -> Callable[[], pd.DataFrame]:
    def _loader():
        return load_and_process_data()

    if cache:
        logger.info("Applying cache memoization to data loader")
        return cache.memoize(timeout=Settings.CACHE_DEFAULT_TIMEOUT)(_loader)  # type: ignore[attr-defined]
    return _loader


def _serialize_dataframe(df: pd.DataFrame) -> str:
    return df.to_json(date_format="iso", orient="split")


def _format_timestamp(prefix: str) -> str:
    return f"{prefix}: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%SZ')}"

