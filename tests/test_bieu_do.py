import pytest

from tai_nan_uk.bieu_do import BoVeBieuDo
from tai_nan_uk.cau_hinh import CauHinh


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