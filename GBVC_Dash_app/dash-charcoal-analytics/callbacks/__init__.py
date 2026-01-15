"""Dash callback registration."""

from .data_callbacks import register_data_callbacks
from .filter_callbacks import register_filter_callbacks
from .graph_callbacks import register_graph_callbacks
from .export_callbacks import register_export_callbacks


def register_callbacks(app, cache):
    """Register all callback modules."""
    register_data_callbacks(app, cache)
    register_filter_callbacks(app)
    register_graph_callbacks(app)
    register_export_callbacks(app)

