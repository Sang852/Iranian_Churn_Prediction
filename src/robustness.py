"""Bước 5: độ ổn định của kết quả. Chạy: python -m src.robustness

- Trên train (CV): so sánh chất lượng xác suất và recall khi có/không class_weight,
  và độ biến thiên khi đổi seed chia fold.
- Trên test: khoảng tin cậy bootstrap từ dự đoán đã lưu, không chấm lại mô hình.
Kết quả chỉ để báo cáo, không dùng để chọn lại mô hình hay ngưỡng.
"""
import json

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score

from src.features import split_features_target
from src.train import build_pipeline, choose_thresholds

N_BOOTSTRAP = 2000
N_SEEDS = 10


def compare_class_weight(X, y, cv, C, capacities):
    """So sánh xác suất dự đoán bằng CV khi có và không có class_weight."""
    rows = []
    for class_weight in [None, "balanced"]:
        model = LogisticRegression(C=C, class_weight=class_weight, max_iter=1000)
        proba = cross_val_predict(
            build_pipeline(model), X, y, cv=cv, method="predict_proba")[:, 1]
        row = {
            "class_weight": class_weight or "none",
            "mean_probability": proba.mean(),
            "brier": brier_score_loss(y, proba),
            "recall_at_0.5": (proba[y == 1] >= 0.5).mean(),
        }
        for item in choose_thresholds(y, proba, capacities).to_dict("records"):
            row[f"recall_top_{item['capacity']:.0%}"] = item["recall"]
        rows.append(row)
    return pd.DataFrame(rows).round(3)


def score_by_seed(X, y, n_splits, C):
    """PR-AUC trung bình của CV khi đổi seed chia fold."""
    model = LogisticRegression(C=C, max_iter=1000)
    return pd.DataFrame([
        {
            "seed": seed,
            "pr_auc": cross_val_score(
                build_pipeline(model), X, y, scoring="average_precision",
                cv=StratifiedKFold(n_splits, shuffle=True, random_state=seed)).mean(),
        }
        for seed in range(N_SEEDS)
    ]).round(3)


def bootstrap_test_metrics(df, seed):
    """Khoảng tin cậy 95% của các chỉ số trên test, lấy mẫu lại theo khách hàng."""
    rng = np.random.default_rng(seed)
    y = df["Churn"].to_numpy()
    proba = df["probability"].to_numpy()
    flagged = df["prediction"].to_numpy() == 1

    def compute(index):
        y_s, proba_s, flagged_s = y[index], proba[index], flagged[index]
        return {
            "pr_auc": average_precision_score(y_s, proba_s),
            "roc_auc": roc_auc_score(y_s, proba_s),
            "recall": flagged_s[y_s == 1].mean(),
            "precision": y_s[flagged_s].mean(),
        }

    samples = pd.DataFrame(
        compute(rng.integers(0, len(y), len(y))) for _ in range(N_BOOTSTRAP))
    return pd.DataFrame({
        "estimate": compute(np.arange(len(y))),
        "ci_low": samples.quantile(0.025),
        "ci_high": samples.quantile(0.975),
    }).rename_axis("metric").round(3)


def main():
    with open("config.yaml", encoding="utf-8") as file:
        config = yaml.safe_load(file)
    with open(config["paths"]["metadata"], encoding="utf-8") as file:
        C = json.load(file)["best_params"]["model__C"]

    X_train, y_train = split_features_target(pd.read_csv("data/processed/train.csv"))
    n_splits, seed = config["cv"]["n_splits"], config["random_state"]
    cv = StratifiedKFold(n_splits, shuffle=True, random_state=seed)

    class_weight_df = compare_class_weight(X_train, y_train, cv, C, config["capacities"])
    print(class_weight_df.T)
    class_weight_df.to_csv("reports/results/class_weight_comparison.csv", index=False)

    seeds_df = score_by_seed(X_train, y_train, n_splits, C)
    print(seeds_df["pr_auc"].agg(["mean", "std", "min", "max"]).round(3))
    seeds_df.to_csv("reports/results/cv_by_seed.csv", index=False)

    bootstrap_df = bootstrap_test_metrics(
        pd.read_csv("reports/results/test_predictions.csv"), seed)
    print(bootstrap_df)
    bootstrap_df.to_csv("reports/results/test_bootstrap.csv")


if __name__ == "__main__":
    main()
