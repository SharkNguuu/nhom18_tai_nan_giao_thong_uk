"""Kiem thu khau lam sach du lieu tai nan giao thong."""
from pathlib import Path

import pandas as pd
import pytest

from tai_nan_uk.lam_sach import lam_sach, thong_ke_lam_sach
from tai_nan_uk.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    ThieuCotError,
)


def _tao_bang_co_ban() -> pd.DataFrame:
    """Tao bang du lieu mau nho chi gom 7 cot bat buoc."""
    return pd.DataFrame(
        {
            "collision_index": ["2024001", "2024002"],
            "date": ["01/01/2024", "02/01/2024"],
            "time": ["08:15", "17:45"],
            "day_of_week": [2, 3],
            "collision_severity": [1, 3],
            "road_type": [6, 3],
            "vehicle_type": [9, 1],
        }
    )


@pytest.mark.parametrize(
    "df_rong",
    [
        pd.DataFrame(),
        _tao_bang_co_ban().iloc[0:0],
    ],
)
def test_lam_sach_bang_rong(df_rong: pd.DataFrame) -> None:
    """Kiem tra phat BangRongError khi bang khong co dong nao."""
    with pytest.raises(BangRongError):
        lam_sach(df_rong)


@pytest.mark.parametrize("cot_bo", ["road_type", "vehicle_type"])
def test_lam_sach_thieu_cot(cot_bo: str) -> None:
    """Kiem tra phat ThieuCotError khi thieu mot cot bat buoc."""
    df_thieu = _tao_bang_co_ban().drop(columns=[cot_bo])
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu)


@pytest.mark.parametrize("gia_tri_thieu", [None, -1])
def test_lam_sach_cot_toan_thieu(gia_tri_thieu: object) -> None:
    """Kiem tra phat CotToanThieuError khi cot bat buoc toan gia tri thieu."""
    df = _tao_bang_co_ban()
    df["road_type"] = [gia_tri_thieu, gia_tri_thieu]
    with pytest.raises(CotToanThieuError):
        lam_sach(df)


def test_lam_sach_bat_bien_dau_vao() -> None:
    """Kiem tra lam_sach khong sua df goc va goi 2 lan ra ket qua giong nhau."""
    df = pd.DataFrame(
        {
            "collision_index": ["A1", "A1", "A2"],
            "date": ["01/01/2024", "01/01/2024", "2024-02-05"],
            "time": ["08:05", "08:05", "17:30"],
            "day_of_week": [2, 2, 3],
            "collision_severity": [1, 1, 2],
            "road_type": [6, 6, 3],
            "vehicle_type": [9, 9, 33],
            "speed_limit": [30, 30, -1],
            "age_of_vehicle": [5, 5, 85],
            "generic_make_model": ["  ford  focus ", "  ford  focus ", "-1"],
        }
    )
    ban_sao_goc = df.copy(deep=True)

    sau_1 = lam_sach(df)
    sau_2 = lam_sach(df)

    pd.testing.assert_frame_equal(df, ban_sao_goc)
    pd.testing.assert_frame_equal(sau_1, sau_2)
    assert len(sau_1) == 2
    assert pd.isna(sau_1.loc[1, "speed_limit"])
    assert pd.isna(sau_1.loc[1, "age_of_vehicle"])


def test_lam_sach_chi_bay_cot_bat_buoc() -> None:
    """Kiem tra lam_sach chay tot khi bang chi co dung 7 cot bat buoc."""
    df = _tao_bang_co_ban()
    sau = lam_sach(df)

    assert len(sau) == 2
    assert list(sau["gio"]) == [8, 17]
    assert list(sau["road_type_nhan"]) == ["Single carriageway", "Dual carriageway"]
    assert list(sau["vehicle_type_nhan"]) == ["Car", "Pedal cycle"]


def test_lam_sach_khong_ghi_tep(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra lam_sach va thong_ke_lam_sach khong tao tep trong thu muc chay."""
    monkeypatch.chdir(tmp_path)
    df = _tao_bang_co_ban()

    sau = lam_sach(df)
    thong_ke_lam_sach(df, sau)

    assert list(tmp_path.iterdir()) == []
