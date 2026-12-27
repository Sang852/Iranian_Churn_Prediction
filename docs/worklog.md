# Nhật ký thực hiện

Ghi theo ngày làm việc thật. Cột "Kế hoạch" là tuần tương ứng trong kế hoạch 6 tuần của đề.
Người thực hiện: Đặng Ngọc Sang.

| Ngày | Kế hoạch | Công việc | Giờ ước lượng | Kết quả | Vấn đề và cách xử lý |
|---|---|---|---|---|---|
| 25/12/2026 | Tuần 1 | Tải dữ liệu từ UCI | TODO | `Customer Churn.csv` | Không |
| 26/12/2026 | Tuần 1 | Tạo cấu trúc thư mục, viết hồ sơ dữ liệu | 1,5 | `data/README.md`, `data_dictionary.md` | Thư mục bị lồng hai lớp, đã gộp lại |
| 26/12/2026 | Tuần 2 | Làm sạch, chia tập, viết test dữ liệu | 1,5 | `src/data.py`, `tests/test_data.py` | Sai đường dẫn `../config.yaml`; phát hiện 300 dòng trùng và loại trước khi chia |
| 26/12/2026 | Tuần 2 | EDA trên train | 3,5 | `notebooks/01_eda.ipynb` | Nhầm hướng lệch của phân phối, đã sửa |
| 27/12/2026 | Tuần 2 | Bổ sung VIF, tóm tắt quyết định EDA | 1 | Bỏ `Age`, `Customer Value` | Đa cộng tuyến giữa các biến sử dụng |
| 27/12/2026 | Tuần 3 | Pipeline, baseline, tìm tham số, ablation | 3 | `src/features.py`, `src/train.py` | Quên import `SKEWED_COLS`, đã sửa |
| 27/12/2026 | Tuần 4 | Chọn ngưỡng, chốt mô hình, đánh giá test, phân tích lỗi | 1,5 | `src/evaluate.py`, `src/analyze.py` | 23 khách bị bỏ sót đều không khiếu nại |
| 27/12/2026 | Tuần 6 | Khởi tạo Git, đẩy lên GitHub, tạo môi trường ảo | 1 | Repo GitHub, `requirements-lock.txt` | PowerShell chặn `activate`, chuyển sang gọi thẳng Python trong `.venv` |
| 27/12/2026 | Tuần 5 | API, giao diện web, trang EDA, hai ví dụ so sánh, kiểm thử | 1,5 | `app/`, `tests/test_api.py` | Xác suất vô lý khi đầu vào ngoài khoảng đã học, đã thêm cảnh báo |
| 27/12/2026 | Tuần 6 | Bản nháp báo cáo, slide, README | 0,5 | `reports/`, `docs/` | Cần đọc lại và chỉnh theo lời của mình |

Giờ ước lượng tính theo khoảng thời gian giữa các mốc làm việc, gồm cả lúc đọc và chờ chạy, làm tròn 0,5 giờ.

Bắt đầu dùng Git từ ngày 27/12/2026, sau khi đã có kết quả test. Vì vậy thứ tự commit phản ánh thứ tự công việc, không phải bằng chứng về thời điểm chốt mô hình.
