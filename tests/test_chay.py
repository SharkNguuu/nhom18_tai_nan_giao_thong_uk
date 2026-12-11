import importlib
import json
import logging
import platform
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import chay
from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import LoiCauHinhError, LoiDuLieuError, TepKhongTonTaiError


def _cau_hinh_thu(tep):
    class CauHinhThu:
        def duong_dan(self, ten):
            assert ten == "tom_tat"
            return tep

    return CauHinhThu()


def test_main_dung_seed_va_ghi_tom_tat_chung(tmp_path, monkeypatch):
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
    def nem_loi(cls, _):
        raise LoiCauHinhError("Không tìm thấy tệp cấu hình: khong_co.yaml")

    monkeypatch.setattr(CauHinh, "tu_tep", classmethod(nem_loi))

    assert chay.main(["--giai-doan", "nap"]) == 1

    loi = capsys.readouterr().err
    assert loi == "[loi] Không tìm thấy tệp cấu hình: khong_co.yaml\n"


def test_main_tat_ca_xoa_tom_tat_cu(tmp_path, monkeypatch):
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
    monkeypatch.setattr(chay, "CAC_BUOC", {})
    with pytest.raises(LoiCauHinhError):
        chay.chay_giai_doan("lam-sach", cau_hinh=None)


def test_cap_nhat_tom_tat_tao_moi_va_gop_khoa(tmp_path):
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
    tep = tmp_path / "tom_tat.json"
    tep.write_text("{", encoding="utf-8")
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tep), {"so_vu": 1})


def test_cap_nhat_tom_tat_khong_phai_object(tmp_path):
    tep = tmp_path / "tom_tat.json"
    tep.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tep), {"so_vu": 1})


def test_cap_nhat_tom_tat_gia_tri_numpy(tmp_path):
    with pytest.raises(LoiDuLieuError):
        chay.cap_nhat_tom_tat(_cau_hinh_thu(tmp_path / "tom_tat.json"), {"so_vu": np.int64(5)})


def test_giai_doan_nap_ghi_csv_va_nhat_ky(tmp_path, caplog, capsys, monkeypatch):
    thu_muc_raw = tmp_path / "raw"
    thu_muc_raw.mkdir()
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
    tep_dau_ra = tmp_path / "data" / "interim" / "hop_nhat.csv"

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"raw": thu_muc_raw, "tep_hop_nhat": tep_dau_ra}[ten]

        def mo_ta_nguon(self):
            return [{"ten": "Tệp mẫu", "loai": "csv", "duong_dan": "data/raw/mau.csv"}]

    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    caplog.set_level(logging.INFO)
    chay.giai_doan_nap(CauHinhThu())

    noi_dung_csv = pd.read_csv(tep_dau_ra, dtype={"collision_index": str})
    assert noi_dung_csv["collision_index"].tolist() == ["001", "002"]
    assert "Unnamed: 0" not in noi_dung_csv.columns
    assert "[xong] nap\n" == capsys.readouterr().out
    assert "collisions=2 dòng" in caplog.text
    assert "vehicles=2 dòng" in caplog.text
    assert "kết quả=2 dòng" in caplog.text
    assert "'chi_co_o_collisions': 1" in caplog.text
    assert "'chi_co_o_vehicles': 1" in caplog.text
    assert "Giai đoạn nap: ra 2 dòng, ghi vào data/interim/hop_nhat.csv" in caplog.text
    assert str(tmp_path) not in caplog.text
    assert cac_phan == [
        {
            "so_dong_tho": 2,
            "nguon_du_lieu": [
                {"ten": "Tệp mẫu", "loai": "csv", "duong_dan": "data/raw/mau.csv"}
            ],
        }
    ]


def test_duong_dan_tuong_doi_trong_kho(tmp_path):
    cau_hinh = SimpleNamespace(thu_muc_goc=tmp_path)

    ket_qua = chay.duong_dan_tuong_doi(cau_hinh, tmp_path / "ket_qua" / "hinh")

    assert ket_qua == "ket_qua/hinh"


def test_duong_dan_tuong_doi_ngoai_kho_chi_lay_ten(tmp_path):
    cau_hinh = SimpleNamespace(thu_muc_goc=tmp_path / "kho")

    ket_qua = chay.duong_dan_tuong_doi(cau_hinh, tmp_path / "noi_khac" / "bang.csv")

    assert ket_qua == "bang.csv"


def test_doc_bang_trung_gian_giu_collision_index_dang_chuoi(tmp_path):
    tep = tmp_path / "bang.csv"
    tep.write_text("collision_index,gia_tri\n001,5\n002,7\n", encoding="utf-8")

    bang = chay.doc_bang_trung_gian(tep)

    assert bang["collision_index"].tolist() == ["001", "002"]
    assert bang["gia_tri"].tolist() == [5, 7]


def test_doc_bang_trung_gian_thieu_tep(tmp_path):
    with pytest.raises(TepKhongTonTaiError):
        chay.doc_bang_trung_gian(tmp_path / "khong_co.csv")


def test_giai_doan_lam_sach_ghi_tep_sach_va_tom_tat(tmp_path, caplog, capsys, monkeypatch):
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

    def lam_sach_gia(bang):
        bang_nhan_duoc.append(bang)
        return bang.assign(nhom_phuong_tien=["Ô tô", "Mô tô"])

    mod_lam_sach = importlib.import_module("tai_nan_uk.lam_sach")
    monkeypatch.setattr(mod_lam_sach, "lam_sach", lam_sach_gia)
    monkeypatch.setattr(mod_lam_sach, "thong_ke_lam_sach", lambda truoc, sau: thong_ke)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"tep_hop_nhat": tep_hop_nhat, "tep_sach": tep_sach}[ten]

    caplog.set_level(logging.INFO)
    chay.giai_doan_lam_sach(CauHinhThu())

    assert "vào 2 dòng, ra 2 dòng, loại 0 dòng" in caplog.text
    assert "ghi vào processed/sach.csv" in caplog.text
    assert str(tmp_path) not in caplog.text
    assert bang_nhan_duoc[0]["collision_index"].tolist() == ["001", "002"]
    sach = pd.read_csv(tep_sach, dtype={"collision_index": str})
    assert sach["collision_index"].tolist() == ["001", "002"]
    assert sach["nhom_phuong_tien"].tolist() == ["Ô tô", "Mô tô"]
    assert "[xong] lam-sach\n" == capsys.readouterr().out
    assert cac_phan == [{"so_dong_sach": 2, "thong_ke_lam_sach": thong_ke}]


def test_giai_doan_lam_sach_thieu_bang_hop_nhat(tmp_path):
    class CauHinhThu:
        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_lam_sach(CauHinhThu())


def test_giai_doan_bieu_do_goi_ve_bieu_do_va_ghi_tom_tat(tmp_path, capsys, monkeypatch):
    tep_sach = tmp_path / "processed" / "sach.csv"
    tep_sach.parent.mkdir()
    tep_sach.write_text("collision_index,road_type\n001,1\n002,2\n", encoding="utf-8")
    thu_muc_hinh = tmp_path / "ket_qua" / "hinh"
    da_goi = []

    def ve_bieu_do_gia(bang, thu_muc_ra):
        da_goi.append((bang, thu_muc_ra))
        return [thu_muc_ra / "a.png", thu_muc_ra / "b.png"]

    monkeypatch.setattr("tai_nan_uk.bieu_do.ve_bieu_do", ve_bieu_do_gia)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"tep_sach": tep_sach, "hinh": thu_muc_hinh}[ten]

    chay.giai_doan_bieu_do(CauHinhThu())

    bang, thu_muc_ra = da_goi[0]
    assert bang["collision_index"].tolist() == ["001", "002"]
    assert thu_muc_ra == thu_muc_hinh
    assert "[xong] bieu-do\n" == capsys.readouterr().out
    assert cac_phan == [{"hinh": ["ket_qua/hinh/a.png", "ket_qua/hinh/b.png"]}]


def test_giai_doan_bieu_do_thieu_bang_sach(tmp_path):
    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_bieu_do(CauHinhThu())


def test_giai_doan_phan_tich_ghi_bang_va_tom_tat(tmp_path, capsys, monkeypatch):
    tep_sach = tmp_path / "processed" / "sach.csv"
    tep_sach.parent.mkdir()
    tep_sach.write_text("collision_index,road_type\n001,1\n002,2\n", encoding="utf-8")
    thu_muc_bang = tmp_path / "ket_qua" / "bang"
    da_goi = []

    def tong_hop_gia(bang, theo):
        da_goi.append((bang, theo))
        return pd.DataFrame({"nhom": ["a"], "so_vu": [2]})

    ket_qua = {"khung_thu_gio_cao_diem": "day_of_week=6, 15:00-16:00"}
    monkeypatch.setattr("tai_nan_uk.phan_tich.tong_hop", tong_hop_gia)
    monkeypatch.setattr("tai_nan_uk.phan_tich.tra_loi_cau_hoi", lambda bang: ket_qua)
    cac_phan = []
    monkeypatch.setattr(chay, "cap_nhat_tom_tat", lambda _, phan: cac_phan.append(phan))

    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return {"tep_sach": tep_sach, "bang": thu_muc_bang}[ten]

    chay.giai_doan_phan_tich(CauHinhThu())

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
    class CauHinhThu:
        thu_muc_goc = tmp_path

        def duong_dan(self, ten):
            return tmp_path / "khong_co.csv"

    with pytest.raises(TepKhongTonTaiError):
        chay.giai_doan_phan_tich(CauHinhThu())