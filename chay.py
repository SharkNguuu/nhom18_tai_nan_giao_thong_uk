"""Điểm vào duy nhất của chương trình."""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from tai_nan_uk.cau_hinh import CauHinh

CAC_GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]


def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--giai-doan", required=True, choices=CAC_GIAI_DOAN)
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return parser.parse_args(argv)


def tao_thu_muc_dau_ra(cau_hinh: CauHinh) -> None:
    """Tạo các thư mục đầu ra nếu chưa có."""
    for ten in ("interim", "processed", "ket_qua", "hinh", "bang"):
        cau_hinh.duong_dan(ten).mkdir(parents=True, exist_ok=True)


def thiet_lap_nhat_ky(duong_dan: Path) -> None:
    """Ghi nhật ký vào tệp, ghi đè lần chạy trước."""
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=duong_dan,
        filemode="w",
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )


def main(argv: list[str] | None = None) -> int:
    """Chạy chương trình, trả về mã thoát (0 là thành công)."""
    tham_so = doc_tham_so(argv)
    duong_dan_src = Path(__file__).resolve().parent / "src"
    if str(duong_dan_src) not in sys.path:
        sys.path.insert(0, str(duong_dan_src))

    from tai_nan_uk.cau_hinh import CauHinh

    cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
    tao_thu_muc_dau_ra(cau_hinh)
    thiet_lap_nhat_ky(cau_hinh.duong_dan("nhat_ky"))
    logger.info("Bắt đầu giai đoạn %s", tham_so.giai_doan)
    return 0


if __name__ == "__main__":
    sys.exit(main())