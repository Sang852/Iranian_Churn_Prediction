"""TODO: kiểm tra scaler chỉ được fit trên train."""
"""Kiểm tra tiền xử lý: đúng cột, chưa fit sẵn, chỉ học từ train."""
import numpy as np
import pandas as pd
import pytest
from sklearn.exceptions import NotFittedError

from src.features import (
    FEATURE_COLS, NUMERIC_COLS, build_preprocessor, split_features_target)

train_df = pd.read_csv("data/processed/train.csv")
test_df = pd.read_csv("data/processed/test.csv")


def test_target_and_dropped_columns_are_not_features():
    for col in ["Churn", "Age", "Customer Value"]:
        assert col not in FEATURE_COLS


def test_preprocessor_is_not_fitted():
    X_train, _ = split_features_target(train_df)
    with pytest.raises(NotFittedError):
        build_preprocessor().transform(X_train)


def test_scaler_learns_only_from_train():
    X_train, _ = split_features_target(train_df)
    X_test, _ = split_features_target(test_df)
    preprocessor = build_preprocessor().fit(X_train)
    preprocessor.transform(X_test)

    scaler = preprocessor.named_transformers_["numeric"]
    assert np.allclose(scaler.mean_, X_train[NUMERIC_COLS].mean())
