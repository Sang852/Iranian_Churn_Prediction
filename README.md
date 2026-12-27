# Dự đoán khách hàng viễn thông rời mạng

Project 15, môn Học máy cơ bản. Sinh viên: Đặng Ngọc Sang, mã sinh viên 12424027, lớp 12424TN.

Dùng hồi quy logistic trên Iranian Churn Dataset để ước tính xác suất một thuê bao rời mạng ba tháng sau, dựa trên chỉ số sử dụng của 9 tháng đầu. Trên tập test, mô hình đạt PR-AUC 0,765 và ROC-AUC 0,928. Project gồm phần học máy và một ứng dụng Web/API chạy trên máy cá nhân.

## Cấu trúc

- `data/`: mô tả dữ liệu và tệp demo dùng mã giả. Dữ liệu gốc không đưa lên Git.
- `notebooks/`: khám phá dữ liệu trên tập train.
- `src/`: tải và xử lý dữ liệu, huấn luyện, đánh giá, phân tích lỗi.
- `models/`: Pipeline đã lưu, metadata và model card.
- `app/`: API và giao diện web.
- `tests/`: kiểm thử tự động.
- `reports/`: hình, bảng kết quả, báo cáo và slide.
- `docs/`: project brief, nhật ký, phân công.

## Cài đặt

Cần Python 3.13. Chạy các lệnh từ thư mục gốc của project.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
```

**macOS/Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Các lệnh bên dưới viết cho Windows. Trên macOS/Linux, thay `.venv\Scripts\python` bằng `.venv/bin/python`.

## Mở Web/API

Mô hình đã lưu có sẵn trong `models/`, không cần huấn luyện lại.

```powershell
.venv\Scripts\python -m uvicorn app.main:app
```

- Trang web: http://127.0.0.1:8000
- Tài liệu API: http://127.0.0.1:8000/docs

Nhấn `Ctrl + C` để tắt.

### API

| Endpoint | Kết quả |
|---|---|
| `POST /api/churn-score` | Xác suất rời mạng, nhóm ưu tiên và cảnh báo cho 1 đến 1.000 khách hàng |
| `GET /api/model-info` | Tham số, chỉ số CV và ngưỡng của mô hình |

Ví dụ yêu cầu:

```json
{
  "customers": [{
    "customer_code": "KH002", "call_failure": 6, "complains": 1,
    "subscription_length": 35, "charge_amount": 0, "seconds_of_use": 3068,
    "frequency_of_use": 55, "frequency_of_sms": 22, "distinct_called_numbers": 21,
    "age_group": 3, "tariff_plan": 1, "status": 1
  }]
}
```

Phản hồi:

```json
{
  "threshold": 0.295,
  "results": [{
    "customer_code": "KH002", "churn_probability": 0.7638,
    "priority": "Cao", "should_contact": true, "warnings": []
  }]
}
```

- Mã 422: thiếu trường, sai kiểu hoặc sai miền giá trị. Phản hồi nêu rõ trường cần sửa.
- Mã 503: chưa có tệp mô hình.
- Giá trị ngoài khoảng mô hình đã học vẫn được tính, kèm cảnh báo trong `warnings`.

## Chạy theo thứ tự

```powershell
.venv\Scripts\python -m src.download
.venv\Scripts\python -m src.data
.venv\Scripts\python -m src.eda_summary
.venv\Scripts\python -m src.train
.venv\Scripts\python -m src.evaluate
.venv\Scripts\python -m src.analyze
.venv\Scripts\python -m src.robustness
.venv\Scripts\python -m pytest
```

Tham số và ngưỡng được chọn bằng cross-validation trong `src.train`. Tập test chỉ dùng để đánh giá cuối ở `src.evaluate`, không dùng để chỉnh lại mô hình. `pytest` cần dữ liệu đã xử lý nên chạy sau `src.data`.

Nếu `src.download` không tải được, tải tệp từ trang UCI [1] và đặt vào `data/raw/Customer Churn.csv`.

## Lưu ý sử dụng

Kết quả chỉ dùng để ưu tiên liên hệ hỗ trợ, không dùng để quấy rối hoặc áp dụng giá khác biệt. Xác suất cao thể hiện mối liên hệ trong dữ liệu, không cho biết nguyên nhân khách rời mạng.

## Tài liệu tham khảo

1. Iranian Churn [Dataset]. (2020). UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/563/iranian%2Bchurn%2Bdataset (CC BY 4.0)
2. DOI của bộ dữ liệu: https://doi.org/10.24432/C5JW3Z
3. scikit-learn, Logistic regression: https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression
4. Slide học phần Học máy cơ bản, Bài 5: Hồi quy logistic.
