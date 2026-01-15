"""
Time series plotting helpers.
"""

import plotly.express as px
import plotly.graph_objects as go


def create_time_series_graph(df, x_col, y_col, title, color_col=None):
    """Return line chart for time series."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return _empty_figure("No data available")

    fig = px.line(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        markers=True,
        title=title,
    )
    fig.update_layout(
        hovermode="x unified",
        template="plotly_white",
        height=400,
        xaxis_title=_format_label(x_col),
        yaxis_title=_format_label(y_col),
    )
    fig.update_traces(line=dict(width=2))
    return fig


def _format_label(name: str) -> str:
    return name.replace("_", " ").title()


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

