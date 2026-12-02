"""Điểm vào duy nhất của chương trình."""
import argparse
import sys
from pathlib import Path

CAC_GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]


def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--giai-doan", required=True, choices=CAC_GIAI_DOAN)
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Chạy chương trình, trả về mã thoát (0 là thành công)."""
    tham_so = doc_tham_so(argv)
    duong_dan_src = Path(__file__).resolve().parent / "src"
    sys.path.insert(0, str(duong_dan_src))
    import tai_nan_uk

    return 0


if __name__ == "__main__":
    sys.exit(main())