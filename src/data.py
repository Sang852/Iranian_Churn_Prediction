"""Bước 1: chuẩn bị dữ liệu. Chạy: python -m src.data

Vào: file CSV trong data/raw/
Ra:  train.csv, test.csv trong data/processed/
"""
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split
# TODO 1: đọc file CSV, in số dòng và số cột
raw_df = pd.read_csv("data/raw/Customer Churn.csv")
# Tên cột trong CSV có chỗ hai dấu cách: Call  Failure, Subscription  Length, Charge  Amount
raw_df.columns = raw_df.columns.str.replace(r"\s+", " ", regex=True).str.strip() #
print(f"Số dòng: {raw_df.shape[0]}, Số cột: {raw_df.shape[1]}")

# TODO 2: kiểm tra kiểu dữ liệu, giá trị thiếu, dòng trùng lặp, giá trị vô lý
print(raw_df.info())
print(raw_df.isnull().sum())
print(f"Số dòng trùng lặp: {raw_df.duplicated().sum()}")
print(raw_df.describe())

# TODO 3: xử lý dòng trùng lặp TRƯỚC khi chia, ghi lý do vào data/README.md
raw_preprocessed_df = raw_df.drop_duplicates()
print(f"Số dòng sau khi loại bỏ trùng lặp: {raw_preprocessed_df.shape[0]}")

# TODO 4: chia 2 thành dataset train/test, dùng stratify và random_state trong config.yaml
config_dir = "config.yaml"
with open(config_dir, "r", encoding="UTF-8") as file:
    config = yaml.safe_load(file)

train_df, test_df = train_test_split(raw_preprocessed_df, test_size=config["split"]["test"], stratify=raw_preprocessed_df['Churn'], random_state=config["random_state"])

# TODO 5: lưu 2 tập vào data/processed/
train_df.to_csv("data/processed/train.csv", index=False)
test_df.to_csv("data/processed/test.csv", index=False)
