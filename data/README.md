# Dữ liệu

- Tên: Iranian Churn Dataset
- Nguồn: https://archive.ics.uci.edu/dataset/563/iranian%2Bchurn%2Bdataset
- Quy mô theo đề bài: 3.150 khách hàng, 13 đặc trưng
- Ngày tải: 25/12/2026
- Tên file: Customer Churn.csv
- Checksum SHA-256: 90D5FB6BD1630CD4DE4B4D28FCF8B4CB92A8F6AB7484605B0799D47386F7DBE1
- Giấy phép: CC BY 4.0 (được dùng và chỉnh sửa, phải ghi nguồn)
- Trích dẫn: Iranian Churn [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5JW3Z

## Thư mục con

- `raw/`: file gốc tải về, không sửa tay
- `processed/`: train, test do `src/data.py` tạo ra
- `demo/`: CSV nhỏ dùng mã khách hàng giả để demo web

## Chất lượng dữ liệu

File gốc có 3.150 dòng, 14 cột (13 đặc trưng và nhãn Churn).

| Kiểm tra | Kết quả | Quyết định |
|---|---|---|
| Giá trị thiếu | Không có | Không cần điền giá trị thiếu |
| Kiểu dữ liệu | 14 cột đều là số | Không cần chuyển kiểu |
| Dòng trùng hoàn toàn | 300 dòng | Loại bỏ, còn 2.850 dòng |
| Giá trị âm | Không có | Giữ nguyên |
| Tuổi | Chỉ có 15, 25, 30, 45, 55 | Giữ nguyên, xem xét trùng thông tin với Age Group |
| Khách có 0 giây gọi | 107 dòng, số lần gọi cũng bằng 0 | Giữ lại vì hợp lý |
| Cùng đặc trưng, khác nhãn | 28 dòng (14 cặp) | Giữ lại, ghi nhận là giới hạn |
| Charge Amount | 7 dòng có mức 10, tài liệu UCI chỉ ghi 0-9 | Giữ lại, coi là mức cao nhất |
| Ngoại lệ (IQR, trên train) | 609/2.280 dòng (26,7%) có ít nhất một ngoại lệ | Giữ lại vì là giá trị hợp lý, không phải lỗi |

### Phân bố nhãn Churn (sau khi loại trùng)

- Không rời mạng: 2.404 (84,4%)
- Rời mạng: 446 (15,6%)

Dữ liệu mất cân bằng nên không dùng accuracy làm chỉ số chính, mà dùng
PR-AUC, recall, precision và F1. Khi chia tập có dùng stratify.

### Các dòng bị loại

Loại 300 dòng trùng hoàn toàn ở cả 14 cột trước khi chia tập, để tránh cùng
một bản ghi xuất hiện ở cả train và test.

Hạn chế: dữ liệu không có mã khách hàng nên không khẳng định được mọi dòng
trùng đều là lỗi sao chép.
