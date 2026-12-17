"""Vẽ và lưu các biểu đồ của dự án từ bảng dữ liệu đã làm sạch."""
from collections.abc import Callable
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CotToanThieuError, LoiCauHinhError, ThieuCotError

_COT_TAT_CA = [
    "collision_index",
    "time",
    "day_of_week",
    "road_type",
    "collision_severity",
    "nhom_phuong_tien",
]


class BoVeBieuDo:
    """Vẽ biểu đồ từ bảng dữ liệu đã làm sạch và lưu thành tệp PNG.

    Tham so:
        cau_hinh: Cấu hình cung cấp các ngưỡng và thông tin phân tích
            (xem __init__).

    Tra ve:
        Không có (lớp không phải hàm; dùng các phương thức ve_* để lấy Figure).

    Ngoai le:
        LoiCauHinhError: Khi tạo đối tượng mà cấu hình thiếu khoá bắt buộc.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khởi tạo bộ vẽ biểu đồ và đọc một lần các giá trị cấu hình bắt buộc.

        Tham so:
            cau_hinh: Cấu hình cung cấp các ngưỡng và thông tin phân tích.

        Tra ve:
            Không có.

        Ngoai le:
            LoiCauHinhError: Khi cấu hình thiếu khoá bắt buộc, ten_thu không đủ
                mã thứ từ 1 đến 7, ma_cuoi_tuan không phải danh sách 1 đến 6 mã
                thứ, nhan_loai_duong không phải bảng mã sang nhãn, hoặc dpi_hinh
                không phải số nguyên từ 150 trở lên.
        """
        try:
            nguong = cau_hinh.nguong
            phan_tich = cau_hinh.phan_tich
            self._ma_khong_xac_dinh = nguong["ma_khong_xac_dinh"]
            self._nghiem_trong = nguong["nghiem_trong"]
            self._ma_loai_duong_loai_tru = nguong["ma_loai_duong_loai_tru_so_sanh"]
            self._ten_thu = phan_tich["ten_thu"]
            self._nhan_khong_xac_dinh = phan_tich["nhan_khong_xac_dinh"]
            self._ma_cuoi_tuan = phan_tich["ma_cuoi_tuan"]
            self._nhan_loai_duong = phan_tich["nhan_loai_duong"]
            self._dpi = phan_tich["dpi_hinh"]
        except KeyError as loi:
            raise LoiCauHinhError(f"Cấu hình thiếu khoá {loi}") from None
        thieu = [ma for ma in range(1, 8) if ma not in self._ten_thu]
        if thieu:
            raise LoiCauHinhError(f"phan_tich.ten_thu thiếu mã thứ: {thieu}")
        if (
            not isinstance(self._ma_cuoi_tuan, list)
            or not 0 < len(self._ma_cuoi_tuan) < 7
            or any(ma not in range(1, 8) for ma in self._ma_cuoi_tuan)
        ):
            raise LoiCauHinhError("phan_tich.ma_cuoi_tuan phải gồm 1 đến 6 mã thứ từ 1 đến 7")
        if not isinstance(self._nhan_loai_duong, dict):
            raise LoiCauHinhError("phan_tich.nhan_loai_duong phải là bảng mã sang nhãn")
        if not isinstance(self._dpi, int) or self._dpi < 150:
            raise LoiCauHinhError("phan_tich.dpi_hinh phải là số nguyên từ 150 trở lên")
        self._cau_hinh = cau_hinh

    def kiem_tra_bang(self, bang: pd.DataFrame, cot: list[str]) -> None:
        """Kiểm tra bảng có dữ liệu, đủ cột và không có cột toàn giá trị thiếu.

        Tham so:
            bang: Bảng dữ liệu cần kiểm tra trước khi vẽ.
            cot: Danh sách tên các cột bắt buộc.

        Tra ve:
            Không có.

        Ngoai le:
            BangRongError: Khi bảng không có dòng dữ liệu.
            ThieuCotError: Khi bảng thiếu một hoặc nhiều cột bắt buộc.
            CotToanThieuError: Khi một cột chỉ chứa giá trị thiếu hoặc mã không xác định.
        """
        if bang.empty:
            raise BangRongError("Bảng không có dòng nào để vẽ")
        thieu = [c for c in cot if c not in bang.columns]
        if thieu:
            raise ThieuCotError(f"Bảng thiếu cột: {thieu}")
        for c in cot:
            if (bang[c].isna() | bang[c].isin(self._ma_khong_xac_dinh)).all():
                raise CotToanThieuError(f"Cột {c!r} chỉ gồm giá trị thiếu")

    def luu_hinh(self, hinh: Figure, thu_muc_ra: str | Path, ten: str) -> Path:
        """Lưu một hình thành tệp PNG trong thư mục đầu ra.

        Tham so:
            hinh: Đối tượng Figure cần lưu.
            thu_muc_ra: Thư mục đầu ra, tự tạo nếu chưa tồn tại.
            ten: Tên tệp, không bao gồm phần mở rộng.

        Tra ve:
            Đường dẫn đến tệp PNG đã lưu.

        Ngoai le:
            OSError: Khi không thể tạo thư mục hoặc ghi tệp.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / f"{ten}.png"
        hinh.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        return duong_dan

    @staticmethod
    def _nhan_nam(bang: pd.DataFrame) -> str:
        """Tạo hậu tố năm cho tiêu đề hình từ cột date của bảng.

        Tham so:
            bang: Bảng dữ liệu cần lấy năm.

        Tra ve:
            Chuỗi dạng " (2024)" hoặc " (2023–2024)"; chuỗi rỗng nếu
            bảng không có cột date hoặc không đọc được ngày nào.

        Ngoai le:
            Khong co.
        """
        if "date" not in bang.columns:
            return ""
        ngay = pd.to_datetime(bang["date"], errors="coerce", dayfirst=True)
        nam = ngay.dt.year.dropna()
        if nam.empty:
            return ""
        dau, cuoi = int(nam.min()), int(nam.max())
        return f" ({dau})" if dau == cuoi else f" ({dau}–{cuoi})"

    @staticmethod
    def _doi_nhan(cot: pd.Series, nhan: dict[int, str]) -> pd.Series:
        """Chuyển mã số thành nhãn chữ; giá trị đã là chữ được giữ nguyên.

        Tham so:
            cot: Cột chứa mã số hoặc nhãn chữ.
            nhan: Từ điển ánh xạ từ mã số sang nhãn tương ứng.

        Tra ve:
            Cột nhãn dạng chuỗi; mã không có trong từ điển được giữ dưới dạng chuỗi.

        Ngoai le:
            Không có.
        """

        def doi(gia_tri: object) -> str:
            so = pd.to_numeric(gia_tri, errors="coerce")
            if pd.isna(so):
                return str(gia_tri)
            ma = int(so)
            return nhan.get(ma, str(ma))

        return cot.map(doi)

    def _moi_vu_mot_dong(self, bang: pd.DataFrame, cot: list[str]) -> pd.DataFrame:
        """Giữ một dòng cho mỗi vụ tai nạn để tránh đếm trùng.

        Bảng dữ liệu đã làm sạch có thể chứa nhiều dòng cho một vụ tai nạn
        do một vụ có nhiều phương tiện tham gia.

        Tham so:
            bang: Bảng dữ liệu tai nạn đã làm sạch.
            cot: Danh sách các cột cần giữ, ngoài collision_index.

        Tra ve:
            Bảng mới, mỗi collision_index chỉ xuất hiện một lần.
            Bảng đầu vào không bị thay đổi.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        cot_can = ["collision_index", *cot]
        self.kiem_tra_bang(bang, cot_can)
        return bang[cot_can].drop_duplicates("collision_index")

    def _gio_va_thu_moi_vu(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tạo bảng thứ và giờ xảy ra tai nạn, mỗi vụ tai nạn chỉ tính một lần.

        Các dòng có thứ hoặc giờ không hợp lệ sẽ bị loại bỏ.

        Tham so:
            bang: Bảng dữ liệu tai nạn đã làm sạch.

        Tra ve:
            Bảng gồm hai cột:
                thu: Thứ trong tuần, từ 1 đến 7.
                gio: Giờ xảy ra tai nạn, từ 0 đến 23.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        vu = self._moi_vu_mot_dong(bang, ["time", "day_of_week"])
        thu = pd.to_numeric(vu["day_of_week"], errors="coerce")
        gio = pd.to_datetime(vu["time"], format="%H:%M", errors="coerce").dt.hour
        return pd.DataFrame({"thu": thu, "gio": gio}).dropna().astype(int)

    def _ty_le_nghiem_trong(
        self,
        du_lieu: pd.DataFrame,
        cot_nhom: str,
        doi_nhom: Callable[[pd.Series], pd.Series],
        bo_nhan: str | None = None,
    ) -> pd.DataFrame:
        """Tính tỷ lệ phần trăm bản ghi nghiêm trọng theo từng nhóm.

        Tham so:
            du_lieu: Bảng có cột nhóm và collision_severity.
            cot_nhom: Tên cột dùng để phân chia nhóm.
            doi_nhom: Hàm chuyển giá trị nhóm thành nhãn hiển thị.
            bo_nhan: Nhãn nhóm cần loại khỏi kết quả; None nếu giữ tất cả.

        Tra ve:
            Bảng có chỉ mục là nhãn nhóm và hai cột ty_le, so_luong,
            được sắp xếp tăng dần theo tỷ lệ nghiêm trọng.

        Ngoai le:
            BangRongError: Khi không còn bản ghi hợp lệ để tính tỷ lệ.
        """
        nhom = du_lieu[cot_nhom]
        muc_do = pd.to_numeric(du_lieu["collision_severity"], errors="coerce")
        bo = (
            nhom.isna()
            | nhom.isin(self._ma_khong_xac_dinh)
            | muc_do.isna()
            | muc_do.isin(self._ma_khong_xac_dinh)
        )
        ket_qua = pd.DataFrame(
            {
                "nhom": doi_nhom(nhom[~bo]),
                "nghiem_trong": muc_do[~bo].isin(self._nghiem_trong),
            }
        )
        if bo_nhan is not None:
            ket_qua = ket_qua[ket_qua["nhom"] != bo_nhan]
        if ket_qua.empty:
            raise BangRongError("Không còn dòng hợp lệ để tính tỷ lệ nghiêm trọng")
        tong = ket_qua.groupby("nhom")["nghiem_trong"].agg(ty_le="mean", so_luong="size")
        tong["ty_le"] = tong["ty_le"] * 100
        return tong.sort_values("ty_le")

    @staticmethod
    def _ve_cot_ngang(ty_le: pd.DataFrame, nhan_x: str, nhan_y: str, tieu_de: str) -> Figure:
        """Vẽ biểu đồ cột ngang thể hiện tỷ lệ phần trăm của từng nhóm.

        Tham so:
            ty_le: Bảng dữ liệu chứa tỷ lệ và số lượng của từng nhóm.
            nhan_x: Nhãn trục hoành.
            nhan_y: Nhãn trục tung.
            tieu_de: Tiêu đề biểu đồ.

        Tra ve:
            Đối tượng Figure chứa biểu đồ cột ngang.

        Ngoai le:
            Không có.
        """
        nhan = [f"{ten} (n={so:,})" for ten, so in zip(ty_le.index, ty_le["so_luong"])]
        hinh = Figure(figsize=(9, 5))
        truc = hinh.subplots()
        thanh = truc.barh(
            nhan, ty_le["ty_le"].to_numpy(), label="Tỷ lệ vụ nghiêm trọng (%)"
        )
        truc.bar_label(thanh, fmt="%.1f%%", padding=3)
        truc.set_xlim(0, max(ty_le["ty_le"].max() * 1.15, 1))
        truc.set_xlabel(nhan_x)
        truc.set_ylabel(nhan_y)
        truc.set_title(tieu_de)
        truc.legend(loc="lower right")
        return hinh

    def ve_heatmap_thu_gio(self, bang: pd.DataFrame) -> Figure:
        """Vẽ heatmap số vụ tai nạn theo thứ trong tuần và giờ trong ngày.

        Mỗi vụ tai nạn chỉ được tính một lần, dù có nhiều phương tiện tham gia.

        Tham so:
            bang: Bảng dữ liệu đã làm sạch, có các cột collision_index,
                day_of_week và time theo định dạng HH:MM.

        Tra ve:
            Đối tượng Figure chứa biểu đồ heatmap.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        du_lieu = self._gio_va_thu_moi_vu(bang)
        so_vu = (
            du_lieu.groupby(["thu", "gio"])
            .size()
            .unstack(fill_value=0)
            .reindex(index=range(1, 8), columns=range(24), fill_value=0)
        )
        hinh = Figure(figsize=(12, 5))
        truc = hinh.subplots()
        anh = truc.imshow(so_vu.to_numpy(), aspect="auto", cmap="YlOrRd")
        truc.set_xticks(range(24))
        truc.set_yticks(range(7))
        truc.set_yticklabels([self._ten_thu[ma] for ma in range(1, 8)])
        truc.set_xlabel("Giờ trong ngày")
        truc.set_ylabel("Thứ trong tuần")
        truc.set_title(f"Số vụ tai nạn theo thứ trong tuần và giờ{self._nhan_nam(bang)}")
        hinh.colorbar(anh, ax=truc, label="Số vụ")
        return hinh

    def ve_ty_le_nghiem_trong_theo_loai_duong(self, bang: pd.DataFrame) -> Figure:
        """Vẽ biểu đồ cột ngang tỷ lệ vụ nghiêm trọng theo loại đường.

        Đơn vị là vụ tai nạn: mỗi vụ chỉ tính một lần.

        Tham so:
            bang: Bảng dữ liệu đã làm sạch, có các cột collision_index,
                road_type và collision_severity.

        Tra ve:
            Đối tượng Figure chứa biểu đồ.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        vu = self._moi_vu_mot_dong(bang, ["road_type", "collision_severity"])
        vu = vu[~vu["road_type"].isin(self._ma_loai_duong_loai_tru)]
        ty_le = self._ty_le_nghiem_trong(
            vu,
            "road_type",
            lambda cot: self._doi_nhan(cot, self._nhan_loai_duong),
        )
        return self._ve_cot_ngang(
            ty_le,
            "Tỷ lệ vụ tử vong hoặc chấn thương nặng (%)",
            "Loại đường",
            f"Tỷ lệ vụ nghiêm trọng theo loại đường{self._nhan_nam(bang)}",
        )

    def ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(self, bang: pd.DataFrame) -> Figure:
        """Vẽ biểu đồ cột ngang tỷ lệ vụ nghiêm trọng theo nhóm phương tiện.

        Đơn vị là vụ: mỗi cặp (collision_index, nhom_phuong_tien) chỉ đếm một lần.
        Vụ có xe thuộc nhiều nhóm được tính cho từng nhóm đó, nên tổng số vụ
        của các nhóm có thể lớn hơn tổng số vụ toàn bộ. Nhóm không xác định
        bị loại khỏi kết quả.

        Tham so:
            bang: Bảng dữ liệu đã làm sạch, có các cột collision_index,
                nhom_phuong_tien và collision_severity.

        Tra ve:
            Đối tượng Figure chứa biểu đồ.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        cot = ["collision_index", "nhom_phuong_tien", "collision_severity"]
        self.kiem_tra_bang(bang, cot)
        vu_theo_nhom = bang[cot].drop_duplicates(["collision_index", "nhom_phuong_tien"])
        ty_le = self._ty_le_nghiem_trong(
            vu_theo_nhom,
            "nhom_phuong_tien",
            lambda c: c.astype(str),
            bo_nhan=self._nhan_khong_xac_dinh,
        )
        return self._ve_cot_ngang(
            ty_le,
            "Tỷ lệ vụ tử vong hoặc nặng trong các vụ có xe thuộc nhóm (%)",
            "Nhóm phương tiện",
            f"Tỷ lệ vụ nghiêm trọng theo nhóm phương tiện{self._nhan_nam(bang)}",
        )

    def ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan(self, bang: pd.DataFrame) -> Figure:
        """Vẽ phân bố giờ trong ngày của các vụ, so sánh ngày làm việc với cuối tuần.

        Trục tung là tỷ lệ phần trăm số vụ trong từng nhóm ngày, nên hai nhóm có số
        ngày khác nhau vẫn so sánh được. Mỗi vụ tai nạn chỉ được tính một lần.

        Tham so:
            bang: Bảng dữ liệu đã làm sạch, có các cột collision_index,
                day_of_week và time theo định dạng HH:MM.

        Tra ve:
            Đối tượng Figure chứa biểu đồ.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
            CotToanThieuError: Khi cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
        """
        du_lieu = self._gio_va_thu_moi_vu(bang)
        la_cuoi_tuan = du_lieu["thu"].isin(self._ma_cuoi_tuan)
        ngay_lam_viec = [ma for ma in range(1, 8) if ma not in self._ma_cuoi_tuan]
        nhan_lam_viec = (
            f"Ngày làm việc ({self._ten_thu[ngay_lam_viec[0]]} đến "
            f"{self._ten_thu[ngay_lam_viec[-1]]})"
        )
        ten_cuoi_tuan = ", ".join(self._ten_thu[ma] for ma in self._ma_cuoi_tuan)
        nhan_cuoi_tuan = f"Cuối tuần ({ten_cuoi_tuan})"
        hinh = Figure(figsize=(10, 5))
        truc = hinh.subplots()
        cac_nhom = (
            (~la_cuoi_tuan, nhan_lam_viec),
            (la_cuoi_tuan, nhan_cuoi_tuan),
        )

        for loc, ten in cac_nhom:
            ty_le = (
                du_lieu.loc[loc, "gio"]
                .value_counts(normalize=True)
                .reindex(range(24), fill_value=0)
                .sort_index()
                * 100
            )
            truc.plot(range(24), ty_le.to_numpy(), marker="o", label=ten)
        truc.set_xticks(range(24))
        truc.set_ylim(bottom=0)
        truc.set_xlabel("Giờ trong ngày")
        truc.set_ylabel("Tỷ lệ số vụ trong nhóm ngày (%)")
        truc.set_title(
            "Phân bố giờ xảy ra tai nạn: ngày làm việc và cuối tuần"
            f"{self._nhan_nam(bang)}"
        )
        truc.legend()
        return hinh

    def ve_tat_ca(self, bang: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Vẽ và lưu toàn bộ biểu đồ của dự án.

        Tham so:
            bang: Bảng dữ liệu đã làm sạch, có các cột collision_index,
                time, day_of_week, road_type, collision_severity
                và nhom_phuong_tien.
            thu_muc_ra: Thư mục lưu các tệp PNG.

        Tra ve:
            Danh sách đường dẫn đến các tệp hình đã lưu.

        Ngoai le:
            BangRongError: Khi bảng không có dữ liệu.
            ThieuCotError: Khi bảng thiếu cột cần thiết.
            CotToanThieuError: Khi một cột bắt buộc chỉ chứa giá trị thiếu
                hoặc mã không xác định.
            OSError: Khi không thể ghi tệp.
        """
        self.kiem_tra_bang(bang, _COT_TAT_CA)
        cac_hinh = {
            "heatmap_thu_gio": self.ve_heatmap_thu_gio(bang),
            "ty_le_nghiem_trong_theo_loai_duong": (
                self.ve_ty_le_nghiem_trong_theo_loai_duong(bang)
            ),
            "ty_le_nghiem_trong_theo_nhom_phuong_tien": (
                self.ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang)
            ),
            "phan_bo_gio_ngay_lam_viec_cuoi_tuan": (
                self.ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan(bang)
            ),
        }
        return [self.luu_hinh(hinh, thu_muc_ra, ten) for ten, hinh in cac_hinh.items()]

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và cấu hình đang dùng.

        Tham so:
            Không có.

        Tra ve:
            Chuỗi dạng TenLop(cau_hinh).

        Ngoai le:
            Không có.
        """
        return f"{type(self).__name__}({self._cau_hinh!r})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ và lưu toàn bộ biểu đồ PNG thông qua BoVeBieuDo.

    Tham so:
        df: Bảng dữ liệu đã làm sạch, đọc từ data/processed/sach.csv
            với dtype={"collision_index": str} và low_memory=False.
        thu_muc_ra: Thư mục lưu các tệp PNG.

    Tra ve:
        Danh sách đường dẫn đến các tệp hình đã lưu.

    Ngoai le:
        BangRongError: Khi bảng không có dữ liệu.
        ThieuCotError: Khi bảng thiếu cột cần thiết.
        CotToanThieuError: Khi một cột bắt buộc chỉ chứa giá trị thiếu
            hoặc mã không xác định.
        LoiCauHinhError: Khi cấu hình thiếu khoá bắt buộc.
        OSError: Khi không thể ghi tệp.
    """
    return BoVeBieuDo(CauHinh.tu_tep()).ve_tat_ca(df, thu_muc_ra)
