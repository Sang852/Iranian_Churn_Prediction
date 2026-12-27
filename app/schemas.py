"""Kiểm tra đầu vào của API: kiểu dữ liệu, miền giá trị, trường bị thiếu."""
from pydantic import BaseModel, ConfigDict, Field

# Tên trường trong JSON -> tên cột trong dữ liệu huấn luyện
FIELD_TO_COLUMN = {
    "call_failure": "Call Failure",
    "complains": "Complains",
    "subscription_length": "Subscription Length",
    "charge_amount": "Charge Amount",
    "seconds_of_use": "Seconds of Use",
    "frequency_of_use": "Frequency of use",
    "frequency_of_sms": "Frequency of SMS",
    "distinct_called_numbers": "Distinct Called Numbers",
    "age_group": "Age Group",
    "tariff_plan": "Tariff Plan",
    "status": "Status",
}

# Khoảng giá trị mô hình đã thấy trong tập train.
# Ngoài khoảng này vẫn dự đoán, nhưng phải cảnh báo người dùng.
TRAINING_RANGES = {
    "call_failure": (0, 36),
    "subscription_length": (3, 46),
    "seconds_of_use": (0, 17090),
    "frequency_of_use": (0, 255),
    "frequency_of_sms": (0, 515),
    "distinct_called_numbers": (0, 97),
}


class Customer(BaseModel):
    """Một khách hàng. Trường lạ (ví dụ số điện thoại) bị từ chối."""
    model_config = ConfigDict(extra="forbid")

    customer_code: str = Field(pattern=r"^KH\d{1,6}$", description="Mã giả, ví dụ KH001")
    call_failure: int = Field(ge=0, description="Số cuộc gọi lỗi")
    complains: int = Field(ge=0, le=1, description="0: không khiếu nại, 1: có")
    subscription_length: int = Field(ge=0, description="Thời gian thuê bao (tháng)")
    charge_amount: int = Field(ge=0, le=10, description="Mức phí, 0 đến 10")
    seconds_of_use: int = Field(ge=0, description="Tổng thời gian gọi (giây)")
    frequency_of_use: int = Field(ge=0, description="Tổng số cuộc gọi")
    frequency_of_sms: int = Field(ge=0, description="Tổng số tin nhắn")
    distinct_called_numbers: int = Field(ge=0, description="Số lượng số khác nhau đã gọi")
    age_group: int = Field(ge=1, le=5, description="Nhóm tuổi, 1 trẻ nhất, 5 lớn nhất")
    tariff_plan: int = Field(ge=1, le=2, description="1: trả trước, 2: hợp đồng")
    status: int = Field(ge=1, le=2, description="1: hoạt động, 2: không hoạt động")


class ScoreRequest(BaseModel):
    """Danh sách khách hàng cần chấm điểm."""
    model_config = ConfigDict(extra="forbid")

    customers: list[Customer] = Field(min_length=1, max_length=1000)


class CustomerScore(BaseModel):
    """Kết quả của một khách hàng."""
    customer_code: str
    churn_probability: float
    priority: str
    should_contact: bool
    warnings: list[str]


class ScoreResponse(BaseModel):
    threshold: float
    results: list[CustomerScore]
