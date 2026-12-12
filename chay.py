"""Điểm vào duy nhất của chương trình."""
from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from tai_nan_uk.cau_hinh import CauHinh

CAC_GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]


def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Đọc tham số dòng lệnh.

    Tham so:
        argv: danh sách tham số; None thì dùng tham số của dòng lệnh.

    Tra ve:
        Đối tượng có hai thuộc tính: giai_doan và cau_hinh.

    Ngoai le:
        SystemExit: khi tham số sai hoặc thiếu (argparse thoát với mã 2).
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--giai-doan", required=True, choices=CAC_GIAI_DOAN)
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return parser.parse_args(argv)


def tao_thu_muc_dau_ra(cau_hinh: CauHinh) -> None:
    """Tạo các thư mục đầu ra nếu chưa có.

    Tham so:
        cau_hinh: cấu hình cung cấp đường dẫn các thư mục.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiCauHinhError: khi cấu hình thiếu đường dẫn của một thư mục.
        OSError: khi không tạo được thư mục.
    """
    for ten in ("interim", "processed", "ket_qua", "hinh", "bang"):
        cau_hinh.duong_dan(ten).mkdir(parents=True, exist_ok=True)


def thiet_lap_nhat_ky(duong_dan: Path) -> None:
    """Ghi nhật ký vào tệp, ghi đè lần chạy trước.

    Tham so:
        duong_dan: đường dẫn tệp nhật ký.

    Tra ve:
        Khong co.

    Ngoai le:
        OSError: khi không mở được tệp nhật ký.
    """
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=duong_dan,
        filemode="w",
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )


def duong_dan_tuong_doi(cau_hinh: CauHinh, duong_dan: Path) -> str:
    """Đổi một đường dẫn thành dạng tương đối tính từ thư mục gốc kho để ghi nhật ký.

    Tham so:
        cau_hinh: cấu hình cung cấp thư mục gốc kho.
        duong_dan: đường dẫn cần đổi.

    Tra ve:
        Chuỗi đường dẫn tương đối dạng a/b/c; tệp nằm ngoài kho thì chỉ trả tên tệp.

    Ngoai le:
        Khong phat sinh.
    """
    try:
        return (
            Path(duong_dan).resolve().relative_to(Path(cau_hinh.thu_muc_goc).resolve()).as_posix()
        )
    except ValueError:
        return Path(duong_dan).name


def giai_doan_nap(cau_hinh: CauHinh) -> None:
    """Nạp và hợp nhất dữ liệu thô, sau đó lưu bảng trung gian.

    Tham so:
        cau_hinh: cấu hình cung cấp đường dẫn, mẫu tên tệp nguồn, cột bắt buộc và khoá ghép.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiDuLieuError: khi dữ liệu thô thiếu tệp, thiếu cột hoặc không ghép được.
        OSError: khi không ghi được tệp trung gian.
    """
    from tai_nan_uk.nap import BoHopNhatDuLieu

    bo_hop_nhat = BoHopNhatDuLieu(cau_hinh)
    du_lieu = bo_hop_nhat.nap_va_hop_nhat(cau_hinh.duong_dan("raw"))
    khong_khop = bo_hop_nhat.khoa_khong_khop
    if any(khong_khop.values()):
        logger.warning("Giai đoạn nap: có khoá chỉ xuất hiện ở một bảng: %s", khong_khop)
    duong_dan_dau_ra = cau_hinh.duong_dan("tep_hop_nhat")
    duong_dan_dau_ra.parent.mkdir(parents=True, exist_ok=True)
    du_lieu.to_csv(duong_dan_dau_ra, index=False, encoding="utf-8")
    logger.info(
        "Giai đoạn nap: ra %d dòng, ghi vào %s",
        len(du_lieu),
        duong_dan_tuong_doi(cau_hinh, duong_dan_dau_ra),
    )
    cap_nhat_tom_tat(
        cau_hinh,
        {
            "so_dong_tho": int(len(du_lieu)),
            "nguon_du_lieu": cau_hinh.mo_ta_nguon(),
        },
    )
    print("[xong] nap")


def doc_bang_trung_gian(duong_dan: Path) -> pd.DataFrame:
    """Đọc bảng trung gian do giai đoạn trước ghi ra, giữ collision_index dạng chuỗi.

    Tham so:
        duong_dan: đường dẫn tệp CSV cần đọc.

    Tra ve:
        Bảng dữ liệu đã đọc.

    Ngoai le:
        TepKhongTonTaiError: khi tệp chưa có vì chưa chạy giai đoạn trước.
    """
    from tai_nan_uk.lop_co_so import TepKhongTonTaiError

    if not duong_dan.is_file():
        raise TepKhongTonTaiError(
            f"Chưa có {duong_dan.name}; hãy chạy giai đoạn trước đó."
        )
    return pd.read_csv(duong_dan, dtype={"collision_index": str}, low_memory=False)


def giai_doan_lam_sach(cau_hinh: CauHinh) -> None:
    """Làm sạch bảng hợp nhất, ghi tệp sạch và cập nhật tom_tat.json.

    Tham so:
        cau_hinh: cấu hình dự án; ngưỡng và cột bắt buộc khi làm sạch lấy từ đây.

    Tra ve:
        Khong co.

    Ngoai le:
        TepKhongTonTaiError: khi chưa có bảng hợp nhất.
        LoiCauHinhError: khi cấu hình thiếu ngưỡng hoặc danh sách cột bắt buộc.
        LoiDuLieuError: khi bảng rỗng, thiếu cột hoặc có cột bắt buộc toàn giá trị thiếu.
    """
    from tai_nan_uk.lam_sach import BoLamSach

    truoc = doc_bang_trung_gian(cau_hinh.duong_dan("tep_hop_nhat"))
    bo_lam_sach = BoLamSach(cau_hinh)
    sau = bo_lam_sach.lam_sach(truoc)
    thong_ke = bo_lam_sach.thong_ke(truoc, sau)
    tep_dau_ra = cau_hinh.duong_dan("tep_sach")
    tep_dau_ra.parent.mkdir(parents=True, exist_ok=True)
    sau.to_csv(tep_dau_ra, index=False, encoding="utf-8")
    logger.info(
        "Giai đoạn lam-sach: vào %d dòng, ra %d dòng, loại %d dòng "
        "(lý do từng loại ghi ở dòng nhật ký của BoLamSach); ghi vào %s; thống kê: %s",
        len(truoc),
        len(sau),
        len(truoc) - len(sau),
        duong_dan_tuong_doi(cau_hinh, tep_dau_ra),
        thong_ke,
    )
    cap_nhat_tom_tat(
        cau_hinh, {"so_dong_sach": int(len(sau)), "thong_ke_lam_sach": thong_ke}
    )
    print("[xong] lam-sach")


def giai_doan_phan_tich(cau_hinh: CauHinh) -> None:
    """Tổng hợp theo nhóm, trả lời câu hỏi nghiên cứu, ghi bảng và tom_tat.json.

    Tham so:
        cau_hinh: cấu hình dự án; danh sách bảng, tên cột và ngưỡng phân tích lấy từ đây.

    Tra ve:
        Khong co.

    Ngoai le:
        TepKhongTonTaiError: khi chưa có bảng sạch.
        LoiCauHinhError: khi cấu hình thiếu khối bang_tong_hop, khối phan_tich hoặc sai dạng.
        LoiDuLieuError: khi bảng thiếu cột hoặc không đủ dữ liệu để phân tích.
        OSError: khi không ghi được tệp.
    """
    from tai_nan_uk.phan_tich import BoPhanTich

    du_lieu = doc_bang_trung_gian(cau_hinh.duong_dan("tep_sach"))
    bo_phan_tich = BoPhanTich(cau_hinh)
    logger.info(
        "Giai đoạn phan-tich: vào %d dòng; không loại dòng nào khỏi bảng sạch, "
        "mỗi bảng chỉ bỏ các mã nhóm không xác định khi đếm",
        len(du_lieu),
    )
    thu_muc_bang = cau_hinh.duong_dan("bang")
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    cac_bang = []
    for ten, cot_nhom in cau_hinh.bang_tong_hop.items():
        tep = thu_muc_bang / f"{ten}.csv"
        bang = bo_phan_tich.tong_hop(du_lieu, cot_nhom)
        bang.to_csv(tep, index=False, encoding="utf-8")
        logger.info("Bảng %s: ra %d nhóm theo %s", ten, len(bang), cot_nhom)
        cac_bang.append(tep.relative_to(cau_hinh.thu_muc_goc).as_posix())
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(du_lieu)
    logger.info(
        "Giai đoạn phan-tich: ra %d bảng tổng hợp trong %s",
        len(cac_bang),
        duong_dan_tuong_doi(cau_hinh, thu_muc_bang),
    )
    cap_nhat_tom_tat(cau_hinh, {"ket_qua": ket_qua, "bang": cac_bang})
    print("[xong] phan-tich")


def giai_doan_bieu_do(cau_hinh: CauHinh) -> None:
    """Vẽ các biểu đồ từ bảng sạch, lưu PNG và cập nhật tom_tat.json.

    Tham so:
        cau_hinh: cấu hình dự án; tên thứ, nhãn và mã loại trừ khi vẽ lấy từ đây.

    Tra ve:
        Khong co.

    Ngoai le:
        TepKhongTonTaiError: khi chưa có bảng sạch.
        LoiCauHinhError: khi cấu hình thiếu khoá cần cho việc vẽ.
        LoiDuLieuError: khi bảng không đủ dữ liệu để vẽ.
        OSError: khi không ghi được tệp hình.
    """
    from tai_nan_uk.bieu_do import BoVeBieuDo

    du_lieu = doc_bang_trung_gian(cau_hinh.duong_dan("tep_sach"))
    thu_muc_hinh = cau_hinh.duong_dan("hinh")
    cac_tep = BoVeBieuDo(cau_hinh).ve_tat_ca(du_lieu, thu_muc_hinh)
    logger.info(
        "Giai đoạn bieu-do: vào %d dòng, không loại dòng nào; ra %d hình trong %s",
        len(du_lieu),
        len(cac_tep),
        duong_dan_tuong_doi(cau_hinh, thu_muc_hinh),
    )
    cap_nhat_tom_tat(
        cau_hinh,
        {"hinh": [tep.relative_to(cau_hinh.thu_muc_goc).as_posix() for tep in cac_tep]},
    )
    print("[xong] bieu-do")


# Giai đoạn nào đã cài đặt thì thêm vào đây; thứ tự khai báo là thứ tự chạy của "tat-ca".
CAC_BUOC: dict[str, Callable[[CauHinh], None]] = {
    "nap": giai_doan_nap,
    "lam-sach": giai_doan_lam_sach,
    "phan-tich": giai_doan_phan_tich,
    "bieu-do": giai_doan_bieu_do,
}


def chay_giai_doan(ten: str, cau_hinh: CauHinh) -> None:
    """Chạy một giai đoạn, hoặc cả bốn giai đoạn nếu ten là "tat-ca".

    Tham so:
        ten: một trong CAC_GIAI_DOAN.
        cau_hinh: cấu hình dùng chung cho mọi giai đoạn.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiCauHinhError: khi giai đoạn được yêu cầu chưa được cài đặt.
    """
    from tai_nan_uk.lop_co_so import LoiCauHinhError

    can_chay = CAC_GIAI_DOAN[:-1] if ten == "tat-ca" else [ten]
    for buoc in can_chay:
        if buoc not in CAC_BUOC:
            raise LoiCauHinhError(f"Giai đoạn {buoc!r} chưa được cài đặt")
        logger.info("Bắt đầu giai đoạn %s", buoc)
        CAC_BUOC[buoc](cau_hinh)


def cap_nhat_tom_tat(cau_hinh: CauHinh, phan: dict[str, object]) -> None:
    """Gộp các khoá mới vào ket_qua/tom_tat.json (tạo mới nếu chưa có).

    Tham so:
        cau_hinh: cấu hình cung cấp đường dẫn tệp.
        phan: các khoá cần ghi thêm hoặc ghi đè.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiDuLieuError: khi tệp hiện có không phải JSON object hợp lệ, hoặc
            có giá trị không ghi được vào JSON.
        OSError: khi không đọc hoặc ghi được tệp.
    """
    from tai_nan_uk.lop_co_so import LoiDuLieuError

    duong_dan = cau_hinh.duong_dan("tom_tat")
    tom_tat: dict[str, object] = {}
    if duong_dan.exists():
        try:
            tom_tat = json.loads(duong_dan.read_text(encoding="utf-8"))
        except json.JSONDecodeError as loi:
            raise LoiDuLieuError(f"{duong_dan.name} không phải JSON hợp lệ") from loi
        if not isinstance(tom_tat, dict):
            raise LoiDuLieuError(f"{duong_dan.name} phải chứa một JSON object")

    tom_tat.update(phan)
    try:
        noi_dung = json.dumps(tom_tat, ensure_ascii=False, indent=2)
    except TypeError as loi:
        raise LoiDuLieuError(f"Giá trị không ghi được vào {duong_dan.name}: {loi}") from loi
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    duong_dan.write_text(noi_dung, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Chạy chương trình.

    Tham so:
        argv: danh sách tham số dòng lệnh; None thì dùng sys.argv.

    Tra ve:
        Mã thoát: 0 khi thành công, 1 khi có lỗi dữ liệu hoặc lỗi tệp.

    Ngoai le:
        SystemExit: khi tham số dòng lệnh sai (argparse thoát với mã 2).
    """
    thoi_diem_bat_dau = time.perf_counter()
    tham_so = doc_tham_so(argv)
    duong_dan_src = Path(__file__).resolve().parent / "src"
    if str(duong_dan_src) not in sys.path:
        sys.path.insert(0, str(duong_dan_src))

    from tai_nan_uk.cau_hinh import CauHinh
    from tai_nan_uk.lop_co_so import LoiDuLieuError

    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        random.seed(cau_hinh.seed)
        np.random.seed(cau_hinh.seed)
        tao_thu_muc_dau_ra(cau_hinh)
        thiet_lap_nhat_ky(cau_hinh.duong_dan("nhat_ky"))
        if tham_so.giai_doan == "tat-ca":
            cau_hinh.duong_dan("tom_tat").unlink(missing_ok=True)
        cap_nhat_tom_tat(
            cau_hinh,
            {
                "nhom": cau_hinh.nhom,
                "thanh_vien": cau_hinh.thanh_vien,
                "cau_hoi": cau_hinh.cau_hoi,
                "seed": cau_hinh.seed,
                "phien_ban_python": platform.python_version(),
            },
        )
        chay_giai_doan(tham_so.giai_doan, cau_hinh)
        cap_nhat_tom_tat(
            cau_hinh,
            {"thoi_gian_chay_giay": round(time.perf_counter() - thoi_diem_bat_dau, 1)},
        )
    except (LoiDuLieuError, OSError) as loi:
        if logging.getLogger().handlers:
            logger.error("%s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
