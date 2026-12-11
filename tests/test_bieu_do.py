import pandas as pd
import pytest
from matplotlib.figure import Figure

from tai_nan_uk.bieu_do import BoVeBieuDo, ve_bieu_do
from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import BangRongError, CotToanThieuError, ThieuCotError


@pytest.fixture
def cau_hinh(tmp_path):
    return CauHinh(
        {
            "seed": 42,
            "duong_dan": {"hinh": "ket_qua/hinh"},
            "nguon": {},
            "khoa_ghep": "collision_index",
            "cot_bat_buoc": {},
            "nguong": {
                "ma_khong_xac_dinh": [-1],
                "ma_loai_duong_loai_tru_so_sanh": [9],
                "nghiem_trong": [1, 2],
            },
            "phan_tich": {
                "ten_thu": {
                    1: "Chủ nhật",
                    2: "Thứ Hai",
                    3: "Thứ Ba",
                    4: "Thứ Tư",
                    5: "Thứ Năm",
                    6: "Thứ Sáu",
                    7: "Thứ Bảy",
                }
            },
        },
        thu_muc_goc=tmp_path,
    )


@pytest.fixture
def bang_mau():
    """Bảng cấp phương tiện: vụ A có 3 xe, vụ B có 1 xe, vụ C có 2 xe."""
    return pd.DataFrame(
        {
            "collision_index": ["A", "A", "A", "B", "C", "C"],
            "time": ["00:30", "00:30", "00:30", "08:10", "17:45", "17:45"],
            "day_of_week": [2, 2, 2, 1, 6, 6],
            "road_type": [6, 6, 6, 3, 6, 6],
            "collision_severity": [1, 1, 1, 3, 2, 2],
            "nhom_phuong_tien": ["Ô tô", "Ô tô", "Mô tô", "Ô tô", "Xe đạp", "Ô tô"],
        }
    )


def test_luu_hinh_tao_thu_muc_va_tep_png(cau_hinh, tmp_path):
    hinh = Figure()
    hinh.subplots().plot([1, 2, 3])
    duong_dan = BoVeBieuDo(cau_hinh).luu_hinh(hinh, tmp_path / "moi" / "hinh", "thu")
    assert duong_dan.name == "thu.png"
    assert duong_dan.is_file()


def test_doi_nhan_giu_nhan_chu_va_ma_la():
    cot = pd.Series([6, "Roundabout", 99])
    ket_qua = BoVeBieuDo._doi_nhan(cot, {6: "Đường đơn"})
    assert ket_qua.tolist() == ["Đường đơn", "Roundabout", "99"]


def test_heatmap_dem_moi_vu_mot_lan(cau_hinh, bang_mau):
    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang_mau)
    ma_tran = hinh.axes[0].images[0].get_array()
    assert ma_tran.shape == (7, 24)
    assert int(ma_tran.sum()) == 3
    assert int(ma_tran[1, 0]) == 1
    assert int(ma_tran[0, 8]) == 1
    assert int(ma_tran[5, 17]) == 1


def test_dem_theo_vu_can_cot_collision_index(cau_hinh, bang_mau):
    bang = bang_mau.drop(columns=["collision_index"])
    with pytest.raises(ThieuCotError):
        BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang)


def test_ty_le_nghiem_trong_theo_loai_duong_tinh_theo_vu(cau_hinh, bang_mau):
    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang_mau)
    do_rong = [thanh.get_width() for thanh in hinh.axes[0].patches]
    assert do_rong == pytest.approx([0.0, 100.0])


def test_loai_ma_duong_khong_xac_dinh_khoi_bieu_do(cau_hinh, bang_mau):
    """Kiem tra ma loai duong trong cau hinh bi loai khoi bieu do."""
    them = pd.DataFrame(
        {
            "collision_index": ["D"],
            "time": ["10:00"],
            "day_of_week": [3],
            "road_type": [9],
            "collision_severity": [1],
            "nhom_phuong_tien": ["Ô tô"],
        }
    )
    bang = pd.concat([bang_mau, them], ignore_index=True)

    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang)

    nhan = [tick.get_text() for tick in hinh.axes[0].get_yticklabels()]

    assert not any("Không xác định" in ten for ten in nhan)
    assert len(hinh.axes[0].patches) == 2


def test_ty_le_nghiem_trong_theo_nhom_phuong_tien_tinh_theo_vu(cau_hinh, bang_mau):
    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang_mau)
    do_rong = [thanh.get_width() for thanh in hinh.axes[0].patches]
    assert do_rong == pytest.approx([200 / 3, 100.0, 100.0])


def test_phan_bo_gio_ngay_lam_viec_cuoi_tuan(cau_hinh, bang_mau):
    hinh = BoVeBieuDo(cau_hinh).ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan(bang_mau)
    lam_viec, cuoi_tuan = hinh.axes[0].lines
    assert lam_viec.get_ydata()[0] == pytest.approx(50.0)
    assert lam_viec.get_ydata()[17] == pytest.approx(50.0)
    assert cuoi_tuan.get_ydata()[8] == pytest.approx(100.0)


def test_ve_bieu_do_tao_du_tep_png(bang_mau, tmp_path):
    cac_tep = ve_bieu_do(bang_mau, tmp_path)
    assert len(cac_tep) == 4
    assert all(tep.suffix == ".png" and tep.is_file() for tep in cac_tep)
    assert all(tep.parent == tmp_path for tep in cac_tep)


def test_ve_bieu_do_bang_rong(bang_mau, tmp_path):
    with pytest.raises(BangRongError):
        ve_bieu_do(bang_mau.iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot(bang_mau, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns=["nhom_phuong_tien"]), tmp_path)


def test_ve_bieu_do_cot_toan_thieu(bang_mau, tmp_path):
    with pytest.raises(CotToanThieuError):
        ve_bieu_do(bang_mau.assign(road_type=-1), tmp_path)


def test_ve_bieu_do_bat_bien_dau_vao(bang_mau, tmp_path):
    ban_sao = bang_mau.copy()
    lan_1 = ve_bieu_do(bang_mau, tmp_path / "lan1")
    lan_2 = ve_bieu_do(bang_mau, tmp_path / "lan2")
    pd.testing.assert_frame_equal(bang_mau, ban_sao)
    assert [tep.name for tep in lan_1] == [tep.name for tep in lan_2]


def test_bo_nhom_va_loai_duong_khong_xac_dinh(cau_hinh, bang_mau):
    them = pd.DataFrame(
        {
            "collision_index": ["D", "E"],
            "time": ["10:00", "11:00"],
            "day_of_week": [3, 4],
            "road_type": [6, -1],
            "collision_severity": [3, 3],
            "nhom_phuong_tien": ["Không xác định", "Ô tô"],
        }
    )
    bang = pd.concat([bang_mau, them], ignore_index=True)
    bo_ve = BoVeBieuDo(cau_hinh)
    hinh_xe = bo_ve.ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang)
    assert len(hinh_xe.axes[0].patches) == 3
    hinh_duong = bo_ve.ve_ty_le_nghiem_trong_theo_loai_duong(bang)
    assert len(hinh_duong.axes[0].patches) == 2
