"""Lam sach du lieu tai nan giao thong va thong ke khuyet tat."""
import logging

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

_COT_TOA_DO = ("longitude", "latitude")
_COT_KIEM_NGUONG = ("speed_limit", "age_of_driver", "age_of_vehicle")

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
    """Kiem tra, lam sach du lieu tai nan va thong ke ket qua lam sach."""

    def __init__(
        self,
        cau_hinh: CauHinh,
        bang_tra_cuu: dict[str, dict[str, str]] | None = None,
    ) -> None:
        """Khoi tao bo lam sach voi cau hinh va bang tra ma.

        Tham so:
            cau_hinh: doi tuong chua duong dan, cot bat buoc va nguong.
            bang_tra_cuu: tu dien anh xa ma sang nhan; None thi tu nap.

        Ngoai le:
            LoiDuLieuError: khi tep bang tra cuu JSON bi hong dinh dang.
        """
        self._cau_hinh = cau_hinh
        self._bang_tra_cuu = (
            {ten_cot: dict(anh_xa) for ten_cot, anh_xa in bang_tra_cuu.items()}
            if bang_tra_cuu is not None
            else self._nap_bang_tra_cuu()
        )
        self._so_dong_sach: int = 0

    def _nap_bang_tra_cuu(self) -> dict[str, dict[str, str]]:
        """Nap bang tra cuu JSON; dung bang chuan STATS19 neu thieu cau hinh/tep."""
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
        """Danh sach cot bat buoc gop tu hai bang nguon."""
        cot_vu_tai_nan = self._cau_hinh.cot_bat_buoc("collisions")
        cot_phuong_tien = self._cau_hinh.cot_bat_buoc("vehicles")
        return list(dict.fromkeys([*cot_vu_tai_nan, *cot_phuong_tien]))

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang rong, thieu cot bat buoc va cot toan gia tri thieu.

        Tham so:
            df: bang du lieu can kiem tra.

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

        ma_thieu = self._cau_hinh.nguong.get("ma_khong_xac_dinh", [-1])
        ma_thieu_chuoi = {str(ma) for ma in ma_thieu} | {""}

        for ten_cot in self.cot_bat_buoc:
            cot_du_lieu = df[ten_cot]
            la_thieu = cot_du_lieu.isna()
            if pd.api.types.is_numeric_dtype(cot_du_lieu):
                la_thieu = la_thieu | cot_du_lieu.isin(ma_thieu)
            else:
                chuoi_sach = cot_du_lieu.astype(str).str.strip()
                la_thieu = la_thieu | chuoi_sach.isin(ma_thieu_chuoi)
            if bool(la_thieu.all()):
                raise CotToanThieuError(f"Cot bat buoc {ten_cot!r} toan gia tri thieu")

    def _loai_ban_ghi_trung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Loai bo cac dong trung lap hoan toan va tra ve so dong da loai."""
        so_dong_trung = int(df.duplicated().sum())
        if so_dong_trung > 0:
            df = df.drop_duplicates().reset_index(drop=True)
            nhat_ky.info("Loai %d dong do trung lap ban ghi", so_dong_trung)
        return df, so_dong_trung

    def _xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen ma thieu sang NaN, loai dong thieu cot bat buoc va dem o thieu."""
        ma_thieu = self._cau_hinh.nguong.get("ma_khong_xac_dinh", [-1])
        ma_thieu_chuoi = {str(ma) for ma in ma_thieu} | {""}
        cot_nguyen_bat_buoc = [
            ten_cot
            for ten_cot in self.cot_bat_buoc
            if pd.api.types.is_integer_dtype(df[ten_cot])
        ]

        so_o_thieu = 0
        for ten_cot in df.columns:
            cot_du_lieu = df[ten_cot]
            la_nan = cot_du_lieu.isna()
            if ten_cot in _COT_TOA_DO or ten_cot in _COT_KIEM_NGUONG:
                so_o_thieu += int(la_nan.sum())
                continue

            if pd.api.types.is_numeric_dtype(cot_du_lieu):
                la_ma_thieu = cot_du_lieu.isin(ma_thieu)
            else:
                chuoi_sach = cot_du_lieu.astype(str).str.strip()
                la_ma_thieu = (~la_nan) & chuoi_sach.isin(ma_thieu_chuoi)

            so_o_thieu += int((la_nan | la_ma_thieu).sum())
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
                df[ten_cot] = df[ten_cot].astype("int64")

        return df, so_o_thieu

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

        ket_qua = df.copy()
        ket_qua, so_dong_trung = self._loai_ban_ghi_trung(ket_qua)
        so_sau_trung = len(ket_qua)
        ket_qua, so_o_thieu = self._xu_ly_gia_tri_thieu(ket_qua)
        so_loai_thieu = so_sau_trung - len(ket_qua)

        self._so_dong_sach = len(ket_qua)
        tong_loai = so_dong_vao - len(self)
        nhat_ky.info(
            "Lam sach xong (%r): vao=%d, ra=%d, loai=%d "
            "(trung=%d, thieu_bat_buoc=%d), o_thieu=%d",
            self,
            so_dong_vao,
            len(self),
            tong_loai,
            so_dong_trung,
            so_loai_thieu,
            so_o_thieu,
        )
        return ket_qua

    def __len__(self) -> int:
        """So dong sach cua lan lam sach gan nhat."""
        return self._so_dong_sach

    def __repr__(self) -> str:
        """Chuoi mo ta ngan gon bo lam sach."""
        return (
            f"BoLamSach(so_dong_sach={self._so_dong_sach}, "
            f"khoa={self._cau_hinh.khoa_ghep!r})"
        )