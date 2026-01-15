"""Basic sanity checks for the Dash app."""

from __future__ import annotations

from app import app


def test_app_layout_exists():
    assert app.layout is not None

