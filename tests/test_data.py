"""
    TODO: kiểm tra đủ cột; train, test không có dòng chung.
    Chạy: python -m pytest tests/test_data.py
"""

"""Kiểm tra dữ liệu: đủ cột; train, test không có dòng chung."""
import pandas as pd
import pytest

train_df = pd.read_csv("data/processed/train.csv")
test_df = pd.read_csv("data/processed/test.csv")


def test_has_expected_columns():
    assert train_df.shape[1] == 14
    assert list(train_df.columns) == list(test_df.columns)


def test_no_missing_values():
    assert train_df.isnull().sum().sum() == 0
    assert test_df.isnull().sum().sum() == 0


def test_no_overlap_between_train_and_test():
    overlap = train_df.merge(test_df, how="inner")
    assert len(overlap) == 0


def test_churn_rate_is_similar():
    difference = abs(train_df["Churn"].mean() - test_df["Churn"].mean())
    assert difference < 0.01