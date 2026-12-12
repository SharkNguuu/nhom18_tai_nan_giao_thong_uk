"""Lam sach du lieu tai nan giao thong va thong ke khuyet tat."""
import logging
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CotToanThieuError,
    LoiCauHinhError,
    TepKhongTonTaiError,
    ThieuCotError,
)
from .nap import NapJson

nhat_ky = logging.getLogger(__name__)

_BANG_TRA_MAC_DINH: dict[str, dict[str, str]] = {
    "collision_severity": {
        "1": "Fatal",
        "2": "Serious",
        "3": "Slight",
        "-1": "Data missing or out of range",
    },
    "road_type": {
        "1": "Roundabout",
        "2": "One way street",
        "3": "Dual carriageway",
        "6": "Single carriageway",
        "7": "Slip road",
        "9": "Unknown",
        "12": "One way street/Slip road",
        "-1": "Data missing or out of range",
    },
    "weather_conditions": {
        "1": "Fine no high winds",
        "2": "Raining no high winds",
        "3": "Snowing no high winds",
        "4": "Fine + high winds",
        "5": "Raining + high winds",
        "6": "Snowing + high winds",
        "7": "Fog or mist",
        "8": "Other",
        "9": "Unknown",
        "-1": "Data missing or out of range",
    },
    "light_conditions": {
        "1": "Daylight",
        "4": "Darkness - lights lit",
        "5": "Darkness - lights unlit",
        "6": "Darkness - no lighting",
        "7": "Darkness - lighting unknown",
        "-1": "Data missing or out of range",
    },
    "vehicle_type": {
        "1": "Pedal cycle",
        "2": "Motorcycle 50cc and under",
        "3": "Motorcycle 125cc and under",
        "4": "Motorcycle over 125cc and up to 500cc",
        "5": "Motorcycle over 500cc",
        "8": "Taxi/Private hire car",
        "9": "Car",
        "10": "Minibus (8 - 16 passenger seats)",
        "11": "Bus or coach (17 or more pass seats)",
        "16": "Ridden horse",
        "17": "Agricultural vehicle",
        "18": "Tram",
        "19": "Van / Goods 3.5 tonnes mgw or under",
        "20": "Goods over 3.5t. and under 7.5t",
        "21": "Goods 7.5 tonnes mgw and over",
        "22": "Mobility scooter",
        "23": "Electric motorcycle",
        "33": "Personal powered transporter",
        "90": "Other vehicle",
        "97": "Motorcycle - unknown cc",
        "98": "Goods vehicle - unknown weight",
        "99": "Unknown vehicle type (self rep only)",
        "-1": "Data missing or out of range",
    },
}


class BoLamSach:
    """Kiem tra, lam sach du lieu tai nan va thong ke ket qua lam sach.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong phu trach kiem tra, lam sach va thong ke du lieu.

    Ngoai le:
        Khong phat sinh.
    """

    def __init__(
        self,
        cau_hinh: CauHinh,
        bang_tra_cuu: dict[str, dict[str, str]] | None = None,
    ) -> None:
        """Khoi tao bo lam sach voi cau hinh va bang tra ma.

        Tham so:
            cau_hinh: doi tuong chua duong dan, cot bat buoc va nguong.
            bang_tra_cuu: tu dien anh xa ma sang nhan; None thi tu nap.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu khoa nguong bat buoc, sai kieu,
                hoac mot ma vehicle_type nam o hai nhom phuong tien.
            LoiDuLieuError: khi tep bang tra cuu JSON bi hong dinh dang.
        """
        self._cau_hinh = cau_hinh
        ma_thieu = self._doc_nguong("ma_khong_xac_dinh")
        if not isinstance(ma_thieu, list):
            raise LoiCauHinhError("nguong.ma_khong_xac_dinh phai la danh sach")
        self._ma_thieu: list[Any] = list(ma_thieu)
        self._ma_thieu_chuoi: set[str] = {
            str(ma) for ma in self._ma_thieu
        } | {""}
        self._toc_do_toi_thieu = self._doc_nguong("toc_do_toi_thieu")
        self._tuoi_lai_toi_thieu = self._doc_nguong("tuoi_lai_toi_thieu")
        self._tuoi_xe_toi_thieu = self._doc_nguong("tuoi_xe_toi_thieu")
        self._tuoi_xe_toi_da = self._doc_nguong("tuoi_xe_toi_da")
        self._nhom_phuong_tien = self._doc_nhom_phuong_tien()
        self._nhom_phuong_tien_khac = self._doc_nguong("nhom_phuong_tien_khac")
        cot_ma_nguyen = self._doc_nguong("cot_ma_nguyen_bat_buoc")
        cot_toa_do = self._doc_nguong("cot_toa_do")
        if not isinstance(cot_ma_nguyen, list) or not isinstance(cot_toa_do, list):
            raise LoiCauHinhError(
                "nguong.cot_ma_nguyen_bat_buoc va nguong.cot_toa_do phai la danh sach"
            )
        self._cot_ma_nguyen_bat_buoc: set[str] = set(cot_ma_nguyen)
        self._cot_toa_do: set[str] = set(cot_toa_do)
        self._bang_tra_cuu = (
            {ten_cot: dict(anh_xa) for ten_cot, anh_xa in bang_tra_cuu.items()}
            if bang_tra_cuu is not None
            else self._nap_bang_tra_cuu()
        )
        self._so_dong_sach: int = 0

    def _doc_nguong(self, ten_khoa: str) -> Any:
        """Doc truc tiep mot khoa nguong bat buoc tu cau hinh.

        Tham so:
            ten_khoa: ten khoa trong muc nguong cua cau_hinh.yaml.

        Tra ve:
            Gia tri nguong tuong ung doc tu cau hinh.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu khoa nguong yeu cau.
        """
        try:
            return self._cau_hinh.nguong[ten_khoa]
        except KeyError:
            raise LoiCauHinhError(
                f"Cau hinh thieu khoa nguong bat buoc: {ten_khoa!r}"
            ) from None

    def _doc_nhom_phuong_tien(self) -> dict[str, str]:
        """Doc bang gop ma vehicle_type thanh nhom phuong tien tu cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien anh xa ma vehicle_type (dang chuoi) sang ten nhom.

        Ngoai le:
            LoiCauHinhError: khi thieu khoa nhom_phuong_tien, khoi nay khong phai
                dang ten_nhom: [danh sach ma], hoac mot ma nam o hai nhom.
        """
        nhom = self._doc_nguong("nhom_phuong_tien")
        if not isinstance(nhom, dict) or not all(
            isinstance(cac_ma, list) for cac_ma in nhom.values()
        ):
            raise LoiCauHinhError(
                "nguong.nhom_phuong_tien phai la khoi ten_nhom: [danh sach ma]"
            )
        anh_xa: dict[str, str] = {}
        for ten_nhom, cac_ma in nhom.items():
            for ma in cac_ma:
                if str(ma) in anh_xa:
                    raise LoiCauHinhError(
                        f"nguong.nhom_phuong_tien: ma {ma} nam o hai nhom"
                    )
                anh_xa[str(ma)] = ten_nhom
        return anh_xa

    def _nap_bang_tra_cuu(self) -> dict[str, dict[str, str]]:
        """Nap bang tra cuu JSON; dung bang chuan STATS19 neu thieu cau hinh/tep.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien anh xa ma sang nhan cho cac cot phan loai.

        Ngoai le:
            LoiDuLieuError: khi tep JSON ton tai nhung hong dinh dang hoac rong.
        """
        try:
            duong_dan = self._cau_hinh.tim_tep("tra_cuu")
            return NapJson(duong_dan).nap()
        except (TepKhongTonTaiError, LoiCauHinhError) as loi:
            nhat_ky.warning(
                "Khong doc duoc bang tra cuu ngoai (%s); dung bang ma chuan STATS19.",
                loi,
            )
            return {
                ten_cot: dict(anh_xa)
                for ten_cot, anh_xa in _BANG_TRA_MAC_DINH.items()
            }

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Danh sach cot bat buoc gop tu hai bang nguon.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach ten cot bat buoc khong trung lap, giu nguyen thu tu.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu danh sach cot bat buoc.
        """
        cot_vu_tai_nan = self._cau_hinh.cot_bat_buoc("collisions")
        cot_phuong_tien = self._cau_hinh.cot_bat_buoc("vehicles")
        return list(dict.fromkeys([*cot_vu_tai_nan, *cot_phuong_tien]))

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang rong, thieu cot bat buoc va cot toan gia tri thieu.

        Tham so:
            df: bang du lieu can kiem tra.

        Tra ve:
            Khong co.

        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu cot bat buoc.
            CotToanThieuError: khi cot bat buoc toan gia tri thieu.
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong")

        cot_thieu = [
            ten_cot for ten_cot in self.cot_bat_buoc if ten_cot not in df.columns
        ]
        if cot_thieu:
            raise ThieuCotError(f"Thieu cot bat buoc: {cot_thieu}")

        for ten_cot in self.cot_bat_buoc:
            cot_du_lieu = df[ten_cot]
            la_thieu = cot_du_lieu.isna()
            if pd.api.types.is_numeric_dtype(cot_du_lieu):
                la_thieu = la_thieu | cot_du_lieu.isin(self._ma_thieu)
            else:
                chuoi_sach = cot_du_lieu.astype(str).str.strip()
                la_thieu = la_thieu | chuoi_sach.isin(self._ma_thieu_chuoi)
            if bool(la_thieu.all()):
                raise CotToanThieuError(f"Cot bat buoc {ten_cot!r} toan gia tri thieu")

    def _loai_ban_ghi_trung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Loai bo cac dong trung lap hoan toan va tra ve so dong da loai.

        Tham so:
            df: bang du lieu can kiem tra ban ghi trung lap.

        Tra ve:
            Cap (bang_sau_khi_loai_trung, so_dong_trung_da_loai).

        Ngoai le:
            Khong phat sinh.
        """
        so_dong_trung = int(df.duplicated().sum())
        if so_dong_trung > 0:
            df = df.drop_duplicates().reset_index(drop=True)
            nhat_ky.info("Loai %d dong do trung lap ban ghi", so_dong_trung)
        return df, so_dong_trung

    def _xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen ma thieu sang NaN, giu -1 o cot ma nguyen bat buoc va dem o thieu.

        Tham so:
            df: bang du lieu can xu ly ma thieu STATS19 va gia tri NaN.

        Tra ve:
            Cap (bang_sau_xu_ly_thieu, so_o_thieu_da_ghi_nhan).

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu danh sach cot bat buoc.
        """
        cot_nguyen_bat_buoc = [
            ten_cot
            for ten_cot in self.cot_bat_buoc
            if ten_cot in self._cot_ma_nguyen_bat_buoc
            or pd.api.types.is_integer_dtype(df[ten_cot])
        ]

        so_o_thieu = 0
        for ten_cot in df.columns:
            cot_du_lieu = df[ten_cot]
            la_nan = cot_du_lieu.isna()
            if ten_cot in self._cot_toa_do:
                so_o_thieu += int(la_nan.sum())
                continue

            if pd.api.types.is_numeric_dtype(cot_du_lieu):
                la_ma_thieu = cot_du_lieu.isin(self._ma_thieu)
            else:
                chuoi_sach = cot_du_lieu.astype(str).str.strip()
                la_ma_thieu = (~la_nan) & chuoi_sach.isin(self._ma_thieu_chuoi)

            so_o_thieu += int((la_nan | la_ma_thieu).sum())
            if ten_cot in cot_nguyen_bat_buoc:
                continue
            if bool(la_ma_thieu.any()):
                df[ten_cot] = cot_du_lieu.mask(la_ma_thieu, np.nan)

        thieu_bat_buoc = df[self.cot_bat_buoc].isna().any(axis=1)
        so_dong_loai = int(thieu_bat_buoc.sum())
        if so_dong_loai > 0:
            df = df.loc[~thieu_bat_buoc].reset_index(drop=True)
            nhat_ky.info(
                "Loai %d dong do thieu gia tri o cot bat buoc", so_dong_loai
            )

        if not df.empty:
            for ten_cot in cot_nguyen_bat_buoc:
                if pd.api.types.is_numeric_dtype(df[ten_cot]):
                    df[ten_cot] = df[ten_cot].astype("int64")

        return df, so_o_thieu

    @staticmethod
    def _chuan_hoa_khoa_ma(cot_du_lieu: pd.Series) -> pd.Series:
        """Chuan hoa ma so nguyen hoac float thanh chuoi khoa de tra cuu.

        Tham so:
            cot_du_lieu: cot ma so nguyen hoac so thuc can chuan hoa.

        Tra ve:
            Cot chuoi khoa da cat khoang trang va bo duoi .0.

        Ngoai le:
            Khong phat sinh.
        """
        chuoi = cot_du_lieu.astype("string").str.strip()
        return chuoi.str.replace(r"\.0$", "", regex=True)

    @staticmethod
    def _phan_tich_thoi_gian(
        df: pd.DataFrame,
    ) -> tuple[pd.Series, pd.Series, pd.Series, int]:
        """Phan tich va kiem tra dinh dang date, time va day_of_week.

        Tham so:
            df: bang du lieu can kiem tra cac cot thoi gian.

        Tra ve:
            Bo 4 gia tri (ngay_hop_le, gio_hop_le, thu_hop_le, so_o_sai).

        Ngoai le:
            Khong phat sinh.
        """
        if pd.api.types.is_datetime64_any_dtype(df["date"]):
            ngay_hop_le = df["date"]
        else:
            chuoi_ngay = df["date"].astype("string").str.strip()
            ngay_hop_le = pd.to_datetime(
                chuoi_ngay, format="%d/%m/%Y", errors="coerce"
            )
            chua_khop = ngay_hop_le.isna() & df["date"].notna()
            if bool(chua_khop.any()):
                ngay_iso = pd.to_datetime(
                    chuoi_ngay.loc[chua_khop], format="%Y-%m-%d", errors="coerce"
                )
                ngay_hop_le = ngay_hop_le.fillna(ngay_iso)
        sai_ngay = df["date"].notna() & ngay_hop_le.isna()

        chuoi_gio = df["time"].astype("string").str.strip()
        gio_hop_le = pd.to_datetime(chuoi_gio, format="%H:%M", errors="coerce")
        sai_gio = df["time"].notna() & gio_hop_le.isna()

        thu_so = pd.to_numeric(df["day_of_week"], errors="coerce")
        sai_thu = df["day_of_week"].notna() & (
            thu_so.isna() | (thu_so < 1) | (thu_so > 7) | ((thu_so % 1) != 0)
        )
        thu_hop_le = thu_so.mask(sai_thu, np.nan)
        so_o_sai = int(sai_ngay.sum()) + int(sai_gio.sum()) + int(sai_thu.sum())
        return ngay_hop_le, gio_hop_le, thu_hop_le, so_o_sai

    def _kiem_tra_nguong_cac_cot(
        self, df: pd.DataFrame
    ) -> list[tuple[str, pd.Series, pd.Series]]:
        """Kiem tra nguong cau hinh cho cac cot so, bo qua ma khong xac dinh.

        Tham so:
            df: bang du lieu can kiem tra nguong.

        Tra ve:
            Danh sach (ten_cot, gia_tri_so, mat_na_ngoai_nguong) theo tung cot.

        Ngoai le:
            Khong phat sinh.
        """
        quy_tac_nguong = (
            ("speed_limit", self._toc_do_toi_thieu, None),
            ("age_of_driver", self._tuoi_lai_toi_thieu, None),
            ("age_of_vehicle", self._tuoi_xe_toi_thieu, self._tuoi_xe_toi_da),
        )
        ket_qua: list[tuple[str, pd.Series, pd.Series]] = []
        for ten_cot, gia_tri_min, gia_tri_max in quy_tac_nguong:
            if ten_cot not in df.columns:
                continue
            cot_du_lieu = df[ten_cot]
            if pd.api.types.is_numeric_dtype(cot_du_lieu):
                la_ma_thieu = cot_du_lieu.isin(self._ma_thieu)
            else:
                chuoi_sach = cot_du_lieu.astype("string").str.strip()
                la_ma_thieu = chuoi_sach.isin(self._ma_thieu_chuoi).fillna(False)
            hop_le_kiem = cot_du_lieu.notna() & (~la_ma_thieu)
            gia_tri_so = pd.to_numeric(cot_du_lieu, errors="coerce")
            ngoai_nguong = hop_le_kiem & gia_tri_so.isna()
            if gia_tri_min is not None:
                ngoai_nguong = ngoai_nguong | (
                    hop_le_kiem & (gia_tri_so < gia_tri_min)
                )
            if gia_tri_max is not None:
                ngoai_nguong = ngoai_nguong | (
                    hop_le_kiem & (gia_tri_so > gia_tri_max)
                )
            ket_qua.append((ten_cot, gia_tri_so, ngoai_nguong))
        return ket_qua

    def _xu_ly_kieu_va_nguong(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Ep kieu ngay/gio, kiem tra nguong theo cau hinh va dem o kieu sai.

        Tham so:
            df: bang du lieu can ep kieu thoi gian va kiem tra nguong.

        Tra ve:
            Cap (bang_sau_xu_ly_kieu_nguong, so_o_kieu_sai).

        Ngoai le:
            Khong phat sinh.
        """
        ngay_hop_le, gio_hop_le, thu_hop_le, so_o_kieu_sai = (
            self._phan_tich_thoi_gian(df)
        )
        df["date"] = ngay_hop_le
        df["time"] = gio_hop_le.dt.strftime("%H:%M")
        df["gio"] = gio_hop_le.dt.hour
        df["day_of_week"] = thu_hop_le

        sai_thoi_gian = (
            df["date"].isna() | df["time"].isna() | df["day_of_week"].isna()
        )
        so_dong_loai = int(sai_thoi_gian.sum())
        if so_dong_loai > 0:
            df = df.loc[~sai_thoi_gian].reset_index(drop=True)
            nhat_ky.info(
                "Loai %d dong do sai dinh dang ngay, gio hoac thu", so_dong_loai
            )

        if not df.empty:
            df["day_of_week"] = df["day_of_week"].astype("int64")
            df["gio"] = df["gio"].astype("int64")

        for ten_cot, gia_tri_so, ngoai_nguong in self._kiem_tra_nguong_cac_cot(df):
            so_loi_cot = int(ngoai_nguong.sum())
            so_o_kieu_sai += so_loi_cot
            if so_loi_cot > 0:
                df[ten_cot] = gia_tri_so.mask(ngoai_nguong, np.nan)
                nhat_ky.info(
                    "Chuyen %d gia tri ngoai nguong o cot %s thanh NaN",
                    so_loi_cot,
                    ten_cot,
                )

        return df, so_o_kieu_sai

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Anh xa ma phan loai sang cot nhan chuan va chuan hoa generic_make_model.

        Tham so:
            df: bang du lieu can them cot nhan, chuan hoa hang xe va nhom xe.

        Tra ve:
            Cap (bang_sau_chuan_hoa, so_o_danh_muc_da_chuan_hoa).

        Ngoai le:
            Khong phat sinh.
        """
        so_o_chuan_hoa = 0

        for ten_cot, anh_xa in self._bang_tra_cuu.items():
            if ten_cot not in df.columns:
                continue
            khoa_ma = self._chuan_hoa_khoa_ma(df[ten_cot])
            khop_ma = khoa_ma.isin(anh_xa.keys())
            so_o_chuan_hoa += int(khop_ma.sum())
            ten_cot_nhan = f"{ten_cot}_nhan"
            df[ten_cot_nhan] = khoa_ma.map(anh_xa).fillna(khoa_ma)

        if "generic_make_model" in df.columns:
            cot_hang = df["generic_make_model"]
            co_gia_tri = cot_hang.notna()
            chuoi_goc = cot_hang.astype("string")
            chuoi_chuan = (
                chuoi_goc.str.strip()
                .str.replace(r"\s+", " ", regex=True)
                .str.upper()
            )
            la_an_danh = co_gia_tri & chuoi_chuan.str.contains(
                "REDACTED", na=False
            )
            da_doi_dinh_dang = (
                co_gia_tri & (~la_an_danh) & (chuoi_goc != chuoi_chuan)
            )
            so_hang_sua = int((la_an_danh | da_doi_dinh_dang).sum())
            so_o_chuan_hoa += so_hang_sua
            df["generic_make_model"] = chuoi_chuan.mask(la_an_danh, np.nan)
            if so_hang_sua > 0:
                nhat_ky.info(
                    "Chuan hoa %d o o cot generic_make_model (REDACTED=%d)",
                    so_hang_sua,
                    int(la_an_danh.sum()),
                )

        df = self._them_nhom_phuong_tien(df)
        return df, so_o_chuan_hoa

    def _them_nhom_phuong_tien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gop ma vehicle_type thanh cot nhom_phuong_tien cho khau phan tich.

        Tham so:
            df: bang du lieu can bo sung cot nhom_phuong_tien.

        Tra ve:
            Bang du lieu da them cot nhom_phuong_tien theo cac nhom trong cau hinh.

        Ngoai le:
            Khong phat sinh.
        """
        if "vehicle_type" not in df.columns:
            return df
        khoa_ma = self._chuan_hoa_khoa_ma(df["vehicle_type"])
        nhom = khoa_ma.map(self._nhom_phuong_tien)
        chua_anh_xa = khoa_ma.notna() & nhom.isna()
        df["nhom_phuong_tien"] = nhom.mask(chua_anh_xa, self._nhom_phuong_tien_khac)
        return df

    def _chay_quy_trinh(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], dict[str, int]]:
        """Chay du 4 buoc lam sach tren ban sao va tra bang sach kem thong ke.

        Tham so:
            df: bang du lieu tho dau vao (khong bi sua doi).

        Tra ve:
            Bo 3 gia tri (bang_sach, thong_ke, chi_tiet_dong_loai).

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu danh sach cot bat buoc.
        """
        ket_qua = df.copy()
        ket_qua, so_dong_trung = self._loai_ban_ghi_trung(ket_qua)
        so_sau_trung = len(ket_qua)
        ket_qua, so_o_thieu = self._xu_ly_gia_tri_thieu(ket_qua)
        so_loai_thieu = so_sau_trung - len(ket_qua)
        so_sau_thieu = len(ket_qua)
        ket_qua, so_o_kieu_sai = self._xu_ly_kieu_va_nguong(ket_qua)
        so_loai_thoi_gian = so_sau_thieu - len(ket_qua)
        ket_qua, so_o_chuan_hoa = self._chuan_hoa_danh_muc(ket_qua)

        thong_ke = {
            "gia_tri_thieu": int(so_o_thieu),
            "ban_ghi_trung": int(so_dong_trung),
            "kieu_sai": int(so_o_kieu_sai),
            "danh_muc_chuan_hoa": int(so_o_chuan_hoa),
        }
        chi_tiet_loai = {
            "trung": int(so_dong_trung),
            "thieu_bat_buoc": int(so_loai_thieu),
            "sai_thoi_gian": int(so_loai_thoi_gian),
        }
        return ket_qua, thong_ke, chi_tiet_loai

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu ma khong sua bang dau vao.

        Tham so:
            df: bang du lieu tho da hop nhat.

        Tra ve:
            Bang du lieu moi da lam sach.

        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu cot bat buoc.
            CotToanThieuError: khi cot bat buoc toan gia tri thieu.
        """
        so_dong_vao = len(df)
        nhat_ky.info("Bat dau lam sach bang du lieu: vao=%d dong", so_dong_vao)
        self.kiem_tra_dau_vao(df)

        ket_qua, thong_ke, chi_tiet_loai = self._chay_quy_trinh(df)
        self._so_dong_sach = len(ket_qua)
        tong_loai = so_dong_vao - len(self)
        nhat_ky.info(
            "Lam sach xong (%r): vao=%d, ra=%d, loai=%d "
            "(trung=%d, thieu_bat_buoc=%d, sai_thoi_gian=%d), "
            "o_thieu=%d, kieu_sai=%d, danh_muc=%d",
            self,
            so_dong_vao,
            len(self),
            tong_loai,
            chi_tiet_loai["trung"],
            chi_tiet_loai["thieu_bat_buoc"],
            chi_tiet_loai["sai_thoi_gian"],
            thong_ke["gia_tri_thieu"],
            thong_ke["kieu_sai"],
            thong_ke["danh_muc_chuan_hoa"],
        )
        return ket_qua

    def _dem_ma_thieu_cot(self, cot_du_lieu: pd.Series) -> tuple[int, int]:
        """Dem so o NaN va so o mang ma thieu STATS19 tren mot cot.

        Tham so:
            cot_du_lieu: mot cot Series can kiem tra gia tri thieu.

        Tra ve:
            Cap so nguyen (so_o_nan, so_o_ma_thieu) khong trung lap.

        Ngoai le:
            Khong phat sinh.
        """
        la_nan = cot_du_lieu.isna()
        if pd.api.types.is_numeric_dtype(cot_du_lieu):
            la_ma_thieu = (~la_nan) & cot_du_lieu.isin(self._ma_thieu)
        else:
            chuoi_sach = cot_du_lieu.astype(str).str.strip()
            la_ma_thieu = (~la_nan) & chuoi_sach.isin(self._ma_thieu_chuoi)
        return int(la_nan.sum()), int(la_ma_thieu.sum())

    def _dem_kieu_sai_bang(self, df: pd.DataFrame) -> int:
        """Dem tong so o sai dinh dang thoi gian hoac ngoai nguong tren mot bang.

        Tham so:
            df: bang du lieu can dem so o sai kieu hoac ngoai nguong.

        Tra ve:
            Tong so o vi pham dinh dang ngay/gio/thu hoac nguong cau hinh.

        Ngoai le:
            Khong phat sinh.
        """
        if df.empty:
            return 0
        _, _, _, so_o_sai = self._phan_tich_thoi_gian(df)
        for _, _, ngoai_nguong in self._kiem_tra_nguong_cac_cot(df):
            so_o_sai += int(ngoai_nguong.sum())
        return so_o_sai

    def _dem_hang_xe_chua_chuan(self, df: pd.DataFrame) -> int:
        """Dem so o generic_make_model chua chuan hoa chu hoa, khoang trang hoac REDACTED.

        Tham so:
            df: bang du lieu can kiem tra cot generic_make_model.

        Tra ve:
            So o generic_make_model can chuan hoa; tra ve 0 neu khong co cot nay.

        Ngoai le:
            Khong phat sinh.
        """
        if df.empty or "generic_make_model" not in df.columns:
            return 0
        cot_hang = df["generic_make_model"]
        co_gia_tri = cot_hang.notna()
        chuoi_goc = cot_hang.astype("string")
        chuoi_cat = chuoi_goc.str.strip()
        khong_phai_ma_thieu = co_gia_tri & (~chuoi_cat.isin(self._ma_thieu_chuoi))
        chuoi_chuan = chuoi_cat.str.replace(r"\s+", " ", regex=True).str.upper()
        la_an_danh = khong_phai_ma_thieu & chuoi_chuan.str.contains(
            "REDACTED", na=False
        )
        sai_dinh_dang = (
            khong_phai_ma_thieu & (~la_an_danh) & (chuoi_goc != chuoi_chuan)
        )
        return int((la_an_danh | sai_dinh_dang).sum())

    def _dem_gia_tri_thieu_so_sanh(
        self, truoc_khong_trung: pd.DataFrame, sau: pd.DataFrame
    ) -> int:
        """Doi chieu so o thieu duoc phat hien va chuyen doi giua bang truoc va sau.

        Tham so:
            truoc_khong_trung: bang truoc lam sach da bo dong trung lap.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tong so o gia tri thieu da ghi nhan va xu ly tu truoc sang sau.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu danh sach cot bat buoc.
        """
        cot_nguyen_bat_buoc = {
            ten_cot
            for ten_cot in self.cot_bat_buoc
            if ten_cot in self._cot_ma_nguyen_bat_buoc
            or pd.api.types.is_integer_dtype(truoc_khong_trung[ten_cot])
        }
        so_o_thieu = 0
        for ten_cot in truoc_khong_trung.columns:
            so_nan_truoc, so_ma_truoc = self._dem_ma_thieu_cot(
                truoc_khong_trung[ten_cot]
            )
            if ten_cot in self._cot_toa_do:
                so_o_thieu += so_nan_truoc
                continue
            if ten_cot in cot_nguyen_bat_buoc:
                so_o_thieu += so_nan_truoc + so_ma_truoc
                continue
            so_ma_sau = (
                self._dem_ma_thieu_cot(sau[ten_cot])[1]
                if (not sau.empty and ten_cot in sau.columns)
                else 0
            )
            so_o_thieu += so_nan_truoc + max(0, so_ma_truoc - so_ma_sau)
        return so_o_thieu

    def _dem_danh_muc_chuan_hoa(
        self, truoc_khong_trung: pd.DataFrame, sau: pd.DataFrame
    ) -> int:
        """Dem so o danh muc da duoc anh xa sang cot nhan va chuan hoa trong bang sau.

        Tham so:
            truoc_khong_trung: bang truoc lam sach da bo dong trung lap.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tong so o danh muc da anh xa sang cot nhan va chuan hoa hang xe.

        Ngoai le:
            Khong phat sinh.
        """
        so_o_chuan_hoa = 0
        if not sau.empty:
            for ten_cot, anh_xa in self._bang_tra_cuu.items():
                ten_cot_nhan = f"{ten_cot}_nhan"
                if ten_cot not in sau.columns or ten_cot_nhan not in sau.columns:
                    continue
                khoa_ma = self._chuan_hoa_khoa_ma(sau[ten_cot])
                khop_ma = khoa_ma.isin(anh_xa.keys())
                da_anh_xa = khop_ma & (sau[ten_cot_nhan] == khoa_ma.map(anh_xa))
                so_o_chuan_hoa += int(da_anh_xa.sum())

        hang_truoc = self._dem_hang_xe_chua_chuan(truoc_khong_trung)
        hang_sau = self._dem_hang_xe_chua_chuan(sau)
        so_o_chuan_hoa += max(0, hang_truoc - hang_sau)
        return so_o_chuan_hoa

    def thong_ke(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
        """Thong ke so luong khuyet tat da xu ly bang cach doi chieu bang truoc va sau.

        Khong chay lai quy trinh lam sach tren `truoc`; so sanh truc tiep
        du lieu giua hai bang `truoc` va `sau` cho ca 4 chi so:
        - `ban_ghi_trung`: so dong trung lap da giam tu `truoc` sang `sau`.
        - `gia_tri_thieu`: so o NaN goc, so o ma thieu o cot phu da chuyen sang
          NaN trong `sau`, va so o ma `-1` ghi nhan o 4 cot ma nguyen bat buoc.
        - `kieu_sai`: so o sai dinh dang ngay/gio/thu hoac ngoai nguong da giam
          tu `truoc` sang `sau`.
        - `danh_muc_chuan_hoa`: so o da anh xa sang cot `*_nhan` trong `sau`
          cong so o `generic_make_model` da chuan hoa so voi `truoc`.

        Tham so:
            truoc: bang du lieu tho truoc khi lam sach.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tu dien gom 4 khoa gia_tri_thieu, ban_ghi_trung, kieu_sai,
            danh_muc_chuan_hoa voi gia tri kieu int thuan Python.

        Ngoai le:
            BangRongError: khi bang truoc khong co dong nao.
            ThieuCotError: khi bang truoc hoac sau thieu cot bat buoc.
            CotToanThieuError: khi mot cot bat buoc o bang truoc toan thieu.
        """
        self.kiem_tra_dau_vao(truoc)
        cot_thieu_sau = [
            ten_cot for ten_cot in self.cot_bat_buoc if ten_cot not in sau.columns
        ]
        if cot_thieu_sau:
            raise ThieuCotError(
                f"Bang sau lam sach thieu cot bat buoc: {cot_thieu_sau}"
            )

        so_trung_truoc = int(truoc.duplicated().sum())
        so_trung_sau = int(sau.duplicated().sum()) if not sau.empty else 0
        ban_ghi_trung = max(0, so_trung_truoc - so_trung_sau)

        truoc_khong_trung = (
            truoc.drop_duplicates() if so_trung_truoc > 0 else truoc
        )
        gia_tri_thieu = self._dem_gia_tri_thieu_so_sanh(truoc_khong_trung, sau)

        thieu_bat_buoc = truoc_khong_trung[self.cot_bat_buoc].isna().any(axis=1)
        truoc_hop_le = (
            truoc_khong_trung.loc[~thieu_bat_buoc]
            if bool(thieu_bat_buoc.any())
            else truoc_khong_trung
        )
        kieu_sai = max(
            0,
            self._dem_kieu_sai_bang(truoc_hop_le)
            - self._dem_kieu_sai_bang(sau),
        )
        danh_muc_chuan_hoa = self._dem_danh_muc_chuan_hoa(truoc_hop_le, sau)

        ket_qua_thong_ke = {
            "gia_tri_thieu": int(gia_tri_thieu),
            "ban_ghi_trung": int(ban_ghi_trung),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa),
        }
        nhat_ky.info(
            "Thong ke lam sach: truoc=%d dong, sau=%d dong, ket_qua=%s",
            len(truoc),
            len(sau),
            ket_qua_thong_ke,
        )
        return ket_qua_thong_ke

    def __len__(self) -> int:
        """So dong sach cua lan lam sach gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen la so dong sach cua lan goi lam_sach gan nhat.

        Ngoai le:
            Khong phat sinh.
        """
        return self._so_dong_sach

    def __repr__(self) -> str:
        """Chuoi mo ta ngan gon bo lam sach.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop, so dong sach va ten khoa ghep.

        Ngoai le:
            Khong phat sinh.
        """
        return (
            f"BoLamSach(so_dong_sach={self._so_dong_sach}, "
            f"khoa={self._cau_hinh.khoa_ghep!r})"
        )


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu tai nan giao thong ma khong sua bang dau vao.

    Tham so:
        df: bang du lieu tho da hop nhat.

    Tra ve:
        Bang du lieu moi da duoc lam sach.

    Ngoai le:
        BangRongError: khi bang khong co dong nao.
        ThieuCotError: khi bang thieu cot bat buoc.
        CotToanThieuError: khi mot cot bat buoc toan gia tri thieu.
    """
    bo_lam_sach = BoLamSach(CauHinh.tu_tep())
    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame,
) -> dict[str, int]:
    """Thong ke so luong khuyet tat da xu ly giua bang tho va bang sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung 4 khoa gia_tri_thieu, ban_ghi_trung, kieu_sai,
        danh_muc_chuan_hoa voi gia tri kieu int thuan Python.

    Ngoai le:
        BangRongError: khi bang truoc rong.
        ThieuCotError: khi bang thieu cot bat buoc.
        CotToanThieuError: khi mot cot bat buoc cua bang truoc toan thieu.
    """
    bo_lam_sach = BoLamSach(CauHinh.tu_tep())
    return bo_lam_sach.thong_ke(truoc, sau)
