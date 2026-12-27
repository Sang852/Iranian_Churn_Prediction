"""Kiểm tra tóm tắt EDA: chỉ tính trên train và không bỏ sót khách hàng nào."""
import json

import pandas as pd

from src.eda_summary import build_summary

train_df = pd.read_csv("data/processed/train.csv")
summary = build_summary(train_df)


def test_every_customer_is_counted_once():
    for variable in summary["variables"]:
        if variable["kind"] == "continuous":
            total = sum(b["n_stay"] + b["n_churn"] for b in variable["bins"])
        else:
            total = sum(group["n"] for group in variable["groups"])
        assert total == len(train_df), variable["name"]


def test_saved_summary_matches_train():
    with open("reports/results/eda_summary.json", encoding="utf-8") as file:
        assert json.load(file) == summary
