"""Kiểm thử khâu nạp và hợp nhất dữ liệu."""
from pathlib import Path

import pandas as pd
import pytest

from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import (
    BangRongError,
    LoiHopNhatError,
    TepKhongTonTaiError,
    ThieuCotError,
)
from tai_nan_uk.nap import BoHopNhatDuLieu, NapCsv, NapJson, nap_du_lieu

COLLISIONS_MAU = """collision_index,date,time,day_of_week,collision_severity,road_type
2024010000001,01/01/2024,00:30,2,3,6
2024010000002,01/01/2024,08:15,2,2,3
2024010000003,02/01/2024,17:45,3,3,6
2024010000004,03/01/2024,23:10,4,1,1
2024010000005,04/01/2024,12:00,5,3,2
"""

VEHICLES_MAU = """collision_index,vehicle_type
2024010000001,9
2024010000001,1
2024010000002,9
2024010000003,9
2024010000004,3
2024010000004,9
2024010000006,9
"""

TRA_CUU_MAU = """{
  "road_type": {"1": "Roundabout", "3": "Dual carriageway", "6": "Single carriageway"},
  "collision_severity": {"1": "Fatal", "2": "Serious", "3": "Slight"}
}
"""


@pytest.fixture
def mau(tmp_path) -> Path:
    """Ghi bộ dữ liệu mẫu nhỏ vào thư mục tạm.

    Tham so:
        tmp_path: thư mục tạm pytest cấp cho mỗi test.

    Tra ve:
        Thư mục chứa collisions_mau.csv, vehicles_mau.csv và ma_tra_cuu_mau.json.
        Vụ 2024010000005 chỉ có ở collisions, vụ 2024010000006 chỉ có ở vehicles.
    """
    (tmp_path / "collisions_mau.csv").write_text(COLLISIONS_MAU, encoding="utf-8")
    (tmp_path / "vehicles_mau.csv").write_text(VEHICLES_MAU, encoding="utf-8")
    (tmp_path / "ma_tra_cuu_mau.json").write_text(TRA_CUU_MAU, encoding="utf-8")
    return tmp_path


def test_nap_du_lieu_csv_hop_le(mau):
    df = nap_du_lieu(mau)
    so_vu = len(NapCsv(mau / "collisions_mau.csv").nap())
    assert isinstance(df, pd.DataFrame)
    assert "vehicle_type" in df.columns
    assert df["collision_index"].nunique() == so_vu


def test_nap_du_lieu_json_hop_le(mau):
    bang = NapJson(mau / "ma_tra_cuu_mau.json").nap()
    assert bang["collision_severity"]["1"] == "Fatal"


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    with pytest.raises(TepKhongTonTaiError):
        nap_du_lieu(tmp_path / "khong_co")


def test_nap_csv_tep_khong_ton_tai(tmp_path):
    with pytest.raises(TepKhongTonTaiError):
        NapCsv(tmp_path / "khong_co.csv").nap()


def test_nap_du_lieu_bang_rong(tmp_path):
    (tmp_path / "collisions.csv").write_text("collision_index,date\n", encoding="utf-8")
    (tmp_path / "vehicles.csv").write_text("collision_index,vehicle_type\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tmp_path)


def test_nap_csv_thieu_cot(mau):
    with pytest.raises(ThieuCotError):
        NapCsv(mau / "collisions_mau.csv", ["cot_khong_ton_tai"]).nap()


def test_nap_csv_khoa_doc_dang_chuoi(mau):
    df = NapCsv(mau / "collisions_mau.csv", cot_chuoi=["collision_index"]).nap()
    assert all(isinstance(gia_tri, str) for gia_tri in df["collision_index"])


def test_hop_nhat_ghi_nhan_khoa_khong_khop(mau):
    collisions = NapCsv(mau / "collisions_mau.csv").nap()
    vehicles = NapCsv(mau / "vehicles_mau.csv").nap()
    bo = BoHopNhatDuLieu(CauHinh.tu_tep())
    ket_qua = bo.hop_nhat(collisions, vehicles)
    assert len(ket_qua) == 7
    assert bo.khoa_khong_khop == {"chi_co_o_collisions": 1, "chi_co_o_vehicles": 1}


def test_hop_nhat_giu_moi_vu_tai_nan(mau):
    collisions = NapCsv(mau / "collisions_mau.csv").nap()
    vehicles = NapCsv(mau / "vehicles_mau.csv").nap()
    ket_qua = BoHopNhatDuLieu(CauHinh.tu_tep()).hop_nhat(collisions, vehicles)
    assert set(ket_qua["collision_index"]) == set(collisions["collision_index"])


def test_hop_nhat_khoa_bang_vu_bi_trung():
    collisions = pd.DataFrame({"collision_index": ["A", "A"], "road_type": [1, 2]})
    vehicles = pd.DataFrame({"collision_index": ["A"], "vehicle_type": [9]})
    with pytest.raises(LoiHopNhatError):
        BoHopNhatDuLieu(CauHinh.tu_tep()).hop_nhat(collisions, vehicles)