"""Kiểm thử điểm vào chay.py: tham số, các giai đoạn, nhật ký và tom_tat.json."""
import copy
import importlib
import json
import logging
import platform
import shutil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import yaml

import chay
from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import (
    LoiCauHinhError,
    LoiDuLieuError,
    TepKhongTonTaiError,
    ThieuCotError,
)

THU_MUC_GOC = Path(chay.__file__).resolve().parent


def _cau_hinh_thu(tep):
    """Tạo cấu hình giả chỉ trả về đường dẫn tệp tom_tat.json."""
    class CauHinhThu:
        def duong_dan(self, ten):
            assert ten == "tom_tat"
            return tep

    return CauHinhThu()


def test_main_dung_seed_va_ghi_tom_tat_chung(tmp_path, monkeypatch):
    """main ghi seed, nhóm, thành viên, câu hỏi và phiên bản Python vào tom_tat.json."""
    class CauHinhThu:
        seed = 42
        nhom = "18"
        thanh_vien = ["24110249"]
        cau_hoi = "Câu hỏi nghiên cứu"

        def duong_dan(self, ten):
            assert ten == "nhat_ky"
            return tmp_path / "nhat_ky.log"

    cau_hinh = CauHinhThu()
    monkeypatch.setattr(CauHinh, "tu_tep", classmethod(lambda cls, _: cau_hinh))
    monkeypatch.setattr(chay, "tao_thu_muc_dau_ra", lambda _: None)
    monkeypatch.setattr(chay, "thiet_lap_nhat_ky", lambda _: None)
    monkeypatch.setattr(chay, "chay_giai_doan", lambda *_: None)
    monkeypatch.setattr(chay, "time", SimpleNamespace(perf_counter=iter([10.0, 12.34]).__next__))
    random_seeds = []
    numpy_seeds = []
    monkeypatch.setattr(chay.random, "seed", random_seeds.append)
    monkeypatch.setattr(chay.np.random, "seed", numpy_seeds.append)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    assert chay.main(["--giai-doan", "nap"]) == 0

    assert random_seeds == [42]
    assert numpy_seeds == [42]
    assert cac_phan == [
        {
            "nhom": "18",
            "thanh_vien": ["24110249"],
            "cau_hoi": "Câu hỏi nghiên cứu",
            "seed": 42,
            "phien_ban_python": platform.python_version(),
        },
        {"thoi_gian_chay_giay": 2.3},
    ]


def test_main_loi_du_lieu_in_mot_dong_va_tra_ma_1(capsys, monkeypatch):
    """Lỗi dữ liệu thì main in đúng một dòng [loi] và trả mã 1, không in truy vết."""
    def nem_loi(cls, _):
        raise LoiCauHinhError("Không tìm thấy tệp cấu hình: khong_co.yaml")

    monkeypatch.setattr(CauHinh, "tu_tep", classmethod(nem_loi))

    assert chay.main(["--giai-doan", "nap"]) == 1

    loi = capsys.readouterr().err
    assert loi == "[loi] Không tìm thấy tệp cấu hình: khong_co.yaml\n"


def test_main_tat_ca_xoa_tom_tat_cu(tmp_path, monkeypatch):
    """Chạy tat-ca thì xoá tom_tat.json cũ trước khi ghi mới."""
    tep = tmp_path / "tom_tat.json"
    tep.write_text('{"so_dong_tho": 999, "nhom": "cu"}', encoding="utf-8")

    class CauHinhThu:
        seed = 1
        nhom = "18"
        thanh_vien = []
        cau_hoi = "?"

        def duong_dan(self, ten):
            return {"nhat_ky": tmp_path / "nhat_ky.log", "tom_tat": tep}[ten]

    cau_hinh = CauHinhThu()
    monkeypatch.setattr(CauHinh, "tu_tep", classmethod(lambda cls, _: cau_hinh))
    monkeypatch.setattr(chay, "tao_thu_muc_dau_ra", lambda _: None)
    monkeypatch.setattr(chay, "thiet_lap_nhat_ky", lambda _: None)
    monkeypatch.setattr(chay, "chay_giai_doan", lambda *_: None)

    assert chay.main(["--giai-doan", "tat-ca"]) == 0

    tom_tat = json.loads(tep.read_text(encoding="utf-8"))
    assert "so_dong_tho" not in tom_tat
    assert tom_tat["nhom"] == "18"


def test_chay_giai_doan_chua_cai_dat(monkeypatch):
    """Giai đoạn chưa có hàm xử lý thì báo LoiCauHinhError."""
    monkeypatch.setattr(chay, "CAC_BUOC", {})
    with pytest.raises(LoiCauHinhError):
        chay.chay_giai_doan("lam-sach", cau_hinh=None)


def test_cap_nhat_tom_tat_tao_moi_va_gop_khoa(tmp_path):
    """cap_nhat_tom_tat tạo tệp mới, gộp khoá và ghi UTF-8 không thoát dấu."""
    tep_tom_tat = tmp_path / "ket_qua" / "tom_tat.json"
    cau_hinh = _cau_hinh_thu(tep_tom_tat)
    chay.cap_nhat_tom_tat(cau_hinh, {"cau_hoi": "Tai nạn giao thông", "so_vu": 3})

    assert json.loads(tep_tom_tat.read_text(encoding="utf-8")) == {
        "cau_hoi": "Tai nạn giao thông",
        "so_vu": 3,
    }
    assert "Tai nạn giao thông" in tep_tom_tat.read_text(encoding="utf-8")

    chay.cap_nhat_tom_tat(cau_hinh, {"so_vu": 4, "so_phuong_tien": 5})

    assert json.loads(tep_tom_tat.read_text(encoding="utf-8")) == {
        "cau_hoi": "Tai nạn giao thông",
        "so_vu": 4,
        "so_phuong_tien": 5,
    }


def test_cap_nhat_tom_tat_tep_hong(tmp_path):
    """tom_tat.json không phải JSON hợp lệ thì báo LoiDuLieuError."""
    tep = tmp_path / "tom_tat.json"
    tep.write_text("{", encoding="utf-8")
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tep), {"so_vu": 1})


def test_cap_nhat_tom_tat_khong_phai_object(tmp_path):
    """tom_tat.json không phải đối tượng JSON thì báo LoiDuLieuError."""
    tep = tmp_path / "tom_tat.json"
    tep.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tep), {"so_vu": 1})


def test_cap_nhat_tom_tat_gia_tri_numpy(tmp_path):
    """Giá trị kiểu numpy không ghi được ra JSON thì báo LoiDuLieuError."""
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tmp_path / "tom_tat.json"), {"so_vu": np.int64(5)})


def _cau_hinh_nap_thu(tmp_path, cot_bat_buoc_collisions=None):
    """Tạo thư mục raw có hai tệp mẫu và một CauHinh thật trỏ vào tmp_path.

    Tham so:
        tmp_path: thư mục tạm của pytest, dùng làm thư mục gốc của cấu hình.
        cot_bat_buoc_collisions: cột bắt buộc của bảng collisions; None thì dùng
            collision_index và road_type.

    Tra ve:
        Đối tượng CauHinh đọc tệp từ tmp_path/data/raw.
    """
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_raw.mkdir(parents=True)
    (thu_muc_raw / "sample_collision.csv").write_text(
        "collision_index,date,time,day_of_week,collision_severity,road_type\n"
        "001,2024-01-01,12:00,1,1,1\n"
        "002,2024-01-02,13:00,2,2,2\n",
        encoding="utf-8",
    )
    (thu_muc_raw / "sample_vehicle.csv").write_text(
        "collision_index,vehicle_type\n"
        "001,1\n"
        "003,2\n",
        encoding="utf-8",
    )
    du_lieu = _du_lieu_cau_hinh_toi_thieu()
    du_lieu["duong_dan"] = {"raw": "data/raw", "tep_hop_nhat": "data/interim/hop_nhat.csv"}
    du_lieu["nguon"] = {
        "collisions": {
            "ten": "Tệp mẫu vụ",
            "loai": "csv",
            "thu_muc": "raw",
            "mau_tep": "*collision*.csv",
        },
        "vehicles": {
            "ten": "Tệp mẫu xe",
            "loai": "csv",
            "thu_muc": "raw",
            "mau_tep": "*vehicle*.csv",
        },
    }
    du_lieu["cot_bat_buoc"] = {
        "collisions": cot_bat_buoc_collisions or ["collision_index", "road_type"],
        "vehicles": ["collision_index", "vehicle_type"],
    }
    return CauHinh(du_lieu, thu_muc_goc=tmp_path)


def test_giai_doan_nap_ghi_csv_va_nhat_ky(tmp_path, caplog, capsys, monkeypatch):
    """Giai đoạn nap ghi hop_nhat.csv, in [xong] nap và ghi số dòng vào nhật ký."""
    cau_hinh = _cau_hinh_nap_thu(tmp_path)
    tep_dau_ra = tmp_path / "data" / "interim" / "hop_nhat.csv"
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    caplog.set_level(logging.INFO)
    chay.giai_doan_nap(cau_hinh)

    noi_dung_csv = pd.read_csv(tep_dau_ra, dtype={"collision_index": str})
    assert noi_dung_csv["collision_index"].tolist() == ["001", "002"]
    assert "Unnamed: 0" not in noi_dung_csv.columns
    assert "[xong] nap\n" == capsys.readouterr().out
    assert "collisions=2 dòng" in caplog.text
    assert "vehicles=2 dòng" in caplog.text
    assert "kết quả=2 dòng" in caplog.text
    assert "'chi_co_o_collisions': 1" in caplog.text
    assert "'chi_co_o_vehicles': 1" in caplog.text
    assert "có khoá chỉ xuất hiện ở một bảng" in caplog.text
    assert "Giai đoạn nap: ra 2 dòng, ghi vào data/interim/hop_nhat.csv" in caplog.text
    assert str(tmp_path) not in caplog.text
    assert cac_phan == [
        {
            "so_dong_tho": 2,
            "nguon_du_lieu": [
                {
                    "ten": "Tệp mẫu vụ",
                    "loai": "csv",
                    "duong_dan": "data/raw/sample_collision.csv",
                },
                {
                    "ten": "Tệp mẫu xe",
                    "loai": "csv",
                    "duong_dan": "data/raw/sample_vehicle.csv",
                },
            ],
        }
    ]


def test_giai_doan_nap_dung_cot_bat_buoc_cua_cau_hinh_duoc_truyen(tmp_path, monkeypatch):
    """Giai đoạn nap kiểm cột theo cấu hình được truyền vào, không theo cau_hinh.yaml mặc định."""
    cau_hinh = _cau_hinh_nap_thu(
        tmp_path, cot_bat_buoc_collisions=["collision_index", "cot_chi_co_o_cau_hinh_nay"]
    )
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda *_: None)

    with pytest.raises(ThieuCotError, match="cot_chi_co_o_cau_hinh_nay"):
        chay.giai_doan_nap(cau_hinh)


def test_duong_dan_tuong_doi_trong_kho(tmp_path):
    """Đường dẫn trong kho được đổi thành đường dẫn tương đối dạng posix."""
    cau_hinh = SimpleNamespace(thu_muc_goc=tmp_path)

    ket_qua = chay.duong_dan_tuong_doi(cau_hinh, tmp_path / "ket_qua" / "hinh")

    assert ket_qua == "ket_qua/hinh"


def test_duong_dan_tuong_doi_ngoai_kho_chi_lay_ten(tmp_path):
    """Đường dẫn ngoài kho chỉ giữ lại tên tệp."""
    cau_hinh = SimpleNamespace(thu_muc_goc=tmp_path / "kho")

    ket_qua = chay.duong_dan_tuong_doi(cau_hinh, tmp_path / "noi_khac" / "bang.csv")

    assert ket_qua == "bang.csv"


def test_doc_bang_trung_gian_giu_collision_index_dang_chuoi(tmp_path):
    """doc_bang_trung_gian giữ collision_index dạng chuỗi, các cột khác vẫn là số."""
    tep = tmp_path / "bang.csv"
    tep.write_text("collision_index,gia_tri\n001,5\n002,7\n", encoding="utf-8")

    bang = chay.doc_bang_trung_gian(tep)

    assert bang["collision_index"].tolist() == ["001", "002"]
    assert bang["gia_tri"].tolist() == [5, 7]


def test_doc_bang_trung_gian_thieu_tep(tmp_path):
    """Bảng trung gian không tồn tại thì báo TepKhongTonTaiError."""
    with pytest.raises(TepKhongTonTaiError):
        chay.doc_bang_trung_gian(tmp_path / "khong_co.csv")


def test_giai_doan_lam_sach_ghi_tep_sach_va_tom_tat(tmp_path, caplog, capsys, monkeypatch):
    """Giai đoạn lam-sach ghi sach.csv, in [xong] lam-sach và cập nhật tom_tat.json."""
    tep_hop_nhat = tmp_path / "interim" / "hop_nhat.csv"
    tep_hop_nhat.parent.mkdir()
    tep_hop_nhat.write_text(
        "collision_index,vehicle_type\n001,9\n002,2\n", encoding="utf-8"
    )
    tep_sach = tmp_path / "processed" / "sach.csv"
    thong_ke = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 2,
    }
    bang_nhan_duoc = []
    cau_hinh_nhan_duoc = []

    class BoLamSachGia:
        def __init__(self, cau_hinh):
            cau_hinh_nhan_duoc.append(cau_hinh)

        def lam_sach(self, bang):
            bang_nhan_duoc.append(bang)
            return bang.assign(nhom_phuong_tien=["Ô tô", "Mô tô"])

        def thong_ke(self, truoc, sau):
            return thong_ke

    # Gói xuất hàm lam_sach trùng tên mô-đun, nên lấy mô-đun bằng importlib.
    mod_lam_sach = importlib.import_module("tai_nan_uk.lam_sach")
    monkeypatch.setattr(mod_lam_sach, "BoLamSach", BoLamSachGia)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"tep_hop_nhat": tep_hop_nhat, "tep_sach": tep_sach}[ten]

    cau_hinh = CauHinhThu()
    caplog.set_level(logging.INFO)
    chay.giai_doan_lam_sach(cau_hinh)

    assert cau_hinh_nhan_duoc == [cau_hinh]
    assert "vào 2 dòng, ra 2 dòng, loại 0 dòng" in caplog.text
    assert "ghi vào processed/sach.csv" in caplog.text
    assert str(tmp_path) not in caplog.text
    assert bang_nhan_duoc[0]["collision_index"].tolist() == ["001", "002"]
    sach = pd.read_csv(tep_sach, dtype={"collision_index": str})
    assert sach["collision_index"].tolist() == ["001", "002"]
    assert sach["nhom_phuong_tien"].tolist() == ["Ô tô", "Mô tô"]
    assert "[xong] lam-sach\n" == capsys.readouterr().out
    assert cac_phan == [{"so_dong_sach": 2, "thong_ke_lam_sach": thong_ke}]


def test_giai_doan_lam_sach_dung_nguong_cua_cau_hinh_duoc_truyen(tmp_path, monkeypatch):
    """Hạ tuoi_xe_toi_da trong cấu hình được truyền vào thì kieu_sai tăng theo.

    Tệp mẫu có tuổi xe 85 và 12: với ngưỡng 80 có 2 ô sai kiểu, với ngưỡng 10 có 3.
    """
    tep_hop_nhat = tmp_path / "interim" / "hop_nhat.csv"
    tep_hop_nhat.parent.mkdir()
    shutil.copy(THU_MUC_GOC / "tests" / "du_lieu_mau" / "mau_lam_sach.csv", tep_hop_nhat)
    with (THU_MUC_GOC / "cau_hinh.yaml").open(encoding="utf-8") as tep:
        du_lieu_goc = yaml.safe_load(tep)

    def chay_voi_tuoi_xe_toi_da(nguong):
        du_lieu = copy.deepcopy(du_lieu_goc)
        du_lieu["nguong"]["tuoi_xe_toi_da"] = nguong
        du_lieu["duong_dan"]["tep_hop_nhat"] = str(tep_hop_nhat)
        du_lieu["duong_dan"]["tep_sach"] = str(tmp_path / "processed" / f"sach_{nguong}.csv")
        cac_phan = []
        monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))
        chay.giai_doan_lam_sach(CauHinh(du_lieu, thu_muc_goc=THU_MUC_GOC))
        return cac_phan[0]["thong_ke_lam_sach"]["kieu_sai"]

    assert chay_voi_tuoi_xe_toi_da(80) == 2
    assert chay_voi_tuoi_xe_toi_da(10) == 3


def test_giai_doan_lam_sach_thieu_bang_hop_nhat(tmp_path):
    """Chưa có hop_nhat.csv thì giai đoạn lam-sach báo TepKhongTonTaiError."""
    class CauHinhThu:
        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_lam_sach(CauHinhThu())


def test_giai_doan_bieu_do_goi_bo_ve_bieu_do_va_ghi_tom_tat(tmp_path, capsys, monkeypatch):
    """Giai đoạn bieu-do dùng BoVeBieuDo với cấu hình được truyền vào và ghi danh sách hình."""
    tep_sach = tmp_path / "processed" / "sach.csv"
    tep_sach.parent.mkdir()
    tep_sach.write_text("collision_index,road_type\n001,1\n002,2\n", encoding="utf-8")
    thu_muc_hinh = tmp_path / "ket_qua" / "hinh"
    da_goi = []
    cau_hinh_nhan_duoc = []

    class BoVeBieuDoGia:
        def __init__(self, cau_hinh):
            cau_hinh_nhan_duoc.append(cau_hinh)

        def ve_tat_ca(self, bang, thu_muc_ra):
            da_goi.append((bang, thu_muc_ra))
            return [thu_muc_ra / "a.png", thu_muc_ra / "b.png"]

    monkeypatch.setattr("tai_nan_uk.bieu_do.BoVeBieuDo", BoVeBieuDoGia)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"tep_sach": tep_sach, "hinh": thu_muc_hinh}[ten]

    cau_hinh = CauHinhThu()
    chay.giai_doan_bieu_do(cau_hinh)

    assert cau_hinh_nhan_duoc == [cau_hinh]
    bang, thu_muc_ra = da_goi[0]
    assert bang["collision_index"].tolist() == ["001", "002"]
    assert thu_muc_ra == thu_muc_hinh
    assert "[xong] bieu-do\n" == capsys.readouterr().out
    assert cac_phan == [{"hinh": ["ket_qua/hinh/a.png", "ket_qua/hinh/b.png"]}]


def test_giai_doan_bieu_do_thieu_bang_sach(tmp_path):
    """Chưa có sach.csv thì giai đoạn bieu-do báo TepKhongTonTaiError."""
    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_bieu_do(CauHinhThu())


def test_giai_doan_phan_tich_ghi_bang_va_tom_tat(tmp_path, capsys, monkeypatch):
    """Giai đoạn phan-tich dùng BoPhanTich với cấu hình được truyền vào, xuất bảng và tom_tat."""
    tep_sach = tmp_path / "processed" / "sach.csv"
    tep_sach.parent.mkdir()
    tep_sach.write_text("collision_index,road_type\n001,1\n002,2\n", encoding="utf-8")
    thu_muc_bang = tmp_path / "ket_qua" / "bang"
    da_goi = []
    cau_hinh_nhan_duoc = []
    ket_qua = {"khung_thu_gio_cao_diem": "day_of_week=6, 15:00-16:00"}

    class BoPhanTichGia:
        def __init__(self, cau_hinh):
            cau_hinh_nhan_duoc.append(cau_hinh)

        def tong_hop(self, bang, theo):
            da_goi.append((bang, theo))
            return pd.DataFrame({"nhom": ["a"], "so_vu": [2]})

        def tra_loi_cau_hoi(self, bang):
            return ket_qua

    monkeypatch.setattr("tai_nan_uk.phan_tich.BoPhanTich", BoPhanTichGia)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path
        bang_tong_hop = {
            "so_vu_theo_loai_duong": ["road_type"],
            "so_vu_theo_nhom_phuong_tien": ["nhom_phuong_tien"],
            "so_vu_theo_thu_gio": ["day_of_week", "gio"],
        }

        def duong_dan(self, ten):
            return {"tep_sach": tep_sach, "bang": thu_muc_bang}[ten]

    cau_hinh = CauHinhThu()
    chay.giai_doan_phan_tich(cau_hinh)

    assert cau_hinh_nhan_duoc == [cau_hinh]
    assert [theo for _, theo in da_goi] == [
        ["road_type"],
        ["nhom_phuong_tien"],
        ["day_of_week", "gio"],
    ]
    assert da_goi[0][0]["collision_index"].tolist() == ["001", "002"]
    cac_tep = sorted(tep.name for tep in thu_muc_bang.iterdir())
    assert cac_tep == [
        "so_vu_theo_loai_duong.csv",
        "so_vu_theo_nhom_phuong_tien.csv",
        "so_vu_theo_thu_gio.csv",
    ]
    assert "[xong] phan-tich\n" == capsys.readouterr().out
    assert cac_phan == [
        {
            "ket_qua": ket_qua,
            "bang": [
                "ket_qua/bang/so_vu_theo_loai_duong.csv",
                "ket_qua/bang/so_vu_theo_nhom_phuong_tien.csv",
                "ket_qua/bang/so_vu_theo_thu_gio.csv",
            ],
        }
    ]


def test_giai_doan_phan_tich_thieu_bang_sach(tmp_path):
    """Chưa có sach.csv thì giai đoạn phan-tich báo TepKhongTonTaiError."""
    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_phan_tich(CauHinhThu())


def _du_lieu_cau_hinh_toi_thieu():
    """Tạo từ điển cấu hình nhỏ nhất qua được bước kiểm tra của CauHinh."""
    return {
        "seed": 42,
        "duong_dan": {},
        "nguon": {},
        "khoa_ghep": "collision_index",
        "cot_bat_buoc": {},
        "nguong": {"ma_loai_duong_loai_tru_so_sanh": [9]},
        "bang_tong_hop": {"so_vu_theo_loai_duong": ["road_type"]},
    }


def test_cau_hinh_bang_tong_hop_doc_tu_yaml():
    """bang_tong_hop đọc đúng ba bảng khai báo trong cau_hinh.yaml."""
    bang = CauHinh.tu_tep().bang_tong_hop
    assert bang == {
        "so_vu_theo_loai_duong": ["road_type"],
        "so_vu_theo_nhom_phuong_tien": ["nhom_phuong_tien"],
        "so_vu_theo_thu_gio": ["day_of_week", "gio"],
    }


@pytest.mark.parametrize("gia_tri", [None, {}, {"bang_a": []}, {"bang_a": "road_type"}])
def test_cau_hinh_bang_tong_hop_sai_dang_bao_loi(tmp_path, gia_tri):
    """Thiếu, rỗng hoặc sai dạng bang_tong_hop thì báo LoiCauHinhError."""
    du_lieu = _du_lieu_cau_hinh_toi_thieu()
    if gia_tri is None:
        del du_lieu["bang_tong_hop"]
    else:
        du_lieu["bang_tong_hop"] = gia_tri
    with pytest.raises(LoiCauHinhError):
        CauHinh(du_lieu, thu_muc_goc=tmp_path).bang_tong_hop


def test_cau_hinh_thieu_ma_loai_duong_loai_tru_bao_loi(tmp_path):
    """Thiếu ma_loai_duong_loai_tru_so_sanh thì báo lỗi, không âm thầm trả []."""
    du_lieu = _du_lieu_cau_hinh_toi_thieu()
    du_lieu["nguong"] = {}
    with pytest.raises(LoiCauHinhError):
        CauHinh(du_lieu, thu_muc_goc=tmp_path).ma_loai_duong_loai_tru_so_sanh
