"""Tests for data processing utilities."""

from __future__ import annotations

from utils.processing import process_data


def test_process_data_adds_primary_product(sample_dataframe):
    processed = process_data(sample_dataframe)
    assert "PrimaryProduct" in processed.columns
    assert processed["PrimaryProduct"].notna().any()


def test_process_data_adds_time_features(sample_dataframe):
    processed = process_data(sample_dataframe)
    assert {"Year", "Month", "YearMonth"}.issubset(processed.columns)

