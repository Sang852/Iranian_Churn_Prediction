"""Bước 4: phân tích hệ số và lỗi. Chạy: python -m src.analyze

Dùng mô hình đã lưu và reports/results/test_predictions.csv, không chấm lại trên test.
Ra: hình trong reports/figures/, bảng trong reports/results/
"""
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score, precision_recall_curve, roc_auc_score, roc_curve)


def get_coefficients(pipeline):
    """Lấy hệ số của từng biến và odds ratio tương ứng."""
    names = pipeline.named_steps["preprocessor"].get_feature_names_out()
    coef = pipeline.named_steps["model"].coef_[0]
    return pd.DataFrame({
        "feature": [name.split("__")[1] for name in names],
        "coefficient": coef,
        "odds_ratio": np.exp(coef),
    }).sort_values("coefficient")


def summarize_errors(df, group_col):
    """Đếm số khách churn, bỏ sót, báo nhầm trong từng nhóm."""
    summary = df.groupby(group_col, observed=True).agg(
        n_customers=("Churn", "size"),
        n_churn=("Churn", "sum"),
        n_missed=("missed", "sum"),
        n_false_alarm=("false_alarm", "sum"),
    )
    summary["recall"] = 1 - summary["n_missed"] / summary["n_churn"]
    return summary.round(3)


def plot_pr_roc(df):
    """Vẽ đường Precision-Recall và ROC trên test, đánh dấu ngưỡng đang dùng."""
    y, proba, flagged = df["Churn"], df["probability"], df["prediction"] == 1
    churn_rate = y.mean()
    recall_at = flagged[y == 1].mean()          # khách rời mạng được báo
    precision_at = y[flagged].mean()            # khách được báo thật sự rời mạng
    false_alarm_at = flagged[y == 0].mean()     # khách ở lại bị báo nhầm

    fig, (ax_pr, ax_roc) = plt.subplots(1, 2, figsize=(11, 4.8))

    precision, recall, _ = precision_recall_curve(y, proba)
    ax_pr.step(recall, precision, where="post",
               label=f"Mô hình (PR-AUC = {average_precision_score(y, proba):.3f})")
    ax_pr.axhline(churn_rate, color="gray", linestyle="--",
                  label=f"Đoán ngẫu nhiên ({churn_rate:.3f})")
    ax_pr.scatter(recall_at, precision_at, color="tomato", zorder=3, label="Ngưỡng đang dùng")
    ax_pr.set(title="Đường Precision-Recall trên test", xlabel="Recall", ylabel="Precision")
    ax_pr.legend(loc="lower left", bbox_to_anchor=(0, 0.2))

    fpr, tpr, _ = roc_curve(y, proba)
    ax_roc.plot(fpr, tpr, label=f"Mô hình (ROC-AUC = {roc_auc_score(y, proba):.3f})")
    ax_roc.plot([0, 1], [0, 1], color="gray", linestyle="--", label="Đoán ngẫu nhiên (0.5)")
    ax_roc.scatter(false_alarm_at, recall_at, color="tomato", zorder=3, label="Ngưỡng đang dùng")
    ax_roc.set(title="Đường ROC trên test",
               xlabel="Tỷ lệ khách ở lại bị báo nhầm", ylabel="Recall")
    ax_roc.legend(loc="lower right")

    for ax in (ax_pr, ax_roc):
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(0, 1.05)
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("reports/figures/pr_roc_curves.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Tại ngưỡng đang dùng: recall {recall_at:.3f}, "
          f"precision {precision_at:.3f}, báo nhầm {false_alarm_at:.3f}")


def main():
    pipeline = joblib.load("models/churn_pipeline.joblib")
    df = pd.read_csv("reports/results/test_predictions.csv")

    # 1. Hệ số của mô hình
    coef_df = get_coefficients(pipeline)
    print(coef_df.round(2).to_string(index=False))
    coef_df.round(3).to_csv("reports/results/coefficients.csv", index=False)

    colors = np.where(coef_df["coefficient"] > 0, "tomato", "skyblue")
    plt.figure(figsize=(8, 6))
    plt.barh(coef_df["feature"], coef_df["coefficient"], color=colors, edgecolor="black")
    plt.axvline(0, color="black", linewidth=1)
    plt.title("Hệ số hồi quy logistic (đỏ: dương, xanh: âm)")
    plt.xlabel("Hệ số")
    plt.savefig("reports/figures/coefficients.png", dpi=150, bbox_inches="tight")
    plt.close()

    # 2. Lỗi theo tenure, charge và hai biến liên quan mạnh nhất
    df["missed"] = (df["Churn"] == 1) & (df["prediction"] == 0)
    df["false_alarm"] = (df["Churn"] == 0) & (df["prediction"] == 1)
    df["tenure_group"] = pd.cut(
        df["Subscription Length"], bins=[0, 12, 24, 36, 48],
        labels=["1-12", "13-24", "25-36", "37-48"])
    df["charge_group"] = pd.cut(
        df["Charge Amount"], bins=[-1, 0, 1, 10], labels=["0", "1", "2-10"])

    for col in ["tenure_group", "charge_group", "Complains", "Status"]:
        summary = summarize_errors(df, col)
        print(f"\nLỗi theo {col}:\n{summary}")
        summary.to_csv(f"reports/results/errors_by_{col.lower()}.csv")

    # 3. So sánh khách churn bắt được và bị bỏ sót
    churners = df[df["Churn"] == 1]
    comparison = churners.groupby("missed")[
        ["Complains", "Status", "Seconds of Use", "Frequency of use",
         "Subscription Length", "Charge Amount", "probability"]
    ].mean().round(2).T
    comparison.columns = ["caught", "missed"]
    print(f"\nKhách churn bắt được và bị bỏ sót (trung bình):\n{comparison}")
    comparison.to_csv("reports/results/missed_vs_caught.csv")

    # 4. Đường Precision-Recall và ROC, vẽ từ dự đoán đã lưu
    plot_pr_roc(df)


if __name__ == "__main__":
    main()