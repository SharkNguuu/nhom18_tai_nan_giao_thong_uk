"""Cac ham cong khai cua goi tai nan UK."""
import pandas as pd

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTich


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
