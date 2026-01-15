"""
Callbacks powering visualizations and tab content.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

import pandas as pd
from dash import Input, Output, State, callback
import dash.exceptions

from components.graphs import (
    create_time_series_graph,
    create_stacked_bar_chart,
    create_horizontal_bar_chart,
    create_pie_chart,
)
from components.tables import format_table_columns
from components.layout import (
    render_overview_tab,
    render_sales_tab,
    render_production_tab,
    render_land_tab,
    render_data_tab,
)
from utils.calculations import calculate_time_series

logger = logging.getLogger(__name__)


def register_graph_callbacks(app) -> None:
    """Register callbacks for dynamic graphs and tab switching."""

    @app.callback(
        Output("tab-content", "children"),
        Input("tabs", "active_tab"),
        prevent_initial_call=False,
    )
    def switch_tab(active_tab: str):
        mapping = {
            "tab-overview": render_overview_tab,
            "tab-sales": render_sales_tab,
            "tab-production": render_production_tab,
            "tab-land": render_land_tab,
            "tab-data": render_data_tab,
        }
        return mapping.get(active_tab, render_overview_tab)()

    @app.callback(
        Output("sales-trend", "figure", allow_duplicate=True),
        Output("sales-top-producers", "figure", allow_duplicate=True),
        Output("sales-by-province", "figure", allow_duplicate=True),
        Output("sales-price-trend", "figure", allow_duplicate=True),
        Input("tabs", "active_tab"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def trigger_sales_update_on_tab_switch(active_tab, data_payload):
        if active_tab != "tab-sales":
            raise dash.exceptions.PreventUpdate
        
        df = _deserialize_dataframe(data_payload)
        if df.empty:
            empty_figures = [_empty_figure()] * 4
            return empty_figures

        df = df.sort_values("Datestart")
        revenue_ts = calculate_time_series(df, "TotalSalesR", freq="M")
        sales_trend = create_time_series_graph(
            revenue_ts, "Datestart", "TotalSalesR", "Sales Trend"
        )

        top_producers_df = df.groupby("Producer", dropna=True)["TotalSalesR"].sum().reset_index()
        producers_fig = create_horizontal_bar_chart(
            top_producers_df, "TotalSalesR", "Producer", "Top Producers by Revenue"
        )

        province_df = df.groupby("Province", dropna=True)["TotalSalesR"].sum().reset_index()
        province_fig = create_horizontal_bar_chart(
            province_df, "TotalSalesR", "Province", "Revenue by Province"
        )

        price_fig = _build_price_trend(df)

        return sales_trend, producers_fig, province_fig, price_fig

    @app.callback(
        Output("overview-time-series", "figure"),
        Output("overview-stacked-revenue", "figure"),
        Output("overview-pie-revenue", "figure"),
        Input("filtered-data-store", "data"),
        State("filtered-data-store", "data"),
        prevent_initial_call=False,
    )
    def update_overview_graphs(data_payload, _state_payload):
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            empty_figures = [_empty_figure()] * 3
            return empty_figures

        df = df.sort_values("Datestart")

        revenue_ts = calculate_time_series(df, "TotalSalesR", freq="M")
        overview_ts_fig = create_time_series_graph(
            revenue_ts, "Datestart", "TotalSalesR", "Total Revenue Over Time"
        )

        stacked_df, revenue_labels = _build_revenue_stack(df)
        stacked_fig = create_stacked_bar_chart(
            stacked_df, "YearMonth", revenue_labels, "Revenue by Product Category"
        )

        pie_df = _build_revenue_pie(stacked_df, revenue_labels)
        pie_fig = create_pie_chart(
            pie_df, "Revenue", "Category", "Revenue Contribution", hole=0.4
        )

        return overview_ts_fig, stacked_fig, pie_fig

    @app.callback(
        Output("sales-trend", "figure"),
        Output("sales-top-producers", "figure"),
        Output("sales-by-province", "figure"),
        Output("sales-price-trend", "figure"),
        Input("filtered-data-store", "data"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def update_sales_graphs(data_payload, _state_payload):
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            empty_figures = [_empty_figure()] * 4
            return empty_figures

        df = df.sort_values("Datestart")

        revenue_ts = calculate_time_series(df, "TotalSalesR", freq="M")
        sales_trend = create_time_series_graph(
            revenue_ts, "Datestart", "TotalSalesR", "Sales Trend"
        )

        top_producers_df = df.groupby("Producer", dropna=True)["TotalSalesR"].sum().reset_index()
        producers_fig = create_horizontal_bar_chart(
            top_producers_df, "TotalSalesR", "Producer", "Top Producers by Revenue"
        )

        province_df = df.groupby("Province", dropna=True)["TotalSalesR"].sum().reset_index()
        province_fig = create_horizontal_bar_chart(
            province_df, "TotalSalesR", "Province", "Revenue by Province"
        )

        price_fig = _build_price_trend(df)

        return sales_trend, producers_fig, province_fig, price_fig

    @app.callback(
        Output("production-volume", "figure"),
        Output("production-kiln-efficiency", "figure"),
        Output("production-mix", "figure"),
        Output("production-top-producers", "figure"),
        Input("filtered-data-store", "data"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def update_production_graphs(data_payload, _state_payload):
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            empty_figures = [_empty_figure()] * 4
            return empty_figures

        df = df.sort_values("Datestart")

        production_ts = calculate_time_series(df, "CharcoalproducedKgs", freq="M")
        production_volume_fig = create_time_series_graph(
            production_ts, "Datestart", "CharcoalproducedKgs", "Charcoal Production Over Time"
        )

        kiln_fig = _build_kiln_efficiency(df)
        production_mix_fig = _build_production_mix(df)
        production_top_fig = _build_top_production(df)

        return production_volume_fig, kiln_fig, production_mix_fig, production_top_fig

    @app.callback(
        Output("land-time-series", "figure"),
        Output("land-by-province", "figure"),
        Output("land-efficiency", "figure"),
        Input("filtered-data-store", "data"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def update_land_graphs(data_payload, _state_payload):
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            empty_figures = [_empty_figure()] * 3
            return empty_figures

        df = df.sort_values("Datestart")

        land_ts = calculate_time_series(df, "Hectaresclearedha", freq="M")
        land_ts_fig = create_time_series_graph(
            land_ts, "Datestart", "Hectaresclearedha", "Hectares Cleared Over Time"
        )

        land_province_df = df.groupby("Province", dropna=True)["Hectaresclearedha"].sum().reset_index()
        land_by_province_fig = create_horizontal_bar_chart(
            land_province_df, "Hectaresclearedha", "Province", "Land Use by Province"
        )

        land_efficiency_fig = _build_land_efficiency(df)

        return land_ts_fig, land_by_province_fig, land_efficiency_fig

    @app.callback(
        Output("main-data-table", "data"),
        Output("main-data-table", "columns"),
        Input("filtered-data-store", "data"),
        State("filtered-data-store", "data"),
        prevent_initial_call=True,
    )
    def update_data_table(data_payload, _state_payload):
        df = _deserialize_dataframe(data_payload)

        if df.empty:
            return [], []

        table_df = df.sort_values("Datestart", ascending=False)
        table_data = table_df.to_dict("records")
        table_columns = format_table_columns(table_df)

        return table_data, table_columns


def _deserialize_dataframe(data_payload: Dict[str, Any]) -> pd.DataFrame:
    if not data_payload or data_payload.get("data") is None:
        return pd.DataFrame()
    try:
        return pd.read_json(data_payload["data"], orient="split", convert_dates=True)
    except ValueError as exc:
        logger.error("Unable to parse filtered dataframe: %s", exc)
        return pd.DataFrame()


def _build_revenue_stack(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    revenue_map = {
        "Charcoal Revenue": "CharcoalSalesR",
        "Firewood Revenue": "WoodSalesR",
        "Animal Feed Revenue": "AnimalFeedSalesR",
        "Potatoes Revenue": "PotatosSalesR",
        "Biochar Revenue": "BiocharSalesR",
    }
    available = {label: col for label, col in revenue_map.items() if col in df.columns}
    if not available:
        return pd.DataFrame(columns=["YearMonth"]), []

    agg = df.groupby("YearMonth")[list(available.values())].sum().reset_index()
    agg = agg.rename(columns={v: k for k, v in available.items()})
    return agg, list(available.keys())


def _build_revenue_pie(stacked_df: pd.DataFrame, revenue_labels: List[str]) -> pd.DataFrame:
    if stacked_df.empty or not revenue_labels:
        return pd.DataFrame(columns=["Category", "Revenue"])
    totals = stacked_df[revenue_labels].sum()
    return pd.DataFrame({"Category": totals.index, "Revenue": totals.values})


def _build_price_trend(df: pd.DataFrame):
    if "CharcoalAvgPrice" not in df.columns:
        return _empty_figure()
    price_series = (
        df.set_index("Datestart")["CharcoalAvgPrice"]
        .replace([float("inf"), float("-inf")], pd.NA)
        .dropna()
    )
    if price_series.empty:
        return _empty_figure()
    price_df = price_series.resample("M").mean().reset_index()
    return create_time_series_graph(
        price_df, "Datestart", "CharcoalAvgPrice", "Average Charcoal Price"
    )


def _build_kiln_efficiency(df: pd.DataFrame):
    if "CharcoalPerKiln" not in df.columns:
        return _empty_figure()
    kiln_series = df.set_index("Datestart")["CharcoalPerKiln"].replace(0, pd.NA).dropna()
    if kiln_series.empty:
        return _empty_figure()
    kiln_df = kiln_series.resample("M").mean().reset_index()
    return create_time_series_graph(
        kiln_df, "Datestart", "CharcoalPerKiln", "Average Charcoal per Kiln"
    )


def _build_production_mix(df: pd.DataFrame):
    mix_cols = {
        "Charcoal Produced (kg)": "CharcoalproducedKgs",
        "Wood Sales (kg)": "WoodSaleskg",
        "Animal Feed Produced (kg)": "AnimalFeedProducedKgs",
        "Potatoes Produced (kg)": "PotatosProducedKgs",
        "Biochar Produced (kg)": "BiocharProduedKgs",
    }
    available = {label: col for label, col in mix_cols.items() if col in df.columns}
    if not available:
        return _empty_figure()
    agg = df.groupby("YearMonth")[list(available.values())].sum().reset_index()
    agg = agg.rename(columns={v: k for k, v in available.items()})
    return create_stacked_bar_chart(
        agg, "YearMonth", list(available.keys()), "Production Mix"
    )


def _build_top_production(df: pd.DataFrame):
    if "CharcoalproducedKgs" not in df.columns:
        return _empty_figure()
    prod_df = df.groupby("Producer", dropna=True)["CharcoalproducedKgs"].sum().reset_index()
    return create_horizontal_bar_chart(
        prod_df, "CharcoalproducedKgs", "Producer", "Top Producers by Volume"
    )


def _build_land_efficiency(df: pd.DataFrame):
    if "CharcoalPerHectare" not in df.columns:
        return _empty_figure()
    efficiency_df = (
        df.groupby("Province", dropna=True)["CharcoalPerHectare"]
        .mean()
        .reset_index()
    )
    return create_horizontal_bar_chart(
        efficiency_df, "CharcoalPerHectare", "Province", "Charcoal per Hectare"
    )


def _empty_figure():
    # Defer to pie chart helper for consistent messaging
    return create_pie_chart(pd.DataFrame(), "Value", "Label", "No Data")

