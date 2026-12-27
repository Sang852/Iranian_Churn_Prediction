# Data dictionary

Điền mỗi cột trong file CSV thành một dòng. Vai trò là feature, target hoặc ID.

| Tên biến | Ý nghĩa | Kiểu | Đơn vị | Vai trò | Thời điểm có sẵn |
|---|---|---|---|---|---|
| Call Failure | Số cuộc gọi lỗi | Số nguyên | cuộc | feature | Cuối tháng 9 |
| Complains | Có khiếu nại: 0 không, 1 có | Nhị phân | - | feature | Cuối tháng 9 |
| Subscription Length | Thời gian thuê bao | Số nguyên | tháng | feature | Cuối tháng 9 |
| Charge Amount | Mức phí, số lớn là phí cao | Thứ bậc 0-10 | bậc | feature | Cuối tháng 9 |
| Seconds of Use | Tổng thời gian gọi | Số nguyên | giây | feature | Cuối tháng 9 |
| Frequency of use | Tổng số cuộc gọi | Số nguyên | cuộc | feature | Cuối tháng 9 |
| Frequency of SMS | Tổng số tin nhắn | Số nguyên | tin | feature | Cuối tháng 9 |
| Distinct Called Numbers | Số lượng số điện thoại khác nhau đã gọi | Số nguyên | số | feature | Cuối tháng 9 |
| Age Group | Nhóm tuổi, 1 trẻ nhất, 5 lớn nhất | Thứ bậc 1-5 | nhóm | feature | Cuối tháng 9 |
| Tariff Plan | Gói cước: 1 trả trước, 2 hợp đồng | Nhị phân | - | feature | Cuối tháng 9 |
| Status | Trạng thái: 1 hoạt động, 2 không hoạt động | Nhị phân | - | feature | Cuối tháng 9 |
| Age | Tuổi đại diện của nhóm tuổi (suy ra từ dữ liệu) | Số nguyên | tuổi | feature | Cuối tháng 9 |
| Customer Value | Giá trị khách hàng do nhà mạng tính | Số thực | không công bố | feature | Cuối tháng 9 |
| Churn | Rời mạng: 0 không, 1 có | Nhị phân | - | target | Cuối tháng 12 |
| Charge Amount | 7 dòng có mức 10, tài liệu UCI chỉ ghi 0-9 | Giữ lại, coi là mức cao nhất |