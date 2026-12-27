"""Bước 0: tải dữ liệu gốc từ UCI. Chạy: python -m src.download

Ra: data/raw/Customer Churn.csv, đã đối chiếu SHA-256.
"""
import hashlib
import io
import zipfile
from pathlib import Path
from urllib.request import urlopen

URL = "https://archive.ics.uci.edu/static/public/563/iranian+churn+dataset.zip"
FILE_NAME = "Customer Churn.csv"
SHA256 = "90d5fb6bd1630cd4de4b4d28fcf8b4cb92a8f6ab7484605b0799d47386f7dbe1"
RAW_DIR = Path("data/raw")


def extract_csv(zip_bytes):
    """Lấy file CSV trong tệp nén, báo lỗi nếu nội dung khác bản đã dùng."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        member = next(name for name in archive.namelist() if name.endswith(FILE_NAME))
        content = archive.read(member)
    if hashlib.sha256(content).hexdigest() != SHA256:
        raise ValueError("Checksum không khớp: file trên UCI khác bản dùng trong báo cáo.")
    return content


def main():
    target = RAW_DIR / FILE_NAME
    if target.exists():
        print(f"Đã có {target}, không tải lại.")
        return
    with urlopen(URL, timeout=60) as response:
        content = extract_csv(response.read())
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    print(f"Đã tải {target}")


if __name__ == "__main__":
    main()
