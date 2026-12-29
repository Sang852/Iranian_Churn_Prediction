"""Ứng dụng web. Chạy: python -m uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.dashboard import DEMO_FILES, load_demo_scores, load_eda, load_evaluation
from app.predictor import ChurnPredictor
from app.schemas import TRAINING_RANGES, ScoreRequest, ScoreResponse

APP_DIR = Path(__file__).resolve().parent
FIGURES_DIR = APP_DIR.parent / "reports" / "figures"


@asynccontextmanager
async def lifespan(app):
    """Nạp mô hình một lần khi khởi động, không nạp lại ở mỗi request."""
    try:
        app.state.predictor = ChurnPredictor()
    except FileNotFoundError:
        app.state.predictor = None
    yield


app = FastAPI(title="Dự đoán khách hàng viễn thông rời mạng", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
app.mount("/figures", StaticFiles(directory=FIGURES_DIR, check_dir=False), name="figures")
templates = Jinja2Templates(directory=APP_DIR / "templates")


def format_decimal(value, digits=3):
    """Viết số thập phân kiểu Việt Nam: 0,765."""
    return f"{value:.{digits}f}".replace(".", ",")


def format_percent(value):
    """Viết phần trăm; không làm tròn thành 0% hay 100% tuyệt đối."""
    if 0 < value < 0.001:
        return "<0,1%"
    if 0.999 < value < 1:
        return ">99,9%"
    return format_decimal(value * 100, 1) + "%"


def format_thousands(value):
    """Viết số nguyên có dấu chấm ngăn cách: 2.280."""
    return f"{value:,}".replace(",", ".")


templates.env.filters["thousands"] = format_thousands
templates.env.filters["decimal"] = format_decimal
templates.env.filters["percent"] = format_percent


def describe_error(error):
    """Đổi lỗi kiểm tra đầu vào sang câu tiếng Việt dễ hiểu."""
    context = error.get("ctx", {})
    messages = {
        "missing": "Thiếu giá trị",
        "extra_forbidden": "Trường không được phép",
        "string_pattern_mismatch": "Mã khách hàng phải có dạng KH và 1-6 chữ số, ví dụ KH001",
        "greater_than_equal": f"Giá trị phải từ {context.get('ge')} trở lên",
        "less_than_equal": f"Giá trị phải từ {context.get('le')} trở xuống",
        "int_parsing": "Giá trị phải là số nguyên",
        "int_from_float": "Giá trị phải là số nguyên",
        "int_type": "Giá trị phải là số nguyên",
        "too_short": "Cần ít nhất 1 khách hàng",
        "too_long": "Tối đa 1000 khách hàng mỗi lần",
        "json_invalid": "Nội dung gửi lên không phải JSON hợp lệ",
    }
    return messages.get(error["type"], "Giá trị không hợp lệ")


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    """Trả mã 422 kèm vị trí và lý do lỗi, không nhắc lại dữ liệu người dùng gửi."""
    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"][1:]),
            "message": describe_error(error),
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"errors": errors})


def get_predictor(request: Request):
    if request.app.state.predictor is None:
        raise HTTPException(503, "Chưa có mô hình. Hãy chạy: python -m src.train")
    return request.app.state.predictor


@app.post("/api/churn-score", response_model=ScoreResponse)
def churn_score(payload: ScoreRequest, request: Request):
    """Nhận danh sách khách hàng, trả xác suất rời mạng và nhóm ưu tiên."""
    predictor = get_predictor(request)
    return {
        "threshold": predictor.contact_threshold,
        "results": predictor.score(payload.customers),
    }


@app.get("/api/model-info")
def model_info(request: Request):
    """Thông tin mô hình dùng cho dashboard."""
    return get_predictor(request).metadata


def render(request, name, **context):
    """Dựng trang HTML, luôn kèm các ngưỡng để vẽ thước nguy cơ."""
    predictor = get_predictor(request)
    context["thresholds"] = sorted(predictor.thresholds)
    context["contact_threshold"] = predictor.contact_threshold
    return templates.TemplateResponse(request, name, context)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index_page(request: Request):
    """Màn hình 1: giới thiệu và phạm vi."""
    return render(request, "index.html", demo=load_demo_scores(get_predictor(request)))


@app.get("/explore", response_class=HTMLResponse, include_in_schema=False)
def explore_page(request: Request):
    """Màn hình 2: khám phá dữ liệu huấn luyện."""
    return render(request, "explore.html", eda=load_eda())


@app.get("/predict", response_class=HTMLResponse, include_in_schema=False)
def predict_page(request: Request):
    """Màn hình 3: nhập form hoặc tải CSV."""
    return render(request, "predict.html", ranges=TRAINING_RANGES)


@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
def dashboard_page(request: Request):
    """Màn hình 4: kết quả đánh giá, top nguy cơ và model card."""
    predictor = get_predictor(request)
    return render(
        request, "dashboard.html",
        metadata=predictor.metadata,
        evaluation=load_evaluation(predictor.metadata),
        demo=load_demo_scores(predictor)[:10])


@app.get("/demo/{name}.csv", include_in_schema=False)
def demo_csv(name: str):
    """Các tệp CSV mẫu, dùng mã giả."""
    if name not in DEMO_FILES:
        raise HTTPException(404, "Không có tệp mẫu này")
    file = DEMO_FILES[name]
    return FileResponse(file, media_type="text/csv", filename=file.name)
