# Project brief

## Bối cảnh

Nhà mạng muốn xác định khách hàng có nguy cơ rời mạng để ưu tiên khảo sát chất lượng và hỗ trợ. Đội chăm sóc không thể gọi cho tất cả khách hàng, nên điều cần biết không chỉ là ai sẽ rời mạng, mà là nên gọi cho ai trước.

Kết quả chỉ dùng để ưu tiên hỗ trợ, không dùng để quấy rối hoặc áp dụng giá khác biệt.

## Câu hỏi nghiên cứu

Logistic regression có thể biến các chỉ số sử dụng trong 9 tháng đầu thành xác suất churn ba tháng sau không?

## Dữ liệu

Iranian Churn Dataset (UCI, CC BY 4.0): 3.150 khách hàng, 13 đặc trưng, 1 nhãn. Chi tiết trong `data/README.md` và `data/data_dictionary.md`.

## Đơn vị quan sát, đầu vào, đầu ra

- **Đơn vị quan sát:** một thuê bao đã tổng hợp theo giai đoạn quan sát.
- **Đầu vào:** mức sử dụng (cuộc gọi, giây gọi, tin nhắn, số liên hệ), cuộc gọi lỗi, khiếu nại, mức phí, thời gian thuê bao, nhóm tuổi, gói cước, trạng thái.
- **Đầu ra:** xác suất churn từ 0 đến 1 và nhóm ưu tiên chăm sóc.

## Thời điểm dự đoán và nguy cơ rò rỉ dữ liệu

Dự đoán ở cuối tháng thứ 9, cho trạng thái ở cuối tháng 12. Theo UCI, mọi biến trừ churn đều được tổng hợp trong 9 tháng đầu.

| Nguy cơ | Cách kiểm soát |
|---|---|
| Dòng trùng nằm ở cả train và test | Loại dòng trùng trước khi chia |
| Tiền xử lý học từ dữ liệu kiểm tra | Đặt trong Pipeline, fit lại trong từng fold |
| Chọn tham số, ngưỡng theo test | Chỉ dùng cross-validation trên train |
| Xem test khi EDA | EDA chỉ đọc `train.csv` |

## Tiêu chí đánh giá

- **Chọn mô hình:** PR-AUC, vì churn là lớp hiếm và chỉ số này không phụ thuộc ngưỡng.
- **Báo cáo thêm:** ROC-AUC, recall, precision, F1, Brier, đường calibration.
- **Đạt khi:** vượt baseline trên cùng cách chia, kết quả test gần với cross-validation, và chạy lại được từ dữ liệu gốc.

## Kế hoạch baseline

1. Đoán theo tỷ lệ churn: mọi khách nhận cùng một xác suất.
2. Logistic regression không `class_weight`, tham số mặc định.

Mô hình chính là `StandardScaler` kết hợp `LogisticRegression`, so sánh có và không có `class_weight`.

## Thí nghiệm

1. So sánh baseline và logistic.
2. Đánh giá chất lượng xác suất (calibration).
3. Ba ngưỡng theo công suất đội chăm sóc: 10%, 20%, 30% khách hàng (giả định).
4. Phân tích hệ số và lỗi theo thời gian thuê bao, mức phí.
