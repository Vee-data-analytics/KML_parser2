"""
Pie chart plotting helpers.
"""

import plotly.express as px
import plotly.graph_objects as go


def create_pie_chart(df, values_col, names_col, title, hole=0.0):
    """Return pie or donut chart."""
    if df.empty or values_col not in df.columns or names_col not in df.columns:
        return _empty_figure("No data available")
    filtered = df[df[values_col] > 0]
    if filtered.empty:
        return _empty_figure("No positive values to display")
    fig = px.pie(
        filtered,
        values=values_col,
        names=names_col,
        hole=hole,
        title=title,
    )
    fig.update_traces(textinfo="percent+label")
    fig.update_layout(template="plotly_white", height=400)
    return fig


def _empty_figure(message: str):
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=18, color="gray"),
    )
    fig.update_layout(template="plotly_white", height=350)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig

