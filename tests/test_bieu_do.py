import pytest

from tai_nan_uk.bieu_do import BoVeBieuDo
from tai_nan_uk.cau_hinh import CauHinh
from matplotlib.figure import Figure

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