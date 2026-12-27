"""Định nghĩa các bước tiền xử lý. File này KHÔNG gọi fit; train.py mới fit."""
from sklearn.compose import ColumnTransformer
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    FunctionTransformer, OneHotEncoder, StandardScaler)
# TODO 1: khai báo danh sách cột đầu vào và cột target
TARGET_COL = "Churn"

NUMERIC_COLS = [
    "Call Failure", "Complains", "Subscription Length", "Charge Amount",
    "Seconds of Use", "Frequency of use", "Frequency of SMS",
    "Distinct Called Numbers", "Tariff Plan", "Status",
]
CATEGORICAL_COLS = ["Age Group"]
FEATURE_COLS = NUMERIC_COLS + CATEGORICAL_COLS

SKEWED_COLS = [
    "Call Failure", "Seconds of Use", "Frequency of use",
    "Frequency of SMS", "Distinct Called Numbers",
]
# TODO 2: viết hàm trả về bước tiền xử lý (StandardScaler) để ghép vào Pipeline
def split_features_target(df):
    """Tách bảng dữ liệu thành đầu vào X và nhãn y."""
    return df[FEATURE_COLS], df[TARGET_COL]


def build_preprocessor(log_cols=(), one_hot_age=True, keep_customer_value=False):
    """Trả về bước tiền xử lý CHƯA fit. Các tùy chọn dùng cho thí nghiệm so sánh."""
    numeric_cols = [col for col in NUMERIC_COLS if col not in log_cols]
    if keep_customer_value:
        numeric_cols.append("Customer Value")
    if not one_hot_age:
        numeric_cols.append("Age Group")

    transformers = [("numeric", StandardScaler(), numeric_cols)]
    if log_cols:
        log_scaler = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
        transformers.append(("log", log_scaler, list(log_cols)))
    if one_hot_age:
        transformers.append(("categorical", OneHotEncoder(), CATEGORICAL_COLS))
    return ColumnTransformer(transformers)