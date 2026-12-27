"""Bước 3: đánh giá cuối. Chạy: python -m src.evaluate

Đây là file duy nhất được đọc test.csv, và chỉ dùng để báo cáo cuối.
Ra: hình trong reports/figures/, bảng trong reports/results/
"""

# TODO 1: nạp models/churn_pipeline.joblib, không train lại
# TODO 2: tính PR-AUC, ROC-AUC, recall, precision, F1
# TODO 3: vẽ ma trận nhầm lẫn và đường calibration
# TODO 4: phân tích hệ số, phân tích lỗi theo tenure và charge

import json

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import yaml
from sklearn.calibration import CalibrationDisplay
from sklearn.metrics import (
    ConfusionMatrixDisplay, average_precision_score, brier_score_loss,
    f1_score, precision_score, recall_score, roc_auc_score)

from src.features import split_features_target


def evaluate_thresholds(y, proba, thresholds):
    """Tính recall, precision, F1 trên test ở các ngưỡng đã chọn từ CV."""
    rows = []
    for item in thresholds:
        prediction = proba >= item["threshold"]
        rows.append({
            "capacity": item["capacity"],
            "threshold": item["threshold"],
            "n_flagged": prediction.sum(),
            "recall": recall_score(y, prediction),
            "precision": precision_score(y, prediction),
            "f1": f1_score(y, prediction),
        })
    return pd.DataFrame(rows).round(3)


def main():
    with open("config.yaml", encoding="utf-8") as file:
        config = yaml.safe_load(file)
    with open(config["paths"]["metadata"], encoding="utf-8") as file:
        metadata = json.load(file)

    # TODO 1: nạp mô hình đã lưu, không train lại
    pipeline = joblib.load(config["paths"]["model"])
    test_df = pd.read_csv("data/processed/test.csv")
    X_test, y_test = split_features_target(test_df)
    proba = pipeline.predict_proba(X_test)[:, 1]

    # TODO 2: tính metric
    metrics_df = pd.DataFrame([{
        "n_test": len(y_test),
        "churn_rate": y_test.mean(),
        "pr_auc": average_precision_score(y_test, proba),
        "roc_auc": roc_auc_score(y_test, proba),
        "brier": brier_score_loss(y_test, proba),
    }]).round(3)
    print(metrics_df.T)
    metrics_df.to_csv("reports/results/test_metrics.csv", index=False)

    thresholds_df = evaluate_thresholds(y_test, proba, metadata["thresholds"])
    print(thresholds_df)
    thresholds_df.to_csv("reports/results/test_thresholds.csv", index=False)

    # TODO 3: vẽ ma trận nhầm lẫn và đường calibration
    default_threshold = next(
        item["threshold"] for item in metadata["thresholds"]
        if item["capacity"] == metadata["default_capacity"])
    prediction = (proba >= default_threshold).astype(int)

    ConfusionMatrixDisplay.from_predictions(
        y_test, prediction, display_labels=["Ở lại", "Rời mạng"], cmap="Blues")
    plt.title(f"Ma trận nhầm lẫn trên test (ngưỡng {default_threshold})")
    plt.xlabel("Dự đoán")
    plt.ylabel("Thực tế")
    plt.savefig("reports/figures/confusion_matrix.png", dpi=150, bbox_inches="tight")
    plt.close()

    CalibrationDisplay.from_predictions(
        y_test, proba, n_bins=5, strategy="quantile")
    plt.title("Đường calibration trên test")
    plt.xlabel("Xác suất dự đoán trung bình")
    plt.ylabel("Tỷ lệ rời mạng thực tế")
    plt.savefig("reports/figures/calibration.png", dpi=150, bbox_inches="tight")
    plt.close()

    # Lưu dự đoán để phân tích lỗi, không cần chấm lại trên test
    test_df.assign(probability=proba, prediction=prediction).to_csv(
        "reports/results/test_predictions.csv", index=False)
    print("Đã lưu kết quả đánh giá.")


if __name__ == "__main__":
    main()
