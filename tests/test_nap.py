"""Kiểm thử khâu nạp và hợp nhất dữ liệu."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from tai_nan_uk.lop_co_so import BangRongError, ThieuCotError
from tai_nan_uk.nap import BoHopNhatDuLieu, nap_du_lieu

MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_csv_hop_le():
    df = nap_du_lieu(MAU / "collisions_mau.csv", ["collision_index", "road_type"])
    assert df.shape == (5, 6)


def test_nap_du_lieu_json_hop_le():
    bang = nap_du_lieu(MAU / "ma_tra_cuu_mau.json")
    assert bang["collision_severity"]["1"] == "Fatal"


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    with pytest.raises(FileNotFoundError):
        nap_du_lieu(tmp_path / "khong_co.csv")


def test_nap_du_lieu_bang_rong(tmp_path):
    tep = tmp_path / "rong.csv"
    tep.write_text("collision_index,date\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tep)


def test_nap_du_lieu_thieu_cot():
    with pytest.raises(ThieuCotError):
        nap_du_lieu(MAU / "collisions_mau.csv", ["cot_khong_ton_tai"])


def test_hop_nhat_ghi_nhan_khoa_khong_khop():
    cau_hinh = SimpleNamespace(khoa_ghep="collision_index")
    collisions = nap_du_lieu(MAU / "collisions_mau.csv")
    vehicles = nap_du_lieu(MAU / "vehicles_mau.csv")
    bo = BoHopNhatDuLieu(cau_hinh)
    ket_qua = bo.hop_nhat(collisions, vehicles)
    assert len(ket_qua) == 6
    assert bo.khoa_khong_khop == {"chi_co_o_collisions": 1, "chi_co_o_vehicles": 1}