"""Lam sach du lieu tai nan giao thong va thong ke khuyet tat."""
import logging

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CotToanThieuError,
    TepKhongTonTaiError,
    ThieuCotError,
)
from .nap import NapJson

nhat_ky = logging.getLogger(__name__)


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
        """
        self._cau_hinh = cau_hinh
        self._bang_tra_cuu = (
            dict(bang_tra_cuu) if bang_tra_cuu is not None else self._nap_bang_tra_cuu()
        )
        self._so_dong_sach: int = 0

    def _nap_bang_tra_cuu(self) -> dict[str, dict[str, str]]:
        """Nap bang tra cuu JSON; tra ve tu dien rong neu thieu tep."""
        try:
            duong_dan = self._cau_hinh.tim_tep("tra_cuu")
            return NapJson(duong_dan).nap()
        except TepKhongTonTaiError:
            nhat_ky.warning("Khong tim thay tep tra cuu ngoai; bo qua anh xa JSON.")
            return {}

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
        self.kiem_tra_dau_vao(df)
        ket_qua = df.copy()
        self._so_dong_sach = len(ket_qua)
        nhat_ky.info(
            "Kiem tra xong (%r): vao=%d dong, ra=%d dong",
            self,
            len(df),
            len(self),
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