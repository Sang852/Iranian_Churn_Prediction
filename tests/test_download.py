"""Kiểm tra bước tải dữ liệu mà không cần mạng: checksum sai thì phải báo lỗi."""
import io
import zipfile

import pytest

from src.download import FILE_NAME, extract_csv


def test_wrong_checksum_is_rejected():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(FILE_NAME, "sai noi dung")
    with pytest.raises(ValueError):
        extract_csv(buffer.getvalue())
