"""Chuẩn bị số liệu cho các trang web. Chỉ đọc kết quả đã lưu."""
import json
from pathlib import Path

import pandas as pd

from app.schemas import FIELD_TO_COLUMN, Customer

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "reports" / "results"
EDA_FILE = RESULTS_DIR / "eda_summary.json"
DEMO_DIR = ROOT / "data" / "demo"
DEMO_FILE = DEMO_DIR / "demo_customers.csv"
# Tên trên đường dẫn /demo/<tên>.csv -> tệp trong data/demo
DEMO_FILES = {
    "customers": DEMO_FILE,
    "cases": DEMO_DIR / "demo_cases.csv",
    "errors": DEMO_DIR / "demo_errors.csv",
}


def load_demo_scores(predictor):
    """Chấm điểm dữ liệu mẫu (mã giả), xếp từ nguy cơ cao xuống thấp."""
    column_to_field = {column: field for field, column in FIELD_TO_COLUMN.items()}
    demo_df = pd.read_csv(DEMO_FILE).rename(columns=column_to_field)
    customers = [Customer(**row) for row in demo_df.to_dict(orient="records")]
    return sorted(
        predictor.score(customers),
        key=lambda item: item["churn_probability"], reverse=True)


def load_eda():
    """Đọc tóm tắt EDA trên train. Trả None nếu chưa chạy src.eda_summary."""
    if not EDA_FILE.exists():
        return None
    with open(EDA_FILE, encoding="utf-8") as file:
        eda = json.load(file)
    eda["by_name"] = {variable["name"]: variable for variable in eda["variables"]}
    return eda


def load_evaluation(metadata):
    """Đọc kết quả CV và test. Trả None nếu chưa chạy src.evaluate."""
    try:
        metrics = pd.read_csv(RESULTS_DIR / "test_metrics.csv").iloc[0].to_dict()
        test_thresholds = pd.read_csv(RESULTS_DIR / "test_thresholds.csv")
        complains = pd.read_csv(RESULTS_DIR / "errors_by_complains.csv")
    except FileNotFoundError:
        return None

    cv_thresholds = pd.DataFrame(metadata["thresholds"])
    levels = cv_thresholds.merge(
        test_thresholds, on="capacity", suffixes=("_cv", "_test"))
    return {
        "metrics": metrics,
        "levels": levels.to_dict(orient="records"),
        "complains": complains.to_dict(orient="records"),
    }
