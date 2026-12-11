"""Ngoại lệ riêng của dự án và giao diện trừu tượng cho việc nạp dữ liệu."""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class LoiDuLieuError(Exception):
    """Lớp cha của mọi lỗi dữ liệu và cấu hình do chương trình chủ động phát ra.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class ThieuCotError(LoiDuLieuError):
    """Bảng thiếu một hoặc nhiều cột bắt buộc.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class BangRongError(LoiDuLieuError):
    """Bảng không có dòng nào.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class CotToanThieuError(LoiDuLieuError):
    """Một cột bắt buộc có toàn bộ giá trị thiếu.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class LoiCauHinhError(LoiDuLieuError):
    """Tệp cấu hình thiếu khoá, sai kiểu hoặc không xác định được tệp nguồn.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class TepKhongTonTaiError(LoiDuLieuError):
    """Tệp hoặc thư mục dữ liệu không tồn tại.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class LoiHopNhatError(LoiDuLieuError):
    """Hai bảng không ghép được theo khoá, ví dụ khoá bị trùng ở bảng vụ tai nạn.

    Tham so:
        *args: thông điệp lỗi, truyền giống như Exception.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong phat sinh.
    """


class BoNapDuLieu(ABC):
    """Giao diện chung cho mọi bộ nạp dữ liệu theo định dạng tệp.

    Mỗi định dạng nguồn (CSV, JSON) là một lớp con cài đè phương thức nap().

    Tham so:
        duong_dan: đường dẫn tới tệp nguồn (xem __init__).

    Tra ve:
        Khong co (dùng nap() để lấy dữ liệu).

    Ngoai le:
        TypeError: khi tạo trực tiếp lớp trừu tượng này thay vì một lớp con.
    """

    def __init__(self, duong_dan: str | Path) -> None:
        """Khởi tạo bộ nạp.

        Tham so:
            duong_dan: đường dẫn tới tệp nguồn.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong phat sinh.
        """
        self._duong_dan = Path(duong_dan)

    @property
    def duong_dan(self) -> Path:
        """Đường dẫn tới tệp nguồn.

        Tham so:
            Khong co.

        Tra ve:
            Đối tượng Path của tệp nguồn.

        Ngoai le:
            Khong phat sinh.
        """
        return self._duong_dan

    @abstractmethod
    def nap(self) -> Any:
        """Đọc tệp nguồn và trả về dữ liệu.

        Tham so:
            Khong co.

        Tra ve:
            Dữ liệu đã đọc; kiểu cụ thể do lớp con quyết định.

        Ngoai le:
            TepKhongTonTaiError: khi tệp nguồn không tồn tại.
            LoiDuLieuError: khi nội dung tệp không đọc được hoặc không hợp lệ.
        """

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và đường dẫn tệp.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta doi tuong.

        Ngoai le:
            Khong phat sinh.
        """
        return f"{type(self).__name__}({str(self._duong_dan)!r})"
