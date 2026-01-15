"""Tests for validation helpers."""

from __future__ import annotations

import pandas as pd

from utils.validation import validate_data


def test_validate_data_drops_invalid_dates(sample_dataframe):
    df = sample_dataframe.copy()
    df.loc[0, "Datestart"] = "invalid-date"
    validated = validate_data(df)
    assert len(validated) == len(df) - 1


def test_validate_data_numeric_coercion(sample_dataframe):
    df = sample_dataframe.copy()
    df.loc[1, "CharcoalproducedKgs"] = "not-a-number"
    validated = validate_data(df)
    assert validated.loc[validated.index[0], "CharcoalproducedKgs"] >= 0

