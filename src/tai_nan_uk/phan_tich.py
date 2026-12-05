"""Tong hop va tra loi cau hoi phan tich tu bang tai nan da lam sach."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CotToanThieuError,
    LoiCauHinhError,
    ThieuCotError,
)


class BoPhanTich:
    """Tong hop so vu va tinh ty le vu nghiem trong theo nhom du lieu.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong phu trach cac phep tinh phan tich.

    Ngoai le:
        Khong phat sinh.
    """

    def __init__(self, cau_hinh: CauHinh | dict[str, Any]) -> None:
        """Khoi tao bo phan tich tu doi tuong CauHinh hoac tu dien cau hinh.

        Tham so:
            cau_hinh: CauHinh hoac tu dien co cac muc phan_tich va nguong.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu truong hoac co gia tri khong hop le.
        """
        if isinstance(cau_hinh, dict):
            du_lieu = deepcopy(cau_hinh)
            self._phan_tich = du_lieu.get("phan_tich", {})
            self._nguong = du_lieu.get("nguong", {})
        else:
            self._phan_tich = cau_hinh.phan_tich
            self._nguong = cau_hinh.nguong

        if not isinstance(self._phan_tich, dict) or not isinstance(self._nguong, dict):
            raise LoiCauHinhError("phan_tich va nguong phai la cac muc cau hinh dang tu dien")
        self._cot = self._phan_tich.get("cot", {})
        cot_bat_buoc = (
            "khoa_vu",
            "gio",
            "loai_duong",
            "muc_do_nghiem_trong",
            "gio_nhom",
        )
        if not isinstance(self._cot, dict) or any(
            not isinstance(self._cot.get(khoa), str) or not self._cot[khoa]
            for khoa in cot_bat_buoc
        ):
            raise LoiCauHinhError("phan_tich.cot phai khai bao day du ten cot")

        self._dinh_dang_gio = self._phan_tich.get("dinh_dang_gio")
        self._so_gio_trong_ngay = self._phan_tich.get("so_gio_trong_ngay")
        self._do_dai_khung_gio = self._phan_tich.get("do_dai_khung_gio")
        self._mau_nhan_khung_gio = self._phan_tich.get("nhan_khung_gio")
        self._so_chu_so_thap_phan = self._phan_tich.get("so_chu_so_thap_phan")
        if not isinstance(self._dinh_dang_gio, str) or not self._dinh_dang_gio:
            raise LoiCauHinhError("phan_tich.dinh_dang_gio phai la chuoi")
        if (
            not isinstance(self._so_gio_trong_ngay, int)
            or isinstance(self._so_gio_trong_ngay, bool)
            or self._so_gio_trong_ngay < 1
        ):
            raise LoiCauHinhError("so_gio_trong_ngay phai la so nguyen duong")
        if (
            not isinstance(self._do_dai_khung_gio, int)
            or isinstance(self._do_dai_khung_gio, bool)
            or self._do_dai_khung_gio < 1
            or self._so_gio_trong_ngay % self._do_dai_khung_gio != 0
        ):
            raise LoiCauHinhError("do_dai_khung_gio phai chia het so_gio_trong_ngay")
        if not isinstance(self._mau_nhan_khung_gio, str) or not self._mau_nhan_khung_gio:
            raise LoiCauHinhError("phan_tich.nhan_khung_gio phai la chuoi")
        try:
            self._mau_nhan_khung_gio.format(gio_bat_dau=0, gio_ket_thuc=1)
        except (IndexError, KeyError, ValueError) as loi:
            raise LoiCauHinhError("phan_tich.nhan_khung_gio sai mau") from loi
        if (
            not isinstance(self._so_chu_so_thap_phan, int)
            or isinstance(self._so_chu_so_thap_phan, bool)
            or self._so_chu_so_thap_phan < 0
        ):
            raise LoiCauHinhError("so_chu_so_thap_phan phai la so nguyen khong am")

        self._ma_nghiem_trong = self._nguong.get("nghiem_trong")
        self._ma_khong_xac_dinh = self._nguong.get("ma_khong_xac_dinh", [])
        if not isinstance(self._ma_nghiem_trong, list) or not isinstance(
            self._ma_khong_xac_dinh, list
        ):
            raise LoiCauHinhError("nguong.nghiem_trong va ma_khong_xac_dinh phai la danh sach")

    @property
    def khoa_vu(self) -> str:
        """Lay ten cot dinh danh mot vu tai nan.

        Tham so:
            Khong co.

        Tra ve:
            Ten cot khoa vu doc tu cau hinh.

        Ngoai le:
            Khong phat sinh.
        """
        return self._cot["khoa_vu"]

    @staticmethod
    def _cot_thieu(df: pd.DataFrame, cot: list[str]) -> list[str]:
        """Tim cac cot duoc yeu cau nhung khong co trong bang.

        Tham so:
            df: bang can kiem tra.
            cot: danh sach ten cot bat buoc.

        Tra ve:
            Danh sach ten cot con thieu.
        """
        return [ten for ten in cot if ten not in df.columns]

    def _kiem_tra_bang(self, df: pd.DataFrame, cot: list[str]) -> None:
        """Kiem tra bang co cot, dong va gia tri can dung.

        Tham so:
            df: bang can kiem tra.
            cot: danh sach cot bat buoc cho phep tinh toan.

        Ngoai le:
            ThieuCotError: khi bang khong co cot bat buoc.
            BangRongError: khi bang khong co dong.
            CotToanThieuError: khi mot cot bat buoc chi co gia tri thieu.
        """
        thieu = self._cot_thieu(df, cot)
        if thieu:
            raise ThieuCotError(f"Bang thieu cot: {thieu}")
        if df.empty:
            raise BangRongError("Bang khong co dong nao de phan tich")
        cot_rong = [ten for ten in cot if df[ten].isna().all()]
        if cot_rong:
            raise CotToanThieuError(f"Cot chi co gia tri thieu: {cot_rong}")

    def _la_ma_khong_xac_dinh(self, gia_tri: pd.Series) -> pd.Series:
        """Nhan dien cac ma khong xac dinh theo cau hinh.

        Tham so:
            gia_tri: cot ma danh muc can loc.

        Tra ve:
            Mat na True tai cac dong co ma khong xac dinh.
        """
        ket_qua = gia_tri.isin(self._ma_khong_xac_dinh)
        ma_so = pd.to_numeric(gia_tri, errors="coerce")
        for ma in self._ma_khong_xac_dinh:
            ma_so_cau_hinh = pd.to_numeric(pd.Series([ma]), errors="coerce").iloc[0]
            if pd.notna(ma_so_cau_hinh):
                ket_qua = ket_qua | ma_so.eq(ma_so_cau_hinh)
        return ket_qua

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Dem vu duy nhat va tinh so vu nghiem trong theo cac cot nhom.

        Tham so:
            df: bang tai nan da lam sach, co cot khoa va muc do nghiem trong.
            theo: danh sach cot dung de chia nhom; danh sach rong tinh tren toan bang.

        Tra ve:
            Bang co cot nhom, so_vu, so_vu_nghiem_trong, so_vu_co_muc_do va
            ty_le_nghiem_trong_phan_tram.

        Ngoai le:
            ThieuCotError: khi thieu cot nhom, cot khoa vu hoac cot muc do.
            BangRongError: khi bang khong co dong.
            CotToanThieuError: khi mot cot bat buoc chi co gia tri thieu.
        """
        if not all(isinstance(ten, str) for ten in theo):
            raise ThieuCotError("Moi cot nhom trong theo phai la ten chuoi")
        cot_nhom = list(dict.fromkeys(theo))
        cot_muc_do = self._cot["muc_do_nghiem_trong"]
        cot_can = list(dict.fromkeys([self.khoa_vu, cot_muc_do, *cot_nhom]))
        self._kiem_tra_bang(df, cot_can)

        du_lieu = df.loc[:, cot_can].copy(deep=True)
        du_lieu[cot_muc_do] = pd.to_numeric(du_lieu[cot_muc_do], errors="coerce")
        du_lieu = du_lieu.dropna(subset=[self.khoa_vu, *cot_nhom])
        for ten in cot_nhom:
            du_lieu = du_lieu.loc[~self._la_ma_khong_xac_dinh(du_lieu[ten])]

        cot_nghiem_trong = "_phan_tich_la_nghiem_trong"
        cot_co_muc_do = "_phan_tich_co_muc_do"
        du_lieu[cot_nghiem_trong] = du_lieu[cot_muc_do].isin(self._ma_nghiem_trong)
        du_lieu[cot_co_muc_do] = du_lieu[cot_muc_do].notna() & ~self._la_ma_khong_xac_dinh(
            du_lieu[cot_muc_do]
        )

        # Mot vu co the lap nhieu dong sau khi ghep voi bang vehicles.
        cot_su_kien = list(dict.fromkeys([*cot_nhom, self.khoa_vu]))
        su_kien = (
            du_lieu.groupby(cot_su_kien, sort=False, dropna=True)[
                [cot_nghiem_trong, cot_co_muc_do]
            ]
            .max()
            .reset_index()
        )
        if cot_nhom:
            ket_qua = (
                su_kien.groupby(cot_nhom, sort=False, dropna=True)
                .agg(
                    so_vu=(self.khoa_vu, "size"),
                    so_vu_nghiem_trong=(cot_nghiem_trong, "sum"),
                    so_vu_co_muc_do=(cot_co_muc_do, "sum"),
                )
                .reset_index()
            )
        else:
            ket_qua = pd.DataFrame(
                {
                    "so_vu": [len(su_kien)],
                    "so_vu_nghiem_trong": [int(su_kien[cot_nghiem_trong].sum())],
                    "so_vu_co_muc_do": [int(su_kien[cot_co_muc_do].sum())],
                }
            )

        # Mau so chi gom cac vu co ma muc do da biet.
        ket_qua["ty_le_nghiem_trong_phan_tram"] = [
            (
                100.0 * float(nghiem_trong) / float(co_muc_do)
                if co_muc_do
                else None
            )
            for nghiem_trong, co_muc_do in zip(
                ket_qua["so_vu_nghiem_trong"], ket_qua["so_vu_co_muc_do"]
            )
        ]
        for ten in ("so_vu", "so_vu_nghiem_trong", "so_vu_co_muc_do"):
            ket_qua[ten] = ket_qua[ten].astype("int64")
        return ket_qua

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tra loi cau hoi ve gio cao diem va muc nghiem trong theo loai duong.

        Tham so:
            df: bang tai nan da lam sach, moi dong co khoa vu, gio, duong va muc do.

        Tra ve:
            Tu dien cac ket qua don gian co the ghi vao JSON.

        Ngoai le:
            ThieuCotError: khi thieu mot cot bat buoc.
            BangRongError: khi bang khong co dong.
            CotToanThieuError: khi cot bat buoc chi co gia tri thieu hoac khong doc duoc.
        """
        cot_gio = self._cot["gio"]
        cot_duong = self._cot["loai_duong"]
        cot_muc_do = self._cot["muc_do_nghiem_trong"]
        cot_can = list(dict.fromkeys([self.khoa_vu, cot_gio, cot_duong, cot_muc_do]))
        self._kiem_tra_bang(df, cot_can)

        du_lieu = df.loc[:, cot_can].copy(deep=True)
        # Chuyen chuoi gio thanh so gio de gom vao cac khung trong cau hinh.
        thoi_gian = pd.to_datetime(
            du_lieu[cot_gio].astype("string"),
            format=self._dinh_dang_gio,
            errors="coerce",
        )
        hop_le = thoi_gian.notna()
        if not hop_le.any():
            raise CotToanThieuError(f"Cot {cot_gio!r} khong co gio hop le")

        cot_gio_nhom = self._cot["gio_nhom"]
        du_lieu = du_lieu.loc[hop_le].copy()
        gio = thoi_gian.loc[hop_le].dt.hour % self._so_gio_trong_ngay
        du_lieu[cot_gio_nhom] = (
            gio // self._do_dai_khung_gio
        ) * self._do_dai_khung_gio
        tong_gio = self.tong_hop(du_lieu, [cot_gio_nhom])
        if tong_gio.empty:
            raise CotToanThieuError("Khong co dong nao co khoa vu va gio hop le")
        # Neu nhieu khung dong vu nhat thi giu lai tat ca cac khung do.
        so_vu_cao_nhat = int(tong_gio["so_vu"].max())
        gio_cao_diem = sorted(
            int(gia_tri)
            for gia_tri in tong_gio.loc[
                tong_gio["so_vu"] == so_vu_cao_nhat, cot_gio_nhom
            ].tolist()
        )
        nhan_gio = [
            self._tao_nhan_khung_gio(gio_bat_dau)
            for gio_bat_dau in gio_cao_diem
        ]

        tong_duong = self.tong_hop(du_lieu, [cot_duong])
        co_ty_le = tong_duong.dropna(subset=["ty_le_nghiem_trong_phan_tram"])
        if co_ty_le.empty:
            raise CotToanThieuError(f"Cot {cot_muc_do!r} khong co muc do hop le")
        co_ty_le = co_ty_le.copy()
        co_ty_le["_nhan_nhom"] = co_ty_le[cot_duong].map(str)
        co_ty_le = co_ty_le.sort_values("_nhan_nhom", kind="mergesort")
        muc_cao = float(co_ty_le["ty_le_nghiem_trong_phan_tram"].max())
        muc_thap = float(co_ty_le["ty_le_nghiem_trong_phan_tram"].min())
        nhom_cao = co_ty_le.loc[
            co_ty_le["ty_le_nghiem_trong_phan_tram"] == muc_cao
        ]
        nhom_thap = co_ty_le.loc[
            co_ty_le["ty_le_nghiem_trong_phan_tram"] == muc_thap
        ]
        ket_qua_ty_le = "; ".join(
            f"{gia_tri}={self._dinh_dang_ty_le(ty_le)}%"
            for gia_tri, ty_le in zip(
                co_ty_le[cot_duong].map(str),
                co_ty_le["ty_le_nghiem_trong_phan_tram"],
            )
        )
        return {
            "khung_gio_cao_diem": ", ".join(nhan_gio),
            "so_vu_tai_nan_khung_gio_cao_diem": so_vu_cao_nhat,
            "ty_le_nghiem_trong_theo_loai_duong": ket_qua_ty_le,
            "loai_duong_ty_le_nghiem_trong_cao_nhat": self._nhan_nhom_ty_le(
                nhom_cao, cot_duong
            ),
            "loai_duong_ty_le_nghiem_trong_thap_nhat": self._nhan_nhom_ty_le(
                nhom_thap, cot_duong
            ),
            "chenh_lech_ty_le_nghiem_trong_diem_phan_tram": round(
                muc_cao - muc_thap, self._so_chu_so_thap_phan
            ),
        }

    def _tao_nhan_khung_gio(self, gio_bat_dau: int) -> str:
        """Tao nhan khung gio theo mau trong cau hinh.

        Tham so:
            gio_bat_dau: gio bat dau cua khung.

        Tra ve:
            Nhan khung gio da dinh dang.
        """
        gio_ket_thuc = (gio_bat_dau + self._do_dai_khung_gio) % self._so_gio_trong_ngay
        return self._mau_nhan_khung_gio.format(
            gio_bat_dau=gio_bat_dau,
            gio_ket_thuc=gio_ket_thuc,
        )

    def _dinh_dang_ty_le(self, ty_le: float) -> str:
        """Dinh dang ty le voi so chu so cau hinh quy dinh.

        Tham so:
            ty_le: ty le phan tram.

        Tra ve:
            Chuoi phan tram da lam tron.
        """
        return f"{ty_le:.{self._so_chu_so_thap_phan}f}"

    def _nhan_nhom_ty_le(self, bang: pd.DataFrame, cot_nhom: str) -> str:
        """Ghep nhan cac nhom cung co ty le cao nhat hoac thap nhat.

        Tham so:
            bang: cac dong nhom co cung ty le.
            cot_nhom: ten cot chua nhan nhom.

        Tra ve:
            Chuoi ten nhom kem ty le phan tram.
        """
        cac_nhan = bang[cot_nhom].map(str).tolist()
        ty_le = float(bang["ty_le_nghiem_trong_phan_tram"].iloc[0])
        nhan = ", ".join(cac_nhan)
        return f"{nhan} ({self._dinh_dang_ty_le(ty_le)}%)"

    def __repr__(self) -> str:
        """Mo ta ngan gon ten lop va cot dinh danh vu tai nan.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta doi tuong.

        Ngoai le:
            Khong phat sinh.
        """
        return f"BoPhanTich(khoa_vu={self.khoa_vu!r})"
