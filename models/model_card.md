# Model card

- **Mục đích sử dụng:** xếp thứ tự ưu tiên liên hệ hỗ trợ khách hàng. Không quấy rối, không áp dụng giá khác biệt.
- **Dữ liệu huấn luyện:** 2.280 khách hàng từ Iranian Churn Dataset (UCI, CC BY 4.0), sau khi loại 300 dòng trùng và tách 20% làm test. Đầu vào là chỉ số 9 tháng đầu, nhãn là trạng thái cuối tháng 12.
- **Mô hình và tham số:** hồi quy logistic, C = 10, không dùng class_weight; StandardScaler cho 10 biến số, one-hot cho Age Group. Không dùng Age và Customer Value.
- **Kết quả CV (trung bình ± độ lệch chuẩn):** PR-AUC 0,762 ± 0,020; ROC-AUC 0,935 ± 0,009.
- **Kết quả test (570 khách, 89 khách rời mạng):** PR-AUC 0,765; ROC-AUC 0,928; Brier 0,068. Ở ngưỡng 0,295: recall 74,2%, precision 58,9%.
- **Ngưỡng sử dụng:** 0,491 / 0,295 / 0,137, ứng với giả định đội chăm sóc liên hệ được 10% / 20% / 30% khách hàng. Mặc định dùng 0,295.
- **Giới hạn:**
  - Recall chỉ 51,1% với khách rời mạng mà không khiếu nại (có khiếu nại: 100%).
  - Dữ liệu từ một nhà mạng tại Iran, chưa kiểm chứng ở nhà mạng hoặc thời điểm khác.
  - Giá trị ngoài khoảng đã học cho kết quả kém tin cậy; ứng dụng sẽ cảnh báo.
  - Hệ số thể hiện mối liên hệ, không phải nguyên nhân. Nguy cơ rời mạng cao không có nghĩa khách sẽ phản hồi ưu đãi.
