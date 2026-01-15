"""
Bar chart plotting helpers.
"""

import plotly.graph_objects as go


def create_stacked_bar_chart(df, x_col, y_cols, title):
    """Create stacked bar chart."""
    if df.empty or x_col not in df.columns:
        return _empty_figure("No data available")

    fig = go.Figure()
    for col in y_cols:
        if col in df.columns:
            fig.add_bar(x=df[x_col], y=df[col], name=_format_label(col))
    fig.update_layout(
        barmode="stack",
        title=title,
        template="plotly_white",
        height=400,
        xaxis_title=_format_label(x_col),
        yaxis_title="Value",
    )
    return fig


def create_horizontal_bar_chart(df, x_col, y_col, title, top_n=10):
    """Render horizontal bar chart showing rankings."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return _empty_figure("No data available")

    sliced = df.nlargest(top_n, x_col)
    fig = go.Figure()
    fig.add_bar(
        x=sliced[x_col],
        y=sliced[y_col],
        orientation="h",
        text=sliced[x_col],
        textposition="outside",
    )
    fig.update_layout(
        title=title,
        template="plotly_white",
        height=max(350, top_n * 30),
        xaxis_title=_format_label(x_col),
        yaxis_title=_format_label(y_col),
        yaxis=dict(categoryorder="total ascending"),
    )
    return fig


def _format_label(label: str) -> str:
    return label.replace("_", " ").title()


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

