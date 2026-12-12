"""Nạp dữ liệu CSV, JSON và hợp nhất hai bảng theo khoá chung."""
import json
import logging
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    BoNapDuLieu,
    LoiDuLieuError,
    LoiHopNhatError,
    TepKhongTonTaiError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)


class NapCsv(BoNapDuLieu):
    """Đọc một tệp CSV thành DataFrame và kiểm tra cột bắt buộc.

    Tham so:
        duong_dan: đường dẫn tới tệp CSV.
        cot_bat_buoc: các cột phải có trong tệp.
        cot_chuoi: các cột phải đọc dạng chuỗi (xem __init__).

    Tra ve:
        Khong co (dùng nap() để lấy DataFrame).

    Ngoai le:
        Khong phat sinh khi tạo đối tượng; lỗi đọc tệp phát ra ở nap().
    """

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: Iterable[str] | None = None,
        cot_chuoi: Iterable[str] | None = None,
    ) -> None:
        """Khởi tạo bộ nạp CSV.

        Tham so:
            duong_dan: đường dẫn tới tệp CSV.
            cot_bat_buoc: các cột phải có trong tệp.
            cot_chuoi: các cột phải đọc dạng chuỗi (ví dụ khoá có cả chữ lẫn số).

        Tra ve:
            Khong co.

        Ngoai le:
            Khong phat sinh.
        """
        super().__init__(duong_dan)
        self._cot_bat_buoc = list(cot_bat_buoc or [])
        self._cot_chuoi = list(cot_chuoi or [])

    def nap(self) -> pd.DataFrame:
        """Đọc tệp CSV.

        Tham so:
            Khong co.

        Tra ve:
            Bảng dữ liệu thô, mỗi dòng một bản ghi.

        Ngoai le:
            TepKhongTonTaiError: khi tệp không tồn tại.
            BangRongError: khi tệp rỗng hoặc chỉ có dòng tiêu đề.
            ThieuCotError: khi thiếu cột bắt buộc.
            LoiDuLieuError: khi tệp không phải CSV hợp lệ hoặc không mã hoá UTF-8.
        """
        if not self.duong_dan.is_file():
            raise TepKhongTonTaiError(f"Không tìm thấy tệp: {self.duong_dan}")
        try:
            df = pd.read_csv(
                self.duong_dan,
                dtype={cot: str for cot in self._cot_chuoi},
                encoding="utf-8",
                low_memory=False,
            )
        except pd.errors.EmptyDataError:
            raise BangRongError(f"Tệp rỗng: {self.duong_dan}") from None
        except pd.errors.ParserError as loi:
            raise LoiDuLieuError(f"Tệp CSV sai định dạng: {self.duong_dan}") from loi
        except UnicodeDecodeError as loi:
            raise LoiDuLieuError(
                f"Tệp {self.duong_dan.name} không đọc được bằng mã hoá UTF-8: {self.duong_dan}"
            ) from loi
        if df.empty:
            raise BangRongError(f"Bảng không có dòng nào: {self.duong_dan}")
        thieu = [c for c in self._cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"{self.duong_dan.name} thiếu cột: {thieu}")
        logger.info("Đã nạp %s: %d dòng, %d cột", self.duong_dan.name, *df.shape)
        return df


class NapJson(BoNapDuLieu):
    """Đọc bảng tra mã (JSON, UTF-8) thành từ điển.

    Tham so:
        duong_dan: đường dẫn tới tệp JSON (kế thừa __init__ của BoNapDuLieu).

    Tra ve:
        Khong co (dùng nap() để lấy từ điển).

    Ngoai le:
        Khong phat sinh khi tạo đối tượng; lỗi đọc tệp phát ra ở nap().
    """

    def nap(self) -> dict:
        """Đọc tệp JSON.

        Tham so:
            Khong co.

        Tra ve:
            Từ điển tra mã, ví dụ {"road_type": {"1": "Roundabout", ...}}.

        Ngoai le:
            TepKhongTonTaiError: khi tệp không tồn tại.
            LoiDuLieuError: khi JSON sai định dạng hoặc không mã hoá UTF-8.
            BangRongError: khi bảng tra cứu rỗng.
        """
        if not self.duong_dan.is_file():
            raise TepKhongTonTaiError(f"Không tìm thấy tệp: {self.duong_dan}")
        try:
            with self.duong_dan.open(encoding="utf-8") as f:
                du_lieu = json.load(f)
        except json.JSONDecodeError as loi:
            raise LoiDuLieuError(f"JSON sai định dạng: {self.duong_dan}") from loi
        except UnicodeDecodeError as loi:
            raise LoiDuLieuError(
                f"Tệp {self.duong_dan.name} không đọc được bằng mã hoá UTF-8: {self.duong_dan}"
            ) from loi
        if not du_lieu:
            raise BangRongError(f"Bảng tra cứu rỗng: {self.duong_dan}")
        logger.info("Đã nạp bảng tra %s: %d nhóm", self.duong_dan.name, len(du_lieu))
        return du_lieu


class BoHopNhatDuLieu:
    """Ghép bảng collisions với bảng vehicles theo khoá chung của cấu hình.

    Tham so:
        cau_hinh: cấu hình cung cấp tên cột khoá ghép (xem __init__).

    Tra ve:
        Khong co (dùng hop_nhat() để lấy bảng đã ghép).

    Ngoai le:
        Khong phat sinh khi tạo đối tượng; lỗi ghép phát ra ở hop_nhat().
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khởi tạo bộ hợp nhất.

        Tham so:
            cau_hinh: cấu hình cung cấp tên cột khoá ghép.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong phat sinh.
        """
        self._cau_hinh = cau_hinh
        self._khong_khop = {"chi_co_o_collisions": 0, "chi_co_o_vehicles": 0}

    @property
    def khoa_khong_khop(self) -> dict[str, int]:
        """Số khoá chỉ xuất hiện ở một bảng trong lần hợp nhất gần nhất.

        Tham so:
            Khong co.

        Tra ve:
            Từ điển hai khoá chi_co_o_collisions và chi_co_o_vehicles (bản sao).

        Ngoai le:
            Khong phat sinh.
        """
        return dict(self._khong_khop)

    def hop_nhat(self, collisions: pd.DataFrame, vehicles: pd.DataFrame) -> pd.DataFrame:
        """Ghép THÊM CỘT theo khoá, giữ mọi vụ tai nạn.

        Mỗi vụ có nhiều phương tiện (quan hệ 1-nhiều) nên số dòng kết quả lớn hơn
        số vụ: mỗi dòng là một phương tiện trong một vụ.

        Tham so:
            collisions: bảng vụ tai nạn, khoá phải duy nhất.
            vehicles: bảng phương tiện, nhiều dòng cho một khoá.

        Tra ve:
            Bảng ghép (ghép trái từ bảng vụ, nên vụ không có phương tiện vẫn còn một dòng).

        Ngoai le:
            ThieuCotError: khi một bảng thiếu cột khoá.
            LoiHopNhatError: khi khoá ở bảng vụ bị trùng.
        """
        khoa = self._cau_hinh.khoa_ghep
        for ten, bang in (("collisions", collisions), ("vehicles", vehicles)):
            if khoa not in bang.columns:
                raise ThieuCotError(f"Bảng {ten} thiếu khoá ghép {khoa!r}")
        khoa_c, khoa_v = set(collisions[khoa]), set(vehicles[khoa])
        self._khong_khop = {
            "chi_co_o_collisions": len(khoa_c - khoa_v),
            "chi_co_o_vehicles": len(khoa_v - khoa_c),
        }
        cot_trung = [c for c in vehicles.columns if c in collisions.columns and c != khoa]
        try:
            ket_qua = collisions.merge(
                vehicles.drop(columns=cot_trung),
                on=khoa,
                how="left",
                validate="one_to_many",
            )
        except pd.errors.MergeError as loi:
            raise LoiHopNhatError(f"Khoá {khoa!r} bị trùng ở bảng collisions: {loi}") from loi
        logger.info(
            "Hợp nhất: collisions=%d dòng, vehicles=%d dòng, kết quả=%d dòng; khoá không khớp: %s",
            len(collisions),
            len(vehicles),
            len(ket_qua),
            self._khong_khop,
        )
        return ket_qua

    def nap_va_hop_nhat(self, thu_muc: str | Path) -> pd.DataFrame:
        """Nạp tệp collisions và tệp vehicles trong một thư mục rồi ghép thành một bảng.

        Mẫu tên tệp, cột bắt buộc và khoá ghép đều lấy từ cấu hình của đối tượng.

        Tham so:
            thu_muc: thư mục chứa hai tệp CSV; đường dẫn tương đối tính từ thư mục gốc của kho.

        Tra ve:
            Bảng ghép, mỗi dòng là một phương tiện trong một vụ, giữ nguyên giá trị thô.

        Ngoai le:
            TepKhongTonTaiError: khi thư mục hoặc tệp nguồn không tồn tại.
            BangRongError: khi một tệp không có dòng dữ liệu.
            ThieuCotError: khi một tệp thiếu cột bắt buộc.
            LoiHopNhatError: khi khoá ở bảng vụ bị trùng.
            LoiDuLieuError: khi một tệp không phải CSV hợp lệ hoặc không mã hoá UTF-8.
            LoiCauHinhError: khi cấu hình thiếu nguồn hoặc danh sách cột bắt buộc.
        """
        thu_muc_nguon = self._cau_hinh.thu_muc_goc / Path(thu_muc)
        if not thu_muc_nguon.is_dir():
            raise TepKhongTonTaiError(f"Không tìm thấy thư mục dữ liệu: {thu_muc_nguon}")
        khoa = self._cau_hinh.khoa_ghep
        collisions, vehicles = (
            NapCsv(
                self._cau_hinh.tim_tep(ten, thu_muc_nguon),
                self._cau_hinh.cot_bat_buoc(ten),
                [khoa],
            ).nap()
            for ten in ("collisions", "vehicles")
        )
        return self.hop_nhat(collisions, vehicles)

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: tên lớp và khoá ghép.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta doi tuong.

        Ngoai le:
            Khong phat sinh.
        """
        return f"BoHopNhatDuLieu(khoa={self._cau_hinh.khoa_ghep!r})"


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp hai bảng STATS19 trong một thư mục rồi ghép thành một bảng.

    Tham so:
        duong_dan: thư mục chứa tệp collisions và tệp vehicles (CSV);
            đường dẫn tương đối tính từ thư mục gốc của kho.

    Tra ve:
        Bảng ghép, mỗi dòng là một phương tiện trong một vụ, giữ nguyên giá trị thô.

    Ngoai le:
        TepKhongTonTaiError: khi thư mục hoặc tệp nguồn không tồn tại.
        BangRongError: khi một tệp không có dòng dữ liệu.
        ThieuCotError: khi một tệp thiếu cột bắt buộc.
        LoiHopNhatError: khi khoá ở bảng vụ bị trùng.
        LoiDuLieuError: khi một tệp không phải CSV hợp lệ hoặc không mã hoá UTF-8.
    """
    return BoHopNhatDuLieu(CauHinh.tu_tep()).nap_va_hop_nhat(duong_dan)
