"""Pytest fixtures for dashboard tests."""

from __future__ import annotations

import pandas as pd
import pytest


@pytest.fixture(scope="session")
def sample_dataframe() -> pd.DataFrame:
    """Load the synthetic sample dataset."""
    return pd.read_csv("tests/fixtures/sample_data.csv", parse_dates=["Datestart"])

