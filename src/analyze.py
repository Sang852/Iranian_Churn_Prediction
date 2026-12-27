"""Bước 4: phân tích hệ số và lỗi. Chạy: python -m src.analyze

Dùng mô hình đã lưu và reports/results/test_predictions.csv, không chấm lại trên test.
Ra: hình trong reports/figures/, bảng trong reports/results/
"""
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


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


if __name__ == "__main__":
    main()