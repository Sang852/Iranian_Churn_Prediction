# Phân công và tự đánh giá

Người thực hiện: Đặng Ngọc Sang, mã sinh viên 12424027, lớp 12424TN.

Lớp 12424TN được giảng viên yêu cầu làm cá nhân, nên không có phân công giữa hai thành viên như trong đề chung.

## Phân công

| Hạng mục | Đặng Ngọc Sang | Trợ lý AI Claude |
|---|---|---|
| Dữ liệu và EDA | Viết `data.py`, chạy EDA, viết nhận xét, thêm phân tích VIF | Gợi ý cấu trúc, giải thích, sửa nhận xét, đề xuất quyết định |
| Mô hình và đánh giá | Chạy các script, chọn dùng CV thay cho tập validation, chọn mức công suất 20%, đọc kết quả | Đưa mã mẫu cho `features.py`, `train.py`, `evaluate.py`, `analyze.py`; viết `download.py`, `robustness.py` |
| Web/API | Chạy và kiểm tra; yêu cầu thêm trang EDA dùng hình của notebook, đổi tên website, thêm hai ví dụ so sánh khiếu nại | Viết mã API, giao diện và test API |
| Báo cáo và slide | Đọc lại và chỉnh sửa (chưa hoàn thành) | Soạn bản nháp |

## Tự đánh giá theo rubric

| Tiêu chí | Điểm tối đa | Minh chứng | Tự chấm | Lý do |
|---|---|---|---|---|
| Bài toán và phạm vi | 8 | `docs/project_brief.md`, báo cáo mục 1 | 7 | Rõ đầu vào, đầu ra, thời điểm dự đoán; công suất gọi là giả định |
| Dữ liệu và EDA | 12 | `data/`, `notebooks/01_eda.ipynb` | 11 | Mỗi hình dẫn tới một quyết định; chưa xác minh được nguồn gốc dòng trùng |
| Split, leakage, tái lập | 15 | `src/data.py`, Pipeline, `config.yaml`, `tests/` | 14 | Loại trùng trước khi chia, tiền xử lý trong Pipeline; dùng CV thay cho tập validation riêng |
| Mô hình và thí nghiệm | 18 | `src/train.py`, `reports/results/` | 15 | Đủ baseline, tìm tham số, ablation; mã mẫu có AI hỗ trợ |
| Đánh giá và phân tích lỗi | 18 | `src/evaluate.py`, `src/analyze.py`, báo cáo mục 6, 7 | 15 | Có calibration, ngưỡng, khoảng tin cậy, phân tích lỗi; phần odds ratio còn cần ôn |
| Web/API | 12 | `app/`, `tests/test_api.py` | 10 | Đủ màn hình, kiểm tra đầu vào, cảnh báo; mã phần lớn do AI viết |
| Mã nguồn và bàn giao | 7 | `README.md`, `requirements-lock.txt` | 6 | Chạy lại được từ dữ liệu gốc; bắt đầu dùng Git muộn |
| Báo cáo, trình bày, nhóm | 10 | `reports/report.pdf`, `reports/slides.pptx` | Chấm sau | Báo cáo và slide mới là bản nháp |

## Công cụ AI đã dùng và cách kiểm chứng

**Công cụ:** Claude (Anthropic), dùng để giải thích khái niệm, gợi ý cấu trúc, viết mã và soạn bản nháp tài liệu như trong bảng phân công.

**Cách kiểm chứng:**

- Chạy các script huấn luyện và đánh giá trên máy cá nhân, đối chiếu kết quả với số AI đưa ra.
- Kiểm tra lại các dòng trùng trong dữ liệu trước khi đồng ý loại bỏ.
- Đặt lại câu hỏi về lựa chọn PR-AUC so với recall; AI tính bảng recall khi hai mô hình gọi cùng số khách để trả lời.
- Nghi ngờ biến khiếu nại thổi phồng xác suất; AI đối chiếu dự đoán với tỷ lệ thật trong từng nhóm để kiểm tra.
- Yêu cầu trang EDA dùng hình của notebook thay cho biểu đồ AI vẽ; AI so số trên web với notebook, khớp cả 22 nhóm.
- Chạy bộ kiểm thử tự động bằng `python -m pytest`.

**Chưa làm:** đọc và sửa lại báo cáo, slide bằng lời của mình. Sẽ cập nhật mục này khi hoàn thành.
