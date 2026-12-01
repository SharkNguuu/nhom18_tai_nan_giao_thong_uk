"""Ngoại lệ riêng và giao diện trừu tượng cho việc nạp dữ liệu."""
from abc import ABC, abstractmethod
from pathlib import Path


class LoiDuLieuError(Exception):
    """Lớp cha của mọi lỗi dữ liệu và cấu hình do chương trình chủ động phát ra."""


class ThieuCotError(LoiDuLieuError):
    """Bảng thiếu một hoặc nhiều cột bắt buộc."""


class BangRongError(LoiDuLieuError):
    """Bảng không có dòng nào."""


class CotToanThieuError(LoiDuLieuError):
    """Một cột bắt buộc có toàn bộ giá trị thiếu."""


class LoiCauHinhError(LoiDuLieuError):
    """Tệp cấu hình thiếu khoá hoặc sai kiểu."""


class BoNapDuLieu(ABC):
    """Giao diện chung cho mọi bộ nạp dữ liệu theo định dạng tệp."""

    def __init__(self, duong_dan):
        self._duong_dan = Path(duong_dan)

    @property
    def duong_dan(self) -> Path:
        """Đường dẫn tới tệp nguồn."""
        return self._duong_dan

    @abstractmethod
    def nap(self):
        """Đọc tệp nguồn và trả về dữ liệu."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}({str(self._duong_dan)!r})"