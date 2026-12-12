"""Kiểm thử khâu nạp và hợp nhất dữ liệu."""
from pathlib import Path

import pandas as pd
import pytest

from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import (
    BangRongError,
    LoiDuLieuError,
    LoiHopNhatError,
    TepKhongTonTaiError,
    ThieuCotError,
)
from tai_nan_uk.nap import BoHopNhatDuLieu, NapCsv, NapJson, nap_du_lieu

MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_csv_hop_le():
    """nap_du_lieu đọc thư mục mẫu, ghép đủ cột vehicle và giữ đủ số vụ."""
    df = nap_du_lieu(MAU)
    so_vu = len(NapCsv(MAU / "collisions_mau.csv").nap())
    assert isinstance(df, pd.DataFrame)
    assert "vehicle_type" in df.columns
    assert df["collision_index"].nunique() == so_vu


def test_nap_du_lieu_json_hop_le():
    """NapJson đọc bảng tra mẫu thành từ điển mã sang nhãn."""
    bang = NapJson(MAU / "ma_tra_cuu_mau.json").nap()
    assert bang["collision_severity"]["1"] == "Fatal"


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    """Thư mục không tồn tại thì nap_du_lieu báo TepKhongTonTaiError."""
    with pytest.raises(TepKhongTonTaiError):
        nap_du_lieu(tmp_path / "khong_co")


def test_nap_csv_tep_khong_ton_tai(tmp_path):
    """Tệp CSV không tồn tại thì NapCsv.nap báo TepKhongTonTaiError."""
    with pytest.raises(TepKhongTonTaiError):
        NapCsv(tmp_path / "khong_co.csv").nap()


def test_nap_du_lieu_bang_rong(tmp_path):
    """Hai tệp CSV chỉ có dòng tiêu đề thì nap_du_lieu báo BangRongError."""
    (tmp_path / "collisions.csv").write_text("collision_index,date\n", encoding="utf-8")
    (tmp_path / "vehicles.csv").write_text("collision_index,vehicle_type\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tmp_path)


def test_nap_csv_thieu_cot():
    """Tệp thiếu cột bắt buộc thì NapCsv.nap báo ThieuCotError."""
    with pytest.raises(ThieuCotError):
        NapCsv(MAU / "collisions_mau.csv", ["cot_khong_ton_tai"]).nap()


def test_nap_csv_khoa_doc_dang_chuoi():
    """Cột khai báo trong cot_chuoi được đọc dạng chuỗi, không thành số."""
    df = NapCsv(MAU / "collisions_mau.csv", cot_chuoi=["collision_index"]).nap()
    assert all(isinstance(gia_tri, str) for gia_tri in df["collision_index"])


def test_nap_csv_khong_phai_utf8_bao_loi(tmp_path):
    """Tệp CSV không mã hoá UTF-8 thì NapCsv.nap báo LoiDuLieuError, không để truy vết tràn ra."""
    tep = tmp_path / "latin1.csv"
    tep.write_bytes("collision_index,ten\n001,Trân\n".encode("latin-1"))
    with pytest.raises(LoiDuLieuError, match="UTF-8"):
        NapCsv(tep).nap()


def test_nap_json_khong_phai_utf8_bao_loi(tmp_path):
    """Tệp JSON không mã hoá UTF-8 thì NapJson.nap báo LoiDuLieuError."""
    tep = tmp_path / "latin1.json"
    tep.write_bytes('{"road_type": {"1": "Vòng xuyên"}}'.encode("latin-1"))
    with pytest.raises(LoiDuLieuError, match="UTF-8"):
        NapJson(tep).nap()


def test_nap_va_hop_nhat_giong_nap_du_lieu():
    """BoHopNhatDuLieu.nap_va_hop_nhat cho cùng kết quả với hàm vỏ nap_du_lieu."""
    bo = BoHopNhatDuLieu(CauHinh.tu_tep())
    pd.testing.assert_frame_equal(bo.nap_va_hop_nhat(MAU), nap_du_lieu(MAU))


def test_hop_nhat_ghi_nhan_khoa_khong_khop():
    """BoHopNhatDuLieu đếm đúng số khoá chỉ có ở một bảng."""
    collisions = NapCsv(MAU / "collisions_mau.csv").nap()
    vehicles = NapCsv(MAU / "vehicles_mau.csv").nap()
    bo = BoHopNhatDuLieu(CauHinh.tu_tep())
    ket_qua = bo.hop_nhat(collisions, vehicles)
    assert len(ket_qua) == 7
    assert bo.khoa_khong_khop == {"chi_co_o_collisions": 1, "chi_co_o_vehicles": 1}


def test_hop_nhat_giu_moi_vu_tai_nan():
    """Ghép trái giữ lại mọi vụ tai nạn của bảng collisions."""
    collisions = NapCsv(MAU / "collisions_mau.csv").nap()
    vehicles = NapCsv(MAU / "vehicles_mau.csv").nap()
    ket_qua = BoHopNhatDuLieu(CauHinh.tu_tep()).hop_nhat(collisions, vehicles)
    assert set(ket_qua["collision_index"]) == set(collisions["collision_index"])


def test_hop_nhat_khoa_bang_vu_bi_trung():
    """Khoá bị trùng ở bảng collisions thì báo LoiHopNhatError."""
    collisions = pd.DataFrame({"collision_index": ["A", "A"], "road_type": [1, 2]})
    vehicles = pd.DataFrame({"collision_index": ["A"], "vehicle_type": [9]})
    with pytest.raises(LoiHopNhatError):
        BoHopNhatDuLieu(CauHinh.tu_tep()).hop_nhat(collisions, vehicles)
