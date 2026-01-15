"""
Dashboard layout definitions.
"""

from dash import dcc, html
import dash_bootstrap_components as dbc

from config.settings import Settings


def create_layout():
    """Return root layout for Dash app."""
    return dbc.Container(
        [
            create_header(),
            html.Hr(),
            dcc.Interval(
                id="interval-component",
                interval=Settings.AUTO_REFRESH_INTERVAL,
                n_intervals=0,
                disabled=not Settings.AUTO_REFRESH_ENABLED,
            ),
            dcc.Store(id="data-store"),
            dcc.Store(id="filtered-data-store"),
            dbc.Row(dbc.Col(create_filters_card(), width=12), className="mb-4"),
            html.Div(id="kpi-cards-container"),
            html.Hr(),
            dbc.Tabs(
                id="tabs",
                active_tab="tab-overview",
                children=[
                    dbc.Tab(label="Overview", tab_id="tab-overview"),
                    dbc.Tab(label="Sales Analysis", tab_id="tab-sales"),
                    dbc.Tab(label="Production Analysis", tab_id="tab-production"),
                    dbc.Tab(label="Land Use", tab_id="tab-land"),
                    dbc.Tab(label="Data Table", tab_id="tab-data"),
                ],
            ),
            html.Div(id="tab-content", className="mt-4"),
            dcc.Loading(id="loading-overlay", type="default", children=html.Div(id="loading-output")),
            create_footer(),
        ],
        fluid=True,
        className="p-4",
    )


def create_header():
    """App header with title and refresh button."""
    return dbc.Row(
        [
            dbc.Col(
                [
                    html.H1("Charcoal & Agricultural Production Analytics", className="text-primary mb-2"),
                    html.P(
                        "Interactive insights across production, sales, and land-use performance.",
                        className="text-muted",
                    ),
                ],
                width=8,
            ),
            dbc.Col(
                dbc.Button("Refresh Data", id="refresh-button", color="primary", className="float-end mt-2"),
                width=4,
            ),
        ]
    )


def create_filters_card():
    """Encapsulate filters in card for layout."""
    from .filters import create_filters  # Local import to avoid circular deps

    return create_filters()


def create_footer():
    """Footer with copy."""
    return html.Footer(
        [
            html.Hr(),
            html.P(
                "© 2025 Charcoal Analytics Dashboard • Auto-refresh configurable via Settings",
                className="text-muted text-center",
            ),
        ],
        className="mt-5",
    )


def render_overview_tab():
    """Overview tab layout placeholder; figures rendered via callbacks."""
    return dbc.Container(
        [
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Revenue Over Time"),
                            dbc.CardBody(dcc.Graph(id="overview-time-series")),
                        ]
                    ),
                    width=12,
                ),
                className="mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Revenue by Category"),
                                dbc.CardBody(dcc.Graph(id="overview-stacked-revenue")),
                            ]
                        ),
                        width=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Sales Contribution"),
                                dbc.CardBody(dcc.Graph(id="overview-pie-revenue")),
                            ]
                        ),
                        width=6,
                    ),
                ]
            ),
        ],
        fluid=True,
    )


def render_sales_tab():
    """Sales tab layout."""
    return dbc.Container(
        [
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Sales Trend"),
                            dbc.CardBody(dcc.Graph(id="sales-trend")),
                        ]
                    )
                ),
                className="mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Top Producers (Revenue)"),
                                dbc.CardBody(dcc.Graph(id="sales-top-producers")),
                            ]
                        ),
                        width=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Revenue by Province"),
                                dbc.CardBody(dcc.Graph(id="sales-by-province")),
                            ]
                        ),
                        width=6,
                    ),
                ],
                className="mb-4",
            ),
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Price Trends"),
                            dbc.CardBody(dcc.Graph(id="sales-price-trend")),
                        ]
                    ),
                    width=12,
                )
            ),
        ],
        fluid=True,
    )


def render_production_tab():
    """Production tab layout."""
    return dbc.Container(
        [
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Production Volume Over Time"),
                            dbc.CardBody(dcc.Graph(id="production-volume")),
                        ]
                    ),
                    width=12,
                ),
                className="mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Charcoal per Kiln"),
                                dbc.CardBody(dcc.Graph(id="production-kiln-efficiency")),
                            ]
                        ),
                        width=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Production Mix"),
                                dbc.CardBody(dcc.Graph(id="production-mix")),
                            ]
                        ),
                        width=6,
                    ),
                ],
                className="mb-4",
            ),
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Top Producers (Volume)"),
                            dbc.CardBody(dcc.Graph(id="production-top-producers")),
                        ]
                    )
                )
            ),
        ],
        fluid=True,
    )


def render_land_tab():
    """Land use tab layout."""
    return dbc.Container(
        [
            dbc.Row(
                dbc.Col(
                    dbc.Card(
                        [
                            dbc.CardHeader("Hectares Cleared Over Time"),
                            dbc.CardBody(dcc.Graph(id="land-time-series")),
                        ]
                    )
                ),
                className="mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Land Use by Province"),
                                dbc.CardBody(dcc.Graph(id="land-by-province")),
                            ]
                        ),
                        width=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("Charcoal per Hectare"),
                                dbc.CardBody(dcc.Graph(id="land-efficiency")),
                            ]
                        ),
                        width=6,
                    ),
                ]
            ),
        ],
        fluid=True,
    )


def render_data_tab():
    """Data table tab layout with export controls."""
    from .tables import create_data_table  # Local import to keep modules light

    return dbc.Container(
        [
            dbc.Row(
                dbc.Col(
                    [
                        dbc.Button(
                            "Export Filtered CSV",
                            id="export-csv-button",
                            color="success",
                            className="mb-3",
                        ),
                        dcc.Download(id="download-csv"),
                        html.Div(create_data_table()),
                    ]
                )
            )
        ],
        fluid=True,
    )

