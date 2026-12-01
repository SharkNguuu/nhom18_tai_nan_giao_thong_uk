"""Nạp dữ liệu CSV, JSON và hợp nhất hai bảng theo khoá chung."""
import json
import logging
from pathlib import Path

import pandas as pd

from .lop_co_so import (
    BangRongError,
    BoNapDuLieu,
    LoiCauHinhError,
    LoiDuLieuError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)


class NapCsv(BoNapDuLieu):
    """Đọc một tệp CSV thành DataFrame và kiểm tra cột bắt buộc."""

    def __init__(self, duong_dan, cot_bat_buoc=None):
        super().__init__(duong_dan)
        self._cot_bat_buoc = list(cot_bat_buoc or [])

    def nap(self) -> pd.DataFrame:
        if not self.duong_dan.is_file():
            raise FileNotFoundError(f"Không tìm thấy tệp: {self.duong_dan}")
        try:
            df = pd.read_csv(self.duong_dan, low_memory=False)
        except pd.errors.EmptyDataError:
            raise BangRongError(f"Tệp rỗng: {self.duong_dan}") from None
        if df.empty:
            raise BangRongError(f"Bảng không có dòng nào: {self.duong_dan}")
        thieu = [c for c in self._cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"{self.duong_dan.name} thiếu cột: {thieu}")
        logger.info("Đã nạp %s: %d dòng, %d cột", self.duong_dan.name, *df.shape)
        return df


class NapJson(BoNapDuLieu):
    """Đọc bảng tra mã (JSON, UTF-8) thành từ điển."""

    def nap(self) -> dict:
        if not self.duong_dan.is_file():
            raise FileNotFoundError(f"Không tìm thấy tệp: {self.duong_dan}")
        try:
            with self.duong_dan.open(encoding="utf-8") as f:
                du_lieu = json.load(f)
        except json.JSONDecodeError as loi:
            raise LoiDuLieuError(f"JSON sai định dạng: {self.duong_dan}") from loi
        if not du_lieu:
            raise BangRongError(f"Bảng tra cứu rỗng: {self.duong_dan}")
        logger.info("Đã nạp bảng tra %s: %d nhóm", self.duong_dan.name, len(du_lieu))
        return du_lieu


class BoHopNhatDuLieu:
    """Ghép bảng collisions với bảng vehicles theo khoá chung của cấu hình."""

    def __init__(self, cau_hinh):
        self._khoa = cau_hinh.khoa_ghep
        self._khong_khop = {"chi_co_o_collisions": 0, "chi_co_o_vehicles": 0}

    @property
    def khoa_khong_khop(self) -> dict:
        """Số khoá chỉ xuất hiện ở một bảng trong lần hợp nhất gần nhất."""
        return dict(self._khong_khop)

    def hop_nhat(self, collisions: pd.DataFrame, vehicles: pd.DataFrame) -> pd.DataFrame:
        khoa = self._khoa
        for ten, bang in (("collisions", collisions), ("vehicles", vehicles)):
            if khoa not in bang.columns:
                raise ThieuCotError(f"Bảng {ten} thiếu khoá ghép {khoa!r}")
        khoa_c, khoa_v = set(collisions[khoa]), set(vehicles[khoa])
        self._khong_khop = {
            "chi_co_o_collisions": len(khoa_c - khoa_v),
            "chi_co_o_vehicles": len(khoa_v - khoa_c),
        }
        cot_trung = [c for c in vehicles.columns if c in collisions.columns and c != khoa]
        ket_qua = vehicles.drop(columns=cot_trung).merge(collisions, on=khoa, how="inner")
        logger.info(
            "Hợp nhất: %d dòng; khoá không khớp: %s", len(ket_qua), self._khong_khop
        )
        return ket_qua

    def __repr__(self) -> str:
        return f"BoHopNhatDuLieu(khoa={self._khoa!r})"


def nap_du_lieu(duong_dan, cot_bat_buoc=None):
    """Chọn bộ nạp theo đuôi tệp (.csv hoặc .json) rồi nạp dữ liệu."""
    duong_dan = Path(duong_dan)
    duoi = duong_dan.suffix.lower()
    if duoi == ".csv":
        return NapCsv(duong_dan, cot_bat_buoc).nap()
    if duoi == ".json":
        return NapJson(duong_dan).nap()
    raise LoiCauHinhError(f"Định dạng không được hỗ trợ: {duoi!r}")