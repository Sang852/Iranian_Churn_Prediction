# Dự đoán khách hàng viễn thông rời mạng

Project 15, môn Học máy cơ bản. Mô hình: hồi quy logistic. Dữ liệu: Iranian Churn Dataset (UCI).

Thành viên:
- TODO: họ tên, mã sinh viên
- TODO: họ tên, mã sinh viên

## Cài đặt (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Cách chạy

Luôn chạy từ thư mục `Iranian_Churn_Prediction`, theo đúng thứ tự:

```
python -m src.data
python -m src.train
python -m src.evaluate
uvicorn app.main:app
```

TODO: các file trên hiện mới là khung, cập nhật mục này khi viết xong code.

## Thư mục

| Thư mục | Chứa gì |
|---|---|
| `data/` | Dữ liệu và mô tả dữ liệu |
| `notebooks/` | EDA trên tập train |
| `src/` | Code xử lý dữ liệu, train, đánh giá |
| `models/` | Mô hình đã lưu, model card |
| `app/` | API và giao diện web |
| `tests/` | Kiểm thử |
| `reports/` | Hình, bảng kết quả, báo cáo, slide |
| `docs/` | Project brief, nhật ký, phân công |
