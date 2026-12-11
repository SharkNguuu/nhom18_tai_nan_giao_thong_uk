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
        cau_hinh: CauHinh hoac tu dien cau hinh.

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
            self._ma_loai_duong_loai_tru_so_sanh = self._nguong.get(
                "ma_loai_duong_loai_tru_so_sanh", []
            )
        else:
            self._phan_tich = cau_hinh.phan_tich
            self._nguong = cau_hinh.nguong
            self._ma_loai_duong_loai_tru_so_sanh = (
                cau_hinh.ma_loai_duong_loai_tru_so_sanh
            )

        if not isinstance(self._phan_tich, dict) or not isinstance(self._nguong, dict):
            raise LoiCauHinhError("phan_tich va nguong phai la cac muc cau hinh dang tu dien")
        if not isinstance(self._ma_loai_duong_loai_tru_so_sanh, list):
            raise LoiCauHinhError(
                "nguong.ma_loai_duong_loai_tru_so_sanh phai la danh sach"
            )
        self._cot = self._phan_tich.get("cot", {})
        self._ten_thu = self._phan_tich.get("ten_thu", {})
        self._nhan_khong_xac_dinh = self._phan_tich.get("nhan_khong_xac_dinh")
        cot_bat_buoc = (
            "khoa_vu",
            "gio",
            "thu",
            "loai_duong",
            "nhom_phuong_tien",
            "muc_do_nghiem_trong",
            "gio_nhom",
        )
        if not isinstance(self._cot, dict) or any(
            not isinstance(self._cot.get(khoa), str) or not self._cot[khoa]
            for khoa in cot_bat_buoc
        ):
            raise LoiCauHinhError("phan_tich.cot phai khai bao day du ten cot")
        self._cot_nhan_loai_duong = self._cot.get("loai_duong_nhan")
        if self._cot_nhan_loai_duong is not None and (
            not isinstance(self._cot_nhan_loai_duong, str)
            or not self._cot_nhan_loai_duong
        ):
            raise LoiCauHinhError("phan_tich.cot.loai_duong_nhan phai la ten cot")
        if not isinstance(self._ten_thu, dict) or any(
            isinstance(ma, bool)
            or not isinstance(ma, (int, str))
            or not isinstance(ten, str)
            or not ten
            for ma, ten in self._ten_thu.items()
        ):
            raise LoiCauHinhError("phan_tich.ten_thu phai la bang ma thu va ten thu")
        if (
            not isinstance(self._nhan_khong_xac_dinh, str)
            or not self._nhan_khong_xac_dinh.strip()
        ):
            raise LoiCauHinhError(
                "phan_tich.nhan_khong_xac_dinh phai la chuoi khong rong"
            )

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

        Ngoai le:
            Khong phat sinh.
        """
        return [ten for ten in cot if ten not in df.columns]

    def _kiem_tra_bang(self, df: pd.DataFrame, cot: list[str]) -> None:
        """Kiem tra bang co cot, dong va gia tri can dung.

        Tham so:
            df: bang can kiem tra.
            cot: danh sach cot bat buoc cho phep tinh toan.

        Tra ve:
            Khong co.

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

        Ngoai le:
            Khong phat sinh.
        """
        ket_qua = gia_tri.isin(self._ma_khong_xac_dinh)
        ma_so = pd.to_numeric(gia_tri, errors="coerce")
        for ma in self._ma_khong_xac_dinh:
            ma_so_cau_hinh = pd.to_numeric(pd.Series([ma]), errors="coerce").iloc[0]
            if pd.notna(ma_so_cau_hinh):
                ket_qua = ket_qua | ma_so.eq(ma_so_cau_hinh)
        nhan = gia_tri.astype("string").str.strip().str.casefold()
        nhan_khong_xac_dinh = self._nhan_khong_xac_dinh.strip().casefold()
        return ket_qua | nhan.eq(nhan_khong_xac_dinh).fillna(False)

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
        if isinstance(theo, str):
            raise LoiCauHinhError("theo phai la danh sach ten cot")
        if not all(isinstance(ten, str) for ten in theo):
            raise LoiCauHinhError("Moi cot nhom trong theo phai la ten chuoi")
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
        """Tra loi cau hoi ve gio cao diem va muc nghiem trong theo nhom.

        Tham so:
            df: bang tai nan da lam sach, co thu, gio, duong va nhom phuong tien.

        Tra ve:
            Tu dien cac ket qua ve khung thu-gio va ty le theo duong, phuong tien.

        Ngoai le:
            ThieuCotError: khi thieu mot cot bat buoc.
            BangRongError: khi bang khong co dong.
            CotToanThieuError: khi cot bat buoc chi co gia tri thieu hoac khong doc duoc.
        """
        cot_gio = self._cot["gio"]
        cot_thu = self._cot["thu"]
        cot_duong = self._cot["loai_duong"]
        cot_phuong_tien = self._cot["nhom_phuong_tien"]
        cot_muc_do = self._cot["muc_do_nghiem_trong"]
        cot_can = list(
            dict.fromkeys(
                [self.khoa_vu, cot_gio, cot_thu, cot_duong, cot_phuong_tien, cot_muc_do]
            )
        )
        if self._cot_nhan_loai_duong in df.columns:
            cot_can.append(self._cot_nhan_loai_duong)
        self._kiem_tra_bang(df, cot_can)

        du_lieu = df.loc[:, cot_can].copy(deep=True)
        thoi_gian = pd.to_datetime(
            du_lieu[cot_gio].astype("string"),
            format=self._dinh_dang_gio,
            errors="coerce",
        )
        hop_le = thoi_gian.notna()
        if not hop_le.any():
            raise CotToanThieuError(f"Cot {cot_gio!r} khong co gio hop le")

        cot_gio_nhom = self._cot["gio_nhom"]
        du_lieu_gio = du_lieu.loc[hop_le].copy()
        gio = thoi_gian.loc[hop_le].dt.hour % self._so_gio_trong_ngay
        du_lieu_gio[cot_gio_nhom] = (
            gio // self._do_dai_khung_gio
        ) * self._do_dai_khung_gio

        tong_thu_gio = self.tong_hop(du_lieu_gio, [cot_thu, cot_gio_nhom])
        if tong_thu_gio.empty:
            raise CotToanThieuError("Khong co dong nao co khoa vu, thu va gio hop le")
        so_vu_cao_nhat = int(tong_thu_gio["so_vu"].max())
        gio_cao_diem = tong_thu_gio.loc[
            tong_thu_gio["so_vu"] == so_vu_cao_nhat, [cot_thu, cot_gio_nhom]
        ]
        cap_thu_gio = sorted(
            {
                (str(thu), int(gio_bat_dau))
                for thu, gio_bat_dau in zip(
                    gio_cao_diem[cot_thu], gio_cao_diem[cot_gio_nhom]
                )
            }
        )
        nhan_thu_gio = [
            f"{self._tao_nhan_thu(thu, cot_thu)}, "
            f"{self._tao_nhan_khung_gio(gio_bat_dau)}"
            for thu, gio_bat_dau in cap_thu_gio
        ]

        duong = self._so_sanh_ty_le(
            du_lieu, cot_duong, self._cot_nhan_loai_duong
        )
        phuong_tien = self._so_sanh_ty_le(du_lieu, cot_phuong_tien)
        return {
            "khung_thu_gio_cao_diem": "; ".join(nhan_thu_gio),
            "so_vu_tai_nan_khung_thu_gio_cao_diem": so_vu_cao_nhat,
            "ty_le_nghiem_trong_theo_loai_duong": duong[0],
            "loai_duong_ty_le_nghiem_trong_cao_nhat": duong[1],
            "loai_duong_ty_le_nghiem_trong_thap_nhat": duong[2],
            "chenh_lech_ty_le_nghiem_trong_diem_phan_tram": duong[3],
            "ty_le_nghiem_trong_theo_nhom_phuong_tien": phuong_tien[0],
            "nhom_phuong_tien_ty_le_nghiem_trong_cao_nhat": phuong_tien[1],
            "nhom_phuong_tien_ty_le_nghiem_trong_thap_nhat": phuong_tien[2],
            "chenh_lech_ty_le_nghiem_trong_nhom_phuong_tien_diem_phan_tram": (
                phuong_tien[3]
            ),
        }

    def _so_sanh_ty_le(
        self, df: pd.DataFrame, cot_nhom: str, cot_nhan: str | None = None
    ) -> tuple[str, str, str, float]:
        """Tinh bang ty le, nhom cao nhat, nhom thap nhat va do chenh lech.

        Tham so:
            df: bang tai nan da lam sach.
            cot_nhom: cot chua loai duong hoac nhom phuong tien.

        Tra ve:
            Tuple gom bang ty le dang chuoi, nhom cao, nhom thap va do chenh lech.

        Ngoai le:
            CotToanThieuError: khi khong co nhom nao co muc do hop le.
        """
        cot_ty_le = "ty_le_nghiem_trong_phan_tram"
        tong_hop = self.tong_hop(df, [cot_nhom])
        co_ty_le = tong_hop.dropna(subset=[cot_ty_le])
        if co_ty_le.empty:
            raise CotToanThieuError(
                f"Cot {self._cot['muc_do_nghiem_trong']!r} khong co muc do hop le"
            )

        co_ty_le = co_ty_le.copy()
        co_ty_le["_nhan_nhom"] = co_ty_le[cot_nhom].map(str)
        co_ty_le = co_ty_le.sort_values("_nhan_nhom", kind="mergesort")
        cot_nhan_hien_thi = None
        if cot_nhan is not None and cot_nhan in df.columns:
            nhan_theo_ma = (
                df[[cot_nhom, cot_nhan]]
                .dropna(subset=[cot_nhom])
                .drop_duplicates(subset=[cot_nhom])
                .set_index(cot_nhom)[cot_nhan]
                .map(str)
            )
            cot_nhan_hien_thi = "_nhan_hien_thi"
            co_ty_le[cot_nhan_hien_thi] = co_ty_le[cot_nhom].map(nhan_theo_ma)
            co_ty_le[cot_nhan_hien_thi] = co_ty_le[cot_nhan_hien_thi].fillna(
                co_ty_le[cot_nhom].map(str)
            )
        co_ty_le_so_sanh = co_ty_le
        if cot_nhom == self._cot["loai_duong"]:
            ma_so = pd.to_numeric(co_ty_le[cot_nhom], errors="coerce")
            ma_loai_tru = pd.to_numeric(
                pd.Series(self._ma_loai_duong_loai_tru_so_sanh), errors="coerce"
            ).dropna()
            bi_loai = co_ty_le[cot_nhom].isin(
                self._ma_loai_duong_loai_tru_so_sanh
            ) | ma_so.isin(ma_loai_tru)
            co_ty_le_so_sanh = co_ty_le.loc[~bi_loai]
        if co_ty_le_so_sanh.empty:
            raise CotToanThieuError(
                f"Cot {cot_nhom!r} khong co nhom hop le de so sanh"
            )

        muc_cao = float(co_ty_le_so_sanh[cot_ty_le].max())
        muc_thap = float(co_ty_le_so_sanh[cot_ty_le].min())
        nhom_cao = co_ty_le_so_sanh.loc[co_ty_le_so_sanh[cot_ty_le] == muc_cao]
        nhom_thap = co_ty_le_so_sanh.loc[co_ty_le_so_sanh[cot_ty_le] == muc_thap]
        bang_ty_le = "; ".join(
            f"{gia_tri}={self._dinh_dang_ty_le(ty_le)}%"
            for gia_tri, ty_le in zip(
                co_ty_le[cot_nhan_hien_thi or cot_nhom].map(str),
                co_ty_le[cot_ty_le],
            )
        )
        return (
            bang_ty_le,
            self._nhan_nhom_ty_le(nhom_cao, cot_nhom, cot_nhan_hien_thi),
            self._nhan_nhom_ty_le(nhom_thap, cot_nhom, cot_nhan_hien_thi),
            round(muc_cao - muc_thap, self._so_chu_so_thap_phan),
        )

    def _tao_nhan_thu(self, thu: str, cot_thu: str) -> str:
        """Doi ma thu thanh nhan de doc neu cau hinh co ten thu.

        Tham so:
            thu: ma thu can hien thi.
            cot_thu: ten cot chua ma thu.

        Tra ve:
            Ten thu kem ma, hoac ma thu neu khong co ten trong cau hinh.

        Ngoai le:
            Khong phat sinh.
        """
        try:
            ma_so = float(thu)
        except (TypeError, ValueError):
            ma_so = float("nan")
        if pd.notna(ma_so) and ma_so.is_integer():
            ma_thu = int(ma_so)
            ten = self._ten_thu.get(ma_thu, self._ten_thu.get(str(ma_thu)))
            if ten:
                return f"{ten} ({cot_thu}={ma_thu})"
        return f"{cot_thu}={thu}"

    def _tao_nhan_khung_gio(self, gio_bat_dau: int) -> str:
        """Tao nhan khung gio theo mau trong cau hinh.

        Tham so:
            gio_bat_dau: gio bat dau cua khung.

        Tra ve:
            Nhan khung gio da dinh dang.

        Ngoai le:
            Khong phat sinh.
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

        Ngoai le:
            Khong phat sinh.
        """
        return f"{ty_le:.{self._so_chu_so_thap_phan}f}"

    def _nhan_nhom_ty_le(
        self, bang: pd.DataFrame, cot_nhom: str, cot_nhan: str | None = None
    ) -> str:
        """Ghep nhan cac nhom cung co ty le cao nhat hoac thap nhat.

        Tham so:
            bang: cac dong nhom co cung ty le.
            cot_nhom: ten cot chua nhan nhom.
            cot_nhan: ten cot nhan hien thi, neu co.

        Tra ve:
            Chuoi ten nhom kem ty le phan tram.

        Ngoai le:
            Khong phat sinh.
        """
        cot_hien_thi = cot_nhan if cot_nhan in bang.columns else cot_nhom
        cac_nhan = bang[cot_hien_thi].map(str).tolist()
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


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Gom dem so vu tai nan theo cac cot duoc chon.

    Tham so:
        df: bang tai nan da lam sach.
        theo: danh sach ten cot dung de chia nhom.

    Tra ve:
        Bang so vu va ty le vu nghiem trong theo tung nhom.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        BangRongError: khi bang khong co dong.
        CotToanThieuError: khi cot bat buoc chi co gia tri thieu.
        LoiCauHinhError: khi theo chua ten cot dang chuoi.
    """
    return BoPhanTich(CauHinh.tu_tep()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi nghien cuu da khai bao trong cau hinh.

    Tham so:
        df: bang tai nan da lam sach.

    Tra ve:
        Tu dien ket qua co gia tri co the ghi vao JSON.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        BangRongError: khi bang khong co dong.
        CotToanThieuError: khi cot bat buoc chi co gia tri thieu.
    """
    return BoPhanTich(CauHinh.tu_tep()).tra_loi_cau_hoi(df)
