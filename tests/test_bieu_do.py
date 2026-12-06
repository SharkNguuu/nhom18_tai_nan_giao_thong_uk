import pytest
from tai_nan_uk.bieu_do import BoVeBieuDo, ve_bieu_do
from tai_nan_uk.cau_hinh import CauHinh
from matplotlib.figure import Figure
import pandas as pd

from tai_nan_uk.lop_co_so import BangRongError, ThieuCotError


@pytest.fixture
def cau_hinh(tmp_path):
    return CauHinh(
        {
            "seed": 42,
            "duong_dan": {"hinh": "ket_qua/hinh"},
            "nguon": {},
            "khoa_ghep": "collision_index",
            "cot_bat_buoc": {},
            "nguong": {},
        },
        thu_muc_goc=tmp_path,
    )


def test_thu_muc_hinh_theo_cau_hinh(cau_hinh, tmp_path):
    bo_ve = BoVeBieuDo(cau_hinh)
    assert bo_ve.thu_muc_hinh == tmp_path / "ket_qua" / "hinh"
def test_luu_hinh_tao_tep_png(cau_hinh):
    hinh = Figure()
    hinh.subplots().plot([1, 2, 3])
    duong_dan = BoVeBieuDo(cau_hinh).luu_hinh(hinh, "thu")
    assert duong_dan.name == "thu.png"
    assert duong_dan.is_file()
def test_kiem_tra_bang_hop_le_khong_loi():
    bang = pd.DataFrame({"a": [1], "b": [2]})
    BoVeBieuDo.kiem_tra_bang(bang, ["a", "b"])


def test_kiem_tra_bang_rong_bao_loi():
    bang = pd.DataFrame({"a": []})
    with pytest.raises(BangRongError):
        BoVeBieuDo.kiem_tra_bang(bang, ["a"])


def test_kiem_tra_bang_thieu_cot_bao_loi():
    bang = pd.DataFrame({"a": [1]})
    with pytest.raises(ThieuCotError):
        BoVeBieuDo.kiem_tra_bang(bang, ["a", "b"])
def test_ve_so_vu_theo_gio_dem_dung(cau_hinh):
    bang = pd.DataFrame({"time": ["00:30", "00:45", "08:10"]})
    hinh = BoVeBieuDo(cau_hinh).ve_so_vu_theo_gio(bang)
    chieu_cao = [cot.get_height() for cot in hinh.axes[0].patches]
    assert len(chieu_cao) == 24
    assert chieu_cao[0] == 2
    assert chieu_cao[8] == 1
    assert chieu_cao[1] == 0


def test_ve_so_vu_theo_gio_thieu_cot_bao_loi(cau_hinh):
    bang = pd.DataFrame({"a": [1]})
    with pytest.raises(ThieuCotError):
        BoVeBieuDo(cau_hinh).ve_so_vu_theo_gio(bang)
def test_gan_nhan_giu_ma_la():
    ma = pd.Series([6, 9])
    ket_qua = BoVeBieuDo._gan_nhan(ma, {"6": "Single carriageway"})
    assert ket_qua.tolist() == ["Single carriageway", "9"]


def test_ve_so_vu_theo_loai_duong_dem_dung(cau_hinh):
    bang = pd.DataFrame({"road_type": [6, 6, 3, 1, -1]})
    nhan = {"6": "Single carriageway", "3": "Dual carriageway"}
    hinh = BoVeBieuDo(cau_hinh).ve_so_vu_theo_loai_duong(bang, nhan)
    chieu_cao = [cot.get_height() for cot in hinh.axes[0].patches]
    assert sorted(chieu_cao) == [1, 1, 2]
def test_ve_ty_le_nghiem_trong_theo_loai_duong(cau_hinh):
    bang = pd.DataFrame(
        {
            "road_type": [6, 6, 6, 6, 3, 3],
            "collision_severity": [1, 3, 3, 3, 2, 2],
        }
    )
    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang)
    chieu_cao = [cot.get_height() for cot in hinh.axes[0].patches]
    assert sorted(chieu_cao) == pytest.approx([25.0, 100.0])
def test_ve_heatmap_thu_gio_dem_dung(cau_hinh):
    bang = pd.DataFrame(
        {
            "day_of_week": [2, 2, 1],
            "time": ["00:30", "00:45", "08:10"],
        }
    )
    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang)
    ma_tran = hinh.axes[0].images[0].get_array()
    assert ma_tran.shape == (7, 24)
    assert int(ma_tran[1, 0]) == 2
    assert int(ma_tran[0, 8]) == 1
    assert int(ma_tran.sum()) == 3
def test_ve_bieu_do_luu_du_bon_hinh(cau_hinh):
    bang = pd.DataFrame(
        {
            "time": ["00:30", "08:10", "17:45"],
            "day_of_week": [2, 1, 6],
            "road_type": [6, 3, 6],
            "collision_severity": [1, 3, 2],
        }
    )
    tra_cuu = {"road_type": {"6": "Single carriageway", "3": "Dual carriageway"}}
    cac_tep = ve_bieu_do(cau_hinh, bang, tra_cuu)
    assert len(cac_tep) == 4
    assert all(tep.is_file() for tep in cac_tep)