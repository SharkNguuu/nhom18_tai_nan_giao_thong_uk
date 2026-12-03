"""Vẽ và lưu các biểu đồ của dự án."""
from pathlib import Path

from matplotlib.figure import Figure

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

    def luu_hinh(self, hinh: Figure, ten: str) -> Path:
        """Lưu một hình thành tệp PNG trong thư mục hình.

        Tham so:
            hinh: đối tượng Figure cần lưu.
            ten: tên tệp, không gồm phần mở rộng.

        Tra ve:
            Đường dẫn tệp đã lưu.

        Ngoai le:
            OSError: khi không ghi được tệp.
        """
        self.thu_muc_hinh.mkdir(parents=True, exist_ok=True)
        duong_dan = self.thu_muc_hinh / f"{ten}.png"
        hinh.savefig(duong_dan, dpi=150, bbox_inches="tight")
        return duong_dan

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và thư mục hình."""
        return f"{type(self).__name__}({str(self.thu_muc_hinh)!r})"