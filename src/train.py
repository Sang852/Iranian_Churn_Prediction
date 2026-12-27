"""Bước 2: huấn luyện và chọn mô hình. Chạy: python -m src.train

Chỉ dùng train.csv. KHÔNG đọc test.csv.
Ra: models/churn_pipeline.joblib và models/metadata.json
"""
import pandas as pd
import numpy as np
import yaml
import json
import joblib
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import make_scorer, precision_score
from sklearn.model_selection import StratifiedKFold, cross_validate, GridSearchCV, cross_val_predict
from sklearn.pipeline import Pipeline

from src.features import FEATURE_COLS, SKEWED_COLS, build_preprocessor, split_features_target

SCORING = {
    "accuracy": "accuracy",
    "pr_auc": "average_precision",
    "roc_auc": "roc_auc",
    "recall": "recall",
    "precision": make_scorer(precision_score, zero_division=0),
    "f1": "f1",
}


def build_pipeline(model, **options):
    """Ghép tiền xử lý và mô hình thành một Pipeline."""
    return Pipeline([
        ("preprocessor", build_preprocessor(**options)),
        ("model", model),
    ])


def evaluate_with_cv(name, pipeline, X, y, cv):
    """Chạy CV, trả về trung bình và độ lệch chuẩn của từng metric."""
    scores = cross_validate(pipeline, X, y, cv=cv, scoring=SCORING)
    result = {"model": name}
    for metric in SCORING:
        result[f"{metric}_mean"] = scores[f"test_{metric}"].mean()
        result[f"{metric}_std"] = scores[f"test_{metric}"].std()
    return result

def main():
    with open("config.yaml", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    train_df = pd.read_csv("data/processed/train.csv")
    X_train, y_train = split_features_target(train_df)

    cv = StratifiedKFold(
        n_splits=config["cv"]["n_splits"],
        shuffle=True,
        random_state=config["random_state"],
    )
    
    # TODO 1: baseline 1 - dự đoán theo tỷ lệ churn
    # TODO 2: baseline 2 - logistic không class_weight
    # TODO 3: mô hình chính - Pipeline(StandardScaler + LogisticRegression), so sánh class_weight
    # TODO 4: chọn tham số bằng CV trên train
    models = {
        "baseline_churn_rate": DummyClassifier(strategy="prior"),
        "baseline_logistic": LogisticRegression(max_iter=1000),
        "Logistic_class_weight": LogisticRegression(max_iter=1000, class_weight="balanced")
    }
    results = [
        evaluate_with_cv(name, build_pipeline(model), X_train, y_train, cv)
        for name, model in models.items()
    ]
    results_df = pd.DataFrame(results).round(3)
    print(results_df.T)
    results_df.to_csv("reports/results/cv_results.csv", index=False)

    # TODO 4: chọn tham số bằng CV trên train
    param_grid = {
        "model__C": [0.01, 0.1, 1, 10, 100],
        "model__class_weight": [None, "balanced"],
    }
    search = GridSearchCV(
        build_pipeline(LogisticRegression(max_iter=1000)),
        param_grid,
        scoring="average_precision",   # PR-AUC
        cv=cv,
    )
    search.fit(X_train, y_train)

    search_df = pd.DataFrame(search.cv_results_)[
        ["param_model__C", "param_model__class_weight",
        "mean_test_score", "std_test_score"]
    ].sort_values("mean_test_score", ascending=False).round(3)
    print(search_df)
    print("Tham số tốt nhất:", search.best_params_)
    search_df.to_csv("reports/results/grid_search.csv", index=False)

    # Kiểm tra các quyết định từ EDA: mỗi phương án chỉ đổi một thứ
    variants = {
        "chosen": {},
        "log1p": {"log_cols": SKEWED_COLS},
        "age_ordinal": {"one_hot_age": False},
        "keep_customer_value": {"keep_customer_value": True},
    }
    ablation = [
        evaluate_with_cv(
            name,
            build_pipeline(LogisticRegression(C=10, max_iter=1000), **options),
            train_df.drop(columns="Churn"), y_train, cv)
        for name, options in variants.items()
    ]
    ablation_df = pd.DataFrame(ablation).round(3)
    print(ablation_df.set_index("model").T)
    ablation_df.to_csv("reports/results/ablation.csv", index=False)

    # TODO 5: chọn ba ngưỡng theo công suất đội chăm sóc
    proba = cross_val_predict(
        search.best_estimator_, X_train, y_train,
        cv=cv, method="predict_proba")[:, 1]
    thresholds_df = choose_thresholds(y_train, proba, config["capacities"])
    print(thresholds_df)
    thresholds_df.to_csv("reports/results/thresholds.csv", index=False)

   # TODO 6: lưu cả Pipeline bằng joblib; lưu ngưỡng, seed, metric vào metadata.json
    joblib.dump(search.best_estimator_, config["paths"]["model"])

    chosen_scores = ablation_df.set_index("model").loc["chosen"]
    metadata = {
        "model": "LogisticRegression",
        "best_params": search.best_params_,
        "features": FEATURE_COLS,
        "n_train": len(train_df),
        "random_state": config["random_state"],
        "sklearn_version": sklearn.__version__,
        "cv_metrics": chosen_scores.to_dict(),
        "thresholds": thresholds_df.to_dict(orient="records"),
        "default_capacity": config["default_capacity"],
    }
    with open(config["paths"]["metadata"], "w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2)
    print("Đã lưu mô hình và metadata.")

# TODO 5: chọn ba ngưỡng theo công suất đội chăm sóc, dựa trên xác suất từ cross_val_predict
def choose_thresholds(y, proba, capacities):
    """Với mỗi công suất, tìm ngưỡng và tính recall, precision tương ứng."""
    rows = []
    for capacity in capacities:
        threshold = np.quantile(proba, 1 - capacity)
        flagged = proba >= threshold
        caught = (flagged & (y == 1)).sum()
        rows.append({
            "capacity": capacity,
            "threshold": threshold,
            "n_flagged": flagged.sum(),
            "n_caught": caught,
            "recall": caught / y.sum(),
            "precision": caught / flagged.sum(),
        })
    return pd.DataFrame(rows).round(3)


if __name__ == "__main__":
    main()
