"""
Filter card components.
"""

from datetime import datetime, timedelta

from dash import dcc, html
import dash_bootstrap_components as dbc


def create_filters():
    """Return filter card layout."""
    default_start = (datetime.utcnow() - timedelta(days=365)).date()
    default_end = datetime.utcnow().date()

    return dbc.Card(
        [
            dbc.CardHeader(html.H5("Filters", className="mb-0")),
            dbc.CardBody(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Label("Date Range", className="fw-bold"),
                                    dcc.DatePickerRange(
                                        id="date-range-filter",
                                        start_date=default_start,
                                        end_date=default_end,
                                        display_format="YYYY-MM-DD",
                                    ),
                                ],
                                lg=3,
                                md=6,
                                sm=12,
                            ),
                            dbc.Col(
                                [
                                    html.Label("Province", className="fw-bold"),
                                    dcc.Dropdown(
                                        id="province-filter",
                                        multi=True,
                                        placeholder="All Provinces",
                                    ),
                                ],
                                lg=3,
                                md=6,
                                sm=12,
                            ),
                            dbc.Col(
                                [
                                    html.Label("Producer", className="fw-bold"),
                                    dcc.Dropdown(
                                        id="producer-filter",
                                        multi=True,
                                        placeholder="All Producers",
                                    ),
                                ],
                                lg=3,
                                md=6,
                                sm=12,
                            ),
                            dbc.Col(
                                [
                                    html.Label("Product Type", className="fw-bold"),
                                    dcc.Dropdown(
                                        id="product-type-filter",
                                        options=[
                                            {"label": "All Products", "value": "all"},
                                            {"label": "Charcoal", "value": "Charcoal"},
                                            {"label": "Firewood", "value": "Firewood"},
                                            {"label": "Animal Feed", "value": "Animal Feed"},
                                            {"label": "Potatoes", "value": "Potatoes"},
                                            {"label": "Biochar", "value": "Biochar"},
                                        ],
                                        value="all",
                                        clearable=False,
                                    ),
                                ],
                                lg=3,
                                md=6,
                                sm=12,
                            ),
                        ],
                        className="g-3",
                    ),
                    html.Hr(),
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Label("Search", className="fw-bold"),
                                    dbc.Input(
                                        id="search-filter",
                                        placeholder="Search producer, client, or comments",
                                    ),
                                ],
                                lg=6,
                                md=8,
                                sm=12,
                            ),
                            dbc.Col(
                                dbc.Button(
                                    "Reset",
                                    id="reset-filters-button",
                                    color="secondary",
                                    outline=True,
                                    className="w-100",
                                ),
                                lg=3,
                                md=4,
                                sm=6,
                                className="d-grid gap-2",
                            ),
                            dbc.Col(
                                dbc.Button(
                                    "Apply",
                                    id="apply-filters-button",
                                    color="primary",
                                    className="w-100",
                                ),
                                lg=3,
                                md=4,
                                sm=6,
                                className="d-grid gap-2",
                            ),
                        ],
                        className="g-3 align-items-end",
                    ),
                ]
            ),
        ],
        className="shadow-sm",
    )

