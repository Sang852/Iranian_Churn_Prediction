"""Nạp mô hình đã lưu và dự đoán. KHÔNG huấn luyện ở đây."""
import json
from pathlib import Path

import joblib
import pandas as pd

from app.schemas import FIELD_TO_COLUMN, TRAINING_RANGES

MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
PRIORITY_LABELS = ["Cao", "Trung bình", "Theo dõi"]


class ChurnPredictor:
    def __init__(self, model_dir=MODEL_DIR):
        self.pipeline = joblib.load(model_dir / "churn_pipeline.joblib")
        with open(model_dir / "metadata.json", encoding="utf-8") as file:
            self.metadata = json.load(file)

        # Ba ngưỡng đã chọn bằng CV, xếp từ cao xuống thấp
        self.thresholds = sorted(
            (item["threshold"] for item in self.metadata["thresholds"]), reverse=True)
        self.contact_threshold = next(
            item["threshold"] for item in self.metadata["thresholds"]
            if item["capacity"] == self.metadata["default_capacity"])

    def get_priority(self, probability):
        """Đổi xác suất thành nhóm ưu tiên chăm sóc."""
        for threshold, label in zip(self.thresholds, PRIORITY_LABELS):
            if probability >= threshold:
                return label
        return "Thấp"

    def get_warnings(self, customer):
        """Cảnh báo khi giá trị nằm ngoài khoảng mô hình đã học."""
        warnings = []
        for field, (low, high) in TRAINING_RANGES.items():
            value = getattr(customer, field)
            if not low <= value <= high:
                warnings.append(
                    f"{FIELD_TO_COLUMN[field]} = {value} nằm ngoài khoảng "
                    f"mô hình đã học ({low}-{high}), kết quả kém tin cậy.")
        return warnings

    def score(self, customers):
        """Chấm điểm danh sách khách hàng, giữ nguyên thứ tự đầu vào."""
        rows = [
            {column: getattr(customer, field) for field, column in FIELD_TO_COLUMN.items()}
            for customer in customers
        ]
        probabilities = self.pipeline.predict_proba(pd.DataFrame(rows))[:, 1]
        return [
            {
                "customer_code": customer.customer_code,
                "churn_probability": round(float(probability), 4),
                "priority": self.get_priority(probability),
                "should_contact": bool(probability >= self.contact_threshold),
                "warnings": self.get_warnings(customer),
            }
            for customer, probability in zip(customers, probabilities)
        ]
