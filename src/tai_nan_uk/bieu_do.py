"""Vẽ và lưu các biểu đồ của dự án."""
from pathlib import Path

from .cau_hinh import CauHinh


class BoVeBieuDo:
    """Vẽ biểu đồ từ dữ liệu đã xử lý và lưu vào thư mục hình."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khởi tạo bộ vẽ biểu đồ.

        Tham so:
            cau_hinh: cấu hình cung cấp đường dẫn thư mục hình.
        """
        self._cau_hinh = cau_hinh

    @property
    def thu_muc_hinh(self) -> Path:
        """Thư mục lưu các hình biểu đồ."""
        return self._cau_hinh.duong_dan("hinh")

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và thư mục hình."""
        return f"{type(self).__name__}({str(self.thu_muc_hinh)!r})"