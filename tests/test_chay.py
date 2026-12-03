import logging

import pandas as pd

import chay


def test_giai_doan_nap_ghi_csv_va_nhat_ky(tmp_path, caplog, capsys):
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
        def duong_dan(self, ten):
            return {"raw": thu_muc_raw, "tep_hop_nhat": tep_dau_ra}[ten]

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
    assert "Đã ghi 2 dòng" in caplog.text
