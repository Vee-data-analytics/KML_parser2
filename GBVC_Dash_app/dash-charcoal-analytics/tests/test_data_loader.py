"""Tests for data loader utilities."""

from __future__ import annotations

from data.loader import DataLoader, load_and_process_data


def test_load_and_process_data(monkeypatch, sample_dataframe):
    def mock_load(self):
        return sample_dataframe.copy()

    monkeypatch.setattr(DataLoader, "load_data", mock_load)
    processed = load_and_process_data()
    assert not processed.empty
    assert "PrimaryProduct" in processed.columns

