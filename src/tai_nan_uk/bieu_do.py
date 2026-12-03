"""Vẽ và lưu các biểu đồ của dự án."""
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError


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
    @staticmethod
    def kiem_tra_bang(bang: pd.DataFrame, cot: list[str]) -> None:
        """Kiểm tra bảng có dữ liệu và đủ cột trước khi vẽ.

        Tham so:
            bang: bảng cần vẽ.
            cot: danh sách cột bắt buộc.

        Ngoai le:
            BangRongError: khi bảng không có dòng nào.
            ThieuCotError: khi bảng thiếu một hoặc nhiều cột.
        """
        if bang.empty:
            raise BangRongError("Bảng không có dòng nào để vẽ")
        thieu = [c for c in cot if c not in bang.columns]
        if thieu:
            raise ThieuCotError(f"Bảng thiếu cột: {thieu}")

    def ve_so_vu_theo_gio(self, bang: pd.DataFrame) -> Figure:
        """Vẽ biểu đồ cột số vụ tai nạn theo giờ trong ngày.

        Tham so:
            bang: bảng có cột time, định dạng "HH:MM".

        Tra ve:
            Đối tượng Figure; giờ không đọc được bị bỏ qua.

        Ngoai le:
            BangRongError: khi bảng không có dòng nào.
            ThieuCotError: khi bảng thiếu cột time.
        """
        self.kiem_tra_bang(bang, ["time"])
        gio = pd.to_datetime(bang["time"], format="%H:%M", errors="coerce").dt.hour
        so_vu = gio.value_counts().reindex(range(24), fill_value=0).sort_index()

        hinh = Figure(figsize=(10, 5))
        truc = hinh.subplots()
        truc.bar(so_vu.index, so_vu.values)
        truc.set_xticks(range(24))
        truc.set_xlabel("Giờ trong ngày")
        truc.set_ylabel("Số vụ tai nạn")
        truc.set_title("Số vụ tai nạn theo giờ trong ngày")
        return hinh
    
    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và thư mục hình."""
        return f"{type(self).__name__}({str(self.thu_muc_hinh)!r})"