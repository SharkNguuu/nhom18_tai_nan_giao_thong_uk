"""Kiem thu BoPhanTich, tong_hop va tra_loi_cau_hoi."""

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    LoiCauHinhError,
    ThieuCotError,
)
from tai_nan_uk.phan_tich import (
    BoPhanTich,
    tong_hop as ham_tong_hop,
    tra_loi_cau_hoi as ham_tra_loi_cau_hoi,
)


@pytest.fixture
def bo_phan_tich():
    """Tao BoPhanTich voi cau hinh mau hop le."""
    cau_hinh = {
        "phan_tich": {
            "cot": {
                "khoa_vu": "collision_index",
                "gio": "time",
                "thu": "day_of_week",
                "loai_duong": "road_type",
                "loai_duong_nhan": "road_type_nhan",
                "nhom_phuong_tien": "vehicle_type",
                "muc_do_nghiem_trong": "collision_severity",
                "gio_nhom": "gio_bat_dau",
            },
            "dinh_dang_gio": "%H:%M",
            "so_gio_trong_ngay": 24,
            "do_dai_khung_gio": 1,
            "nhan_khung_gio": "{gio_bat_dau:02d}:00-{gio_ket_thuc:02d}:00",
            "ten_thu": {
                1: "Chủ nhật",
                2: "Thứ Hai",
                3: "Thứ Ba",
                4: "Thứ Tư",
                5: "Thứ Năm",
                6: "Thứ Sáu",
                7: "Thứ Bảy",
            },
            "nhan_khong_xac_dinh": "Không xác định",
            "so_chu_so_thap_phan": 2,
        },
        "nguong": {
            "nghiem_trong": [1, 2],
            "ma_khong_xac_dinh": [-1],
            "ma_loai_duong_loai_tru_so_sanh": [9],
        },
    }
    return BoPhanTich(cau_hinh)


@pytest.fixture
def bang_mau():
    """Tao bang tai nan nho de kiem tra phep tinh bang tay."""
    return pd.DataFrame(
        {
            "collision_index": ["A", "A", "B", "C", "D", "E", "F"],
            "time": ["08:10", "08:12", "08:48", "17:10", "17:20", "17:30", "17:40"],
            "day_of_week": [2, 2, 2, 6, 6, 6, 6],
            "road_type": [6, 6, 6, 6, 3, 3, 3],
            "road_type_nhan": [
                "Single carriageway",
                "Single carriageway",
                "Single carriageway",
                "Single carriageway",
                "Dual carriageway",
                "Dual carriageway",
                "Dual carriageway",
            ],
            "vehicle_type": [1, 1, 1, 2, 2, 2, 1],
            "collision_severity": [1, 1, 3, 3, 2, 2, 3],
        }
    )


def test_khoi_tao_voi_doi_tuong_cau_hinh():
    """Kiem tra co the khoi tao BoPhanTich tu CauHinh."""
    cau_hinh = CauHinh.tu_tep()
    bo_phan_tich = BoPhanTich(cau_hinh)

    assert bo_phan_tich.khoa_vu == "collision_index"
    assert cau_hinh.ma_loai_duong_loai_tru_so_sanh == [9]


def test_tong_hop_tinh_tay_theo_loai_duong(bo_phan_tich, bang_mau):
    """Kiem tra so vu va ty le nghiem trong theo loai duong."""
    ket_qua = bo_phan_tich.tong_hop(bang_mau, ["road_type"])
    theo_duong = ket_qua.set_index("road_type")

    assert int(theo_duong.loc[6, "so_vu"]) == 3
    assert int(theo_duong.loc[6, "so_vu_nghiem_trong"]) == 1
    assert theo_duong.loc[6, "ty_le_nghiem_trong_phan_tram"] == pytest.approx(100 / 3)
    assert int(theo_duong.loc[3, "so_vu"]) == 3
    assert int(theo_duong.loc[3, "so_vu_nghiem_trong"]) == 2
    assert theo_duong.loc[3, "ty_le_nghiem_trong_phan_tram"] == pytest.approx(200 / 3)


def test_tong_hop_bang_rong_bao_loi(bo_phan_tich):
    """Kiem tra tong_hop bao BangRongError khi bang khong co dong."""
    bang = pd.DataFrame(
        columns=["collision_index", "collision_severity", "road_type"]
    )

    with pytest.raises(BangRongError):
        bo_phan_tich.tong_hop(bang, ["road_type"])


def test_tong_hop_thieu_cot_nhom_bao_loi(bo_phan_tich, bang_mau):
    """Kiem tra tong_hop bao ThieuCotError khi thieu cot nhom."""
    bang = bang_mau.drop(columns=["road_type"])

    with pytest.raises(ThieuCotError):
        bo_phan_tich.tong_hop(bang, ["road_type"])


def test_tong_hop_sai_kieu_cot_nhom_bao_loi(bo_phan_tich, bang_mau):
    """Kiem tra tong_hop bao LoiCauHinhError khi ten cot khong phai chuoi."""
    with pytest.raises(LoiCauHinhError):
        bo_phan_tich.tong_hop(bang_mau, [1])


def test_tong_hop_theo_chuoi_bao_loi_cau_hinh(bo_phan_tich, bang_mau):
    """Kiem tra tong_hop bao LoiCauHinhError khi theo la chuoi."""
    with pytest.raises(LoiCauHinhError, match="^theo phai la danh sach ten cot$"):
        bo_phan_tich.tong_hop(bang_mau, "road_type")


def test_tong_hop_cot_muc_do_toan_thieu_bao_loi(bo_phan_tich, bang_mau):
    """Kiem tra tong_hop bao CotToanThieuError khi cot muc do toan gia tri thieu."""
    bang = bang_mau.copy(deep=True)
    bang["collision_severity"] = None

    with pytest.raises(CotToanThieuError):
        bo_phan_tich.tong_hop(bang, ["road_type"])


def test_tong_hop_khong_sua_bang_va_lap_lai_giong_nhau(bo_phan_tich, bang_mau):
    """Kiem tra tong_hop khong sua bang dau vao va cho ket qua lap lai."""
    ban_goc = bang_mau.copy(deep=True)
    lan_mot = bo_phan_tich.tong_hop(bang_mau, ["road_type"])
    lan_hai = bo_phan_tich.tong_hop(bang_mau, ["road_type"])

    assert_frame_equal(bang_mau, ban_goc)
    assert_frame_equal(lan_mot, lan_hai)


def test_tra_loi_cau_hoi_tinh_tay(bo_phan_tich, bang_mau):
    """Kiem tra ket qua tra loi cau hoi bang cach tinh tay."""
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(bang_mau)

    assert ket_qua["khung_thu_gio_cao_diem"] == (
        "Thứ Sáu (day_of_week=6), 17:00-18:00"
    )
    assert ket_qua["so_vu_tai_nan_khung_thu_gio_cao_diem"] == 4
    assert ket_qua["ty_le_nghiem_trong_theo_loai_duong"] == (
        "Dual carriageway=66.67%; Single carriageway=33.33%"
    )
    assert ket_qua["loai_duong_ty_le_nghiem_trong_cao_nhat"] == (
        "Dual carriageway (66.67%)"
    )
    assert ket_qua["loai_duong_ty_le_nghiem_trong_thap_nhat"] == (
        "Single carriageway (33.33%)"
    )
    assert ket_qua["chenh_lech_ty_le_nghiem_trong_diem_phan_tram"] == pytest.approx(33.33)
    assert ket_qua["ty_le_nghiem_trong_theo_nhom_phuong_tien"] == (
        "1=33.33%; 2=66.67%"
    )
    assert ket_qua["nhom_phuong_tien_ty_le_nghiem_trong_cao_nhat"] == "2 (66.67%)"
    assert ket_qua["nhom_phuong_tien_ty_le_nghiem_trong_thap_nhat"] == "1 (33.33%)"
    assert ket_qua[
        "chenh_lech_ty_le_nghiem_trong_nhom_phuong_tien_diem_phan_tram"
    ] == pytest.approx(33.33)
    assert all(type(gia_tri) in (int, float, str) for gia_tri in ket_qua.values())


def test_ty_le_phuong_tien_dem_theo_vu_bo_unknown(bo_phan_tich):
    """Kiem tra ty le phuong tien dem theo vu va bo nhom chua xac dinh."""
    bo_phan_tich._cot["nhom_phuong_tien"] = "nhom_phuong_tien"
    bang = pd.DataFrame(
        {
            "collision_index": ["A", "A", "B", "C", "D"],
            "time": ["17:10"] * 5,
            "day_of_week": [6] * 5,
            "road_type": [3] * 5,
            "road_type_nhan": ["Dual carriageway"] * 5,
            "nhom_phuong_tien": [
                "Mo to",
                "Mo to",
                "Mo to",
                "Xe dap",
                "Không xác định",
            ],
            "collision_severity": [1, 1, 3, 3, 1],
        }
    )

    ket_qua = bo_phan_tich.tra_loi_cau_hoi(bang)

    assert ket_qua["ty_le_nghiem_trong_theo_nhom_phuong_tien"] == (
        "Mo to=50.00%; Xe dap=0.00%"
    )
    assert ket_qua["nhom_phuong_tien_ty_le_nghiem_trong_cao_nhat"] == (
        "Mo to (50.00%)"
    )
    assert ket_qua["nhom_phuong_tien_ty_le_nghiem_trong_thap_nhat"] == (
        "Xe dap (0.00%)"
    )


def test_so_sanh_ty_le_khong_chon_loai_duong_ma_9(bo_phan_tich):
    """Kiem tra ma loai duong 9 hien trong bang nhung khong duoc so sanh."""
    bang = pd.DataFrame(
        {
            "collision_index": ["A", "B", "C", "D"],
            "road_type": [1, 1, 2, 9],
            "collision_severity": [1, 3, 1, 3],
        }
    )

    ket_qua = bo_phan_tich._so_sanh_ty_le(bang, "road_type")

    assert ket_qua[0] == "1=50.00%; 2=100.00%; 9=0.00%"
    assert ket_qua[1] == "2 (100.00%)"
    assert ket_qua[2] == "1 (50.00%)"
    assert ket_qua[3] == pytest.approx(50.0)


def test_tra_loi_cau_hoi_bang_rong_bao_loi(bo_phan_tich):
    """Kiem tra tra_loi_cau_hoi bao BangRongError khi bang trong."""
    bang = pd.DataFrame(
        columns=[
            "collision_index",
            "time",
            "day_of_week",
            "road_type",
            "vehicle_type",
            "collision_severity",
        ]
    )

    with pytest.raises(BangRongError):
        bo_phan_tich.tra_loi_cau_hoi(bang)


def test_tra_loi_cau_hoi_cot_gio_toan_thieu_bao_loi(bo_phan_tich, bang_mau):
    """Kiem tra tra_loi_cau_hoi bao CotToanThieuError khi khong co gio hop le."""
    bang = bang_mau.copy(deep=True)
    bang["time"] = None

    with pytest.raises(CotToanThieuError):
        bo_phan_tich.tra_loi_cau_hoi(bang)


def test_tra_loi_cau_hoi_khong_sua_bang_va_lap_lai_giong_nhau(
    bo_phan_tich, bang_mau
):
    """Kiem tra tra_loi_cau_hoi khong sua bang va cho ket qua lap lai."""
    ban_goc = bang_mau.copy(deep=True)
    lan_mot = bo_phan_tich.tra_loi_cau_hoi(bang_mau)
    lan_hai = bo_phan_tich.tra_loi_cau_hoi(bang_mau)

    assert bang_mau.equals(ban_goc)
    assert lan_mot == lan_hai


def test_ham_tong_hop_cong_khai_goi_lop(bo_phan_tich, bang_mau):
    """Kiem tra ham tong_hop cong khai chuyen tiep den BoPhanTich."""
    ket_qua = ham_tong_hop(bang_mau, ["road_type"])
    ket_qua_truc_tiep = bo_phan_tich.tong_hop(bang_mau, ["road_type"])

    assert_frame_equal(ket_qua, ket_qua_truc_tiep)


def test_ham_tra_loi_cong_khai_goi_lop(bo_phan_tich, bang_mau):
    """Kiem tra ham tra_loi_cau_hoi cong khai chuyen tiep den BoPhanTich."""
    bang_chuan = bang_mau.assign(nhom_phuong_tien=bang_mau["vehicle_type"])
    ket_qua = ham_tra_loi_cau_hoi(bang_chuan)
    ket_qua_truc_tiep = bo_phan_tich.tra_loi_cau_hoi(bang_mau)

    assert ket_qua == ket_qua_truc_tiep


def test_nhan_khong_xac_dinh_doc_tu_cau_hinh():
    """Kiem tra nhan khong xac dinh doi theo gia tri trong cau hinh."""
    cau_hinh_goc = CauHinh.tu_tep()
    phan_tich = cau_hinh_goc.phan_tich
    phan_tich["nhan_khong_xac_dinh"] = "Nhan bo qua"
    bo_phan_tich_tuy_chinh = BoPhanTich(
        {"phan_tich": phan_tich, "nguong": cau_hinh_goc.nguong}
    )
    bang = pd.DataFrame(
        {
            "collision_index": ["A", "B"],
            "collision_severity": [1, 1],
            "road_type": ["Roundabout", "Nhan bo qua"],
        }
    )

    ket_qua = bo_phan_tich_tuy_chinh.tong_hop(bang, ["road_type"])

    assert ket_qua["road_type"].tolist() == ["Roundabout"]


def test_khoi_tao_nhan_khong_xac_dinh_rong_bao_loi():
    """Kiem tra cau hinh bao LoiCauHinhError neu nhan khong xac dinh rong."""
    cau_hinh_goc = CauHinh.tu_tep()
    phan_tich = cau_hinh_goc.phan_tich
    phan_tich["nhan_khong_xac_dinh"] = "  "

    with pytest.raises(LoiCauHinhError, match="nhan_khong_xac_dinh"):
        BoPhanTich({"phan_tich": phan_tich, "nguong": cau_hinh_goc.nguong})
