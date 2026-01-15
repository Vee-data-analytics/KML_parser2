"""
KPI card components.
"""

from dash import html
import dash_bootstrap_components as dbc


def create_kpi_cards_grid(kpis):
    """Render KPI cards row."""
    cards = [
        _wrap_card(
            create_kpi_card(
                title="Total Revenue",
                value=kpis.get("total_revenue", 0),
                icon="💰",
                color="success",
                prefix="R",
            )
        ),
        _wrap_card(
            create_kpi_card(
                title="Charcoal Produced (kg)",
                value=kpis.get("total_charcoal_produced", 0),
                icon="🔥",
                color="primary",
            )
        ),
        _wrap_card(
            create_kpi_card(
                title="Firewood Sold (kg)",
                value=kpis.get("total_firewood_sold", 0),
                icon="🌲",
                color="info",
            )
        ),
        _wrap_card(
            create_kpi_card(
                title="Hectares Cleared",
                value=kpis.get("total_hectares_cleared", 0),
                icon="🌍",
                color="warning",
            )
        ),
    ]
    return dbc.Row(cards, className="g-3")


def _wrap_card(card):
    return dbc.Col(card, lg=3, md=6, sm=12)


def create_kpi_card(title, value, icon, color="primary", prefix=""):
    """Return single KPI card."""
    formatted = format_number(value, prefix=prefix)
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(
                    [
                        html.Span(icon, className="fs-1 me-2"),
                        html.Span(title, className="text-muted"),
                    ],
                    className="d-flex align-items-center mb-2",
                ),
                html.H2(formatted, className=f"text-{color}"),
            ]
        ),
        className="h-100",
    )


def format_number(value, prefix=""):
    """Format numeric values for display."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if number >= 1_000_000:
        return f"{prefix}{number / 1_000_000:.2f}M"
    if number >= 1_000:
        return f"{prefix}{number / 1_000:.1f}K"
    return f"{prefix}{number:,.2f}"

