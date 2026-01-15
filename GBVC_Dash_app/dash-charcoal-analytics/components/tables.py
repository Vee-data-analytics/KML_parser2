"""
Data table components.
"""

from dash import dash_table


def create_data_table():
    """Return Dash DataTable configured for app."""
    return dash_table.DataTable(
        id="main-data-table",
        columns=[],
        data=[],
        page_size=25,
        page_action="native",
        sort_action="native",
        sort_mode="multi",
        filter_action="native",
        style_table={"overflowX": "auto"},
        style_cell={
            "textAlign": "left",
            "padding": "8px",
            "fontFamily": "Arial, sans-serif",
            "fontSize": "14px",
        },
        style_header={
            "backgroundColor": "#f8f9fa",
            "fontWeight": "bold",
            "borderBottom": "2px solid #dee2e6",
        },
        style_data_conditional=[
            {"if": {"row_index": "odd"}, "backgroundColor": "#f8f9fa"},
        ],
        export_format="csv",
        export_headers="display",
    )


def format_table_columns(df):
    """Convert dataframe columns to Dash table schema."""
    columns = []
    for col in df.columns:
        col_def = {"name": _format_column_name(col), "id": col}
        if df[col].dtype in ("float64", "int64"):
            col_def["type"] = "numeric"
            col_def["format"] = {"specifier": ",.2f"}
        columns.append(col_def)
    return columns


def _format_column_name(name: str) -> str:
    formatted = name.replace("_", " ").title()
    formatted = formatted.replace("Kgs", "kg").replace("Kg", "kg").replace("R", "(R)")
    return formatted

