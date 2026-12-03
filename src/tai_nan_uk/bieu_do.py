"""Vẽ và lưu các biểu đồ của dự án."""
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError
# Mã day_of_week của dữ liệu STATS19: 1 là Chủ nhật, 2 là Thứ hai, ..., 7 là Thứ bảy.
_TEN_THU = ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"]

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
    @staticmethod
    def _gan_nhan(ma: pd.Series, nhan: dict[str, str] | None) -> pd.Series:
        """Đổi mã số thành nhãn chữ.

        Tham so:
            ma: cột mã số nguyên.
            nhan: từ điển mã (dạng chuỗi) sang nhãn; None thì giữ nguyên mã.

        Tra ve:
            Cột nhãn; mã không có trong nhan được giữ ở dạng chuỗi.
        """
        chuoi = ma.astype(int).astype(str)        
        return chuoi.map(lambda m: (nhan or {}).get(m, m))

    def ve_so_vu_theo_loai_duong(
        self, bang: pd.DataFrame, nhan: dict[str, str] | None = None
    ) -> Figure:
        """Vẽ biểu đồ cột số vụ tai nạn theo loại đường.

        Tham so:
            bang: bảng có cột road_type (mã số).
            nhan: từ điển mã sang tên loại đường; None thì hiện mã số.

        Tra ve:
            Đối tượng Figure; mã không xác định theo cấu hình bị bỏ qua.

        Ngoai le:
            BangRongError: khi bảng không có dòng nào.
            ThieuCotError: khi bảng thiếu cột road_type.
        """
        self.kiem_tra_bang(bang, ["road_type"])
        khong_xac_dinh = self._cau_hinh.nguong.get("ma_khong_xac_dinh", [-1])
        ma = pd.to_numeric(bang["road_type"], errors="coerce").dropna()
        ma = ma[~ma.isin(khong_xac_dinh)]
        so_vu = self._gan_nhan(ma, nhan).value_counts()

        hinh = Figure(figsize=(8, 5))
        truc = hinh.subplots()
        truc.bar(so_vu.index, so_vu.values)
        truc.tick_params(axis="x", rotation=30)
        truc.set_xlabel("Loại đường")
        truc.set_ylabel("Số vụ tai nạn")
        truc.set_title("Số vụ tai nạn theo loại đường")
        return hinh

    def ve_ty_le_nghiem_trong_theo_loai_duong(
        self, bang: pd.DataFrame, nhan: dict[str, str] | None = None
    ) -> Figure:
        """Vẽ biểu đồ cột tỷ lệ vụ nghiêm trọng (tử vong hoặc nặng) theo loại đường.

        Tham so:
            bang: bảng có cột road_type và collision_severity (mã số).
            nhan: từ điển mã sang tên loại đường; None thì hiện mã số.

        Tra ve:
            Đối tượng Figure; dòng có mã không xác định bị bỏ qua.

        Ngoai le:
            BangRongError: khi bảng không có dòng nào.
            ThieuCotError: khi bảng thiếu một trong hai cột.
        """
        self.kiem_tra_bang(bang, ["road_type", "collision_severity"])
        nguong = self._cau_hinh.nguong
        khong_xac_dinh = nguong.get("ma_khong_xac_dinh", [-1])
        nghiem_trong = nguong.get("nghiem_trong", [1, 2])

        du_lieu = (
            bang[["road_type", "collision_severity"]]
            .apply(pd.to_numeric, errors="coerce")
            .dropna()
        )
        hop_le = ~du_lieu["road_type"].isin(khong_xac_dinh) & ~du_lieu[
            "collision_severity"
        ].isin(khong_xac_dinh)
        du_lieu = du_lieu[hop_le].copy()
        du_lieu["loai_duong"] = self._gan_nhan(du_lieu["road_type"], nhan)
        du_lieu["nghiem_trong"] = du_lieu["collision_severity"].isin(nghiem_trong)
        ty_le = (
            du_lieu.groupby("loai_duong")["nghiem_trong"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )

        hinh = Figure(figsize=(8, 5))
        truc = hinh.subplots()
        truc.bar(ty_le.index, ty_le.values)
        truc.tick_params(axis="x", rotation=30)
        truc.set_xlabel("Loại đường")
        truc.set_ylabel("Tỷ lệ vụ tử vong hoặc nặng (%)")
        truc.set_title("Tỷ lệ vụ nghiêm trọng theo loại đường")
        return hinh
    def ve_heatmap_thu_gio(self, bang: pd.DataFrame) -> Figure:
        """Vẽ heatmap số vụ tai nạn theo thứ trong tuần và giờ trong ngày.

        Tham so:
            bang: bảng có cột day_of_week (1 đến 7) và time ("HH:MM").

        Tra ve:
            Đối tượng Figure; dòng có thứ hoặc giờ không đọc được bị bỏ qua.

        Ngoai le:
            BangRongError: khi bảng không có dòng nào.
            ThieuCotError: khi bảng thiếu một trong hai cột.
        """
        self.kiem_tra_bang(bang, ["day_of_week", "time"])
        thu = pd.to_numeric(bang["day_of_week"], errors="coerce")
        gio = pd.to_datetime(bang["time"], format="%H:%M", errors="coerce").dt.hour
        du_lieu = pd.DataFrame({"thu": thu, "gio": gio}).dropna().astype(int)
        so_vu = (
            du_lieu.groupby(["thu", "gio"])
            .size()
            .unstack(fill_value=0)
            .reindex(index=range(1, 8), columns=range(24), fill_value=0)
        )

        hinh = Figure(figsize=(12, 5))
        truc = hinh.subplots()
        anh = truc.imshow(so_vu.values, aspect="auto", cmap="YlOrRd")
        truc.set_xticks(range(24))
        truc.set_yticks(range(7))
        truc.set_yticklabels(_TEN_THU)
        truc.set_xlabel("Giờ trong ngày")
        truc.set_ylabel("Thứ trong tuần")
        truc.set_title("Số vụ tai nạn theo thứ trong tuần và giờ")
        hinh.colorbar(anh, ax=truc, label="Số vụ")
        return hinh
    
    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và thư mục hình."""
        return f"{type(self).__name__}({str(self.thu_muc_hinh)!r})"

def ve_bieu_do(
    cau_hinh: CauHinh,
    bang: pd.DataFrame,
    tra_cuu: dict[str, dict[str, str]] | None = None,
) -> list[Path]:
    """Vẽ và lưu toàn bộ biểu đồ của dự án; điểm vào để chay.py gọi.

    Tham so:
        cau_hinh: cấu hình cung cấp thư mục lưu hình.
        bang: bảng có các cột time, day_of_week, road_type, collision_severity.
        tra_cuu: bảng tra cứu mã sang nhãn, ví dụ {"road_type": {"6": "..."}};
            None thì hiện mã số.

    Tra ve:
        Danh sách đường dẫn các tệp hình đã lưu.

    Ngoai le:
        BangRongError: khi bảng không có dòng nào.
        ThieuCotError: khi bảng thiếu cột cần cho một biểu đồ.
        OSError: khi không ghi được tệp.
    """
    bo_ve = BoVeBieuDo(cau_hinh)
    nhan_duong = (tra_cuu or {}).get("road_type")
    cac_hinh = {
        "so_vu_theo_gio": bo_ve.ve_so_vu_theo_gio(bang),
        "so_vu_theo_loai_duong": bo_ve.ve_so_vu_theo_loai_duong(bang, nhan_duong),
        "ty_le_nghiem_trong_theo_loai_duong": bo_ve.ve_ty_le_nghiem_trong_theo_loai_duong(
            bang, nhan_duong
        ),
        "heatmap_thu_gio": bo_ve.ve_heatmap_thu_gio(bang),
    }
    return [bo_ve.luu_hinh(hinh, ten) for ten, hinh in cac_hinh.items()]