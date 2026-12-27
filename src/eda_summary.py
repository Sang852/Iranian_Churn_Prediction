"""Tóm tắt EDA cho trang web. Chạy: python -m src.eda_summary

Chỉ dùng train.csv. KHÔNG đọc test.csv.
Ra: reports/results/eda_summary.json (chỉ có số tổng hợp, không có dòng dữ liệu nào)
"""
import json

import numpy as np
import pandas as pd

from src.features import FEATURE_COLS, TARGET_COL

DISCRETE_COLS = ["Complains", "Status", "Tariff Plan", "Charge Amount", "Age Group"]
CONTINUOUS_COLS = [
    "Seconds of Use", "Frequency of use", "Frequency of SMS",
    "Distinct Called Numbers", "Customer Value", "Subscription Length", "Call Failure",
]
HIGH_CORRELATION = 0.9


def choose_bin_width(maximum):
    """Chọn độ rộng khoảng tròn số, để có khoảng 10 cột."""
    raw = maximum / 10
    base = 10 ** np.floor(np.log10(raw))
    candidates = [base * step for step in (1, 2, 2.5, 5, 10)]
    whole = [width for width in candidates if float(width).is_integer()]
    return min(whole, key=lambda width: abs(np.log(width / raw)))


def summarize_continuous(df, col):
    """Tỷ lệ khách trong từng khoảng, tính riêng cho nhóm ở lại và rời mạng."""
    width = choose_bin_width(df[col].max())
    edges = np.arange(0, df[col].max() + width, width)
    stay = df.loc[df[TARGET_COL] == 0, col]
    churn = df.loc[df[TARGET_COL] == 1, col]
    n_stay, _ = np.histogram(stay, bins=edges)
    n_churn, _ = np.histogram(churn, bins=edges)
    return {
        "name": col,
        "kind": "continuous",
        "median_stay": round(float(stay.median()), 1),
        "median_churn": round(float(churn.median()), 1),
        "bins": [
            {
                "low": float(low), "high": float(high),
                "n_stay": int(a), "n_churn": int(b),
                "share_stay": round(a / len(stay), 4),
                "share_churn": round(b / len(churn), 4),
            }
            for low, high, a, b in zip(edges[:-1], edges[1:], n_stay, n_churn)
        ],
    }


def summarize_discrete(df, col):
    """Tỷ lệ rời mạng của từng giá trị."""
    groups = df.groupby(col)[TARGET_COL].agg(["size", "sum", "mean"])
    return {
        "name": col,
        "kind": "discrete",
        "groups": [
            {
                "value": int(value), "n": int(row["size"]),
                "n_churn": int(row["sum"]), "churn_rate": round(row["mean"], 4),
            }
            for value, row in groups.iterrows()
        ],
    }


def find_correlated_pairs(df):
    """Các cặp biến đầu vào có tương quan tuyệt đối từ 0,9 trở lên."""
    corr = df.drop(columns=TARGET_COL).corr()
    pairs = [
        {"a": a, "b": b, "correlation": round(corr.loc[a, b], 2)}
        for i, a in enumerate(corr.columns)
        for b in corr.columns[i + 1:]
        if abs(corr.loc[a, b]) >= HIGH_CORRELATION
    ]
    return sorted(pairs, key=lambda pair: -abs(pair["correlation"]))


def build_summary(df):
    variables = (
        [summarize_discrete(df, col) for col in DISCRETE_COLS]
        + [summarize_continuous(df, col) for col in CONTINUOUS_COLS])
    for variable in variables:
        variable["used_in_model"] = variable["name"] in FEATURE_COLS
    target_corr = df.corr()[TARGET_COL].drop(TARGET_COL).sort_values(ascending=False)
    return {
        "n_customers": len(df),
        "n_churn": int(df[TARGET_COL].sum()),
        "churn_rate": round(df[TARGET_COL].mean(), 4),
        "variables": variables,
        "target_correlations": [
            {"name": name, "correlation": round(value, 3)}
            for name, value in target_corr.items()
        ],
        "correlated_pairs": find_correlated_pairs(df),
    }


def main():
    summary = build_summary(pd.read_csv("data/processed/train.csv"))
    with open("reports/results/eda_summary.json", "w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=2)
    print(f"Đã tóm tắt {len(summary['variables'])} biến của {summary['n_customers']} khách hàng.")


if __name__ == "__main__":
    main()
