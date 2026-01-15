"""
Charcoal & Agricultural Production Analytics Dashboard.
"""

from __future__ import annotations

import logging

import dash
import dash_bootstrap_components as dbc

from callbacks import register_callbacks
from components import create_layout
from config.settings import Settings
from data.cache_manager import init_cache

logging.basicConfig(
    level=Settings.LOG_LEVEL,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

external_stylesheets = [dbc.themes.BOOTSTRAP]

app = dash.Dash(
    __name__,
    title="Charcoal Analytics Dashboard",
    external_stylesheets=external_stylesheets,
    suppress_callback_exceptions=True,
    update_title="Loading...",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)

cache = init_cache(app)

app.layout = create_layout()

register_callbacks(app, cache)

server = app.server


def main():
    """Entrypoint for running the development server."""
    try:
        Settings.validate()
    except ValueError as exc:
        logger.warning("Configuration validation warning: %s", exc)
    logger.info("Starting Dash app on %s:%s (debug=%s)", Settings.HOST, Settings.PORT, Settings.DEBUG)
    app.run_server(debug=Settings.DEBUG, host=Settings.HOST, port=Settings.PORT)


if __name__ == "__main__":
    main()

