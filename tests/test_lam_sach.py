"""Kiem thu khau lam sach du lieu tai nan giao thong."""
from pathlib import Path

import pandas as pd
import pytest

from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lam_sach import BoLamSach, lam_sach, thong_ke_lam_sach
from tai_nan_uk.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    LoiCauHinhError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"
_KHOA_QUY_TAC_DANH_MUC = (
    "nhom_phuong_tien",
    "nhom_phuong_tien_khac",
    "cot_ma_nguyen_bat_buoc",
    "cot_toa_do",
)


def _quy_tac_danh_muc() -> dict:
    """Lay bon khoa quy tac danh muc tu cau_hinh.yaml cua du an cho cau hinh test.

    Tham so:
        Khong co.

    Tra ve:
        Tu dien gom nhom_phuong_tien, nhom_phuong_tien_khac,
        cot_ma_nguyen_bat_buoc va cot_toa_do.

    Ngoai le:
        Khong phat sinh.
    """
    nguong = CauHinh.tu_tep().nguong
    return {khoa: nguong[khoa] for khoa in _KHOA_QUY_TAC_DANH_MUC}


def _cau_hinh_mau(tmp_path: Path, quy_tac: dict) -> CauHinh:
    """Tao CauHinh nho voi nguong mac dinh va quy tac danh muc truyen vao.

    Tham so:
        tmp_path: thu muc tam lam thu muc goc cua cau hinh.
        quy_tac: tu dien bon khoa quy tac danh muc, co the da chinh sua.

    Tra ve:
        Doi tuong CauHinh dung cho BoLamSach trong test.

    Ngoai le:
        Khong phat sinh.
    """
    return CauHinh(
        {
            "seed": 42,
            "duong_dan": {"tam": "tam"},
            "nguon": {
                "collisions": {"thu_muc": "tam", "mau_tep": "*.csv"},
                "vehicles": {"thu_muc": "tam", "mau_tep": "*.csv"},
            },
            "khoa_ghep": "collision_index",
            "cot_bat_buoc": {
                "collisions": [
                    "collision_index",
                    "date",
                    "time",
                    "day_of_week",
                    "collision_severity",
                    "road_type",
                ],
                "vehicles": ["collision_index", "vehicle_type"],
            },
            "nguong": {
                "toc_do_toi_thieu": 0,
                "tuoi_lai_toi_thieu": 0,
                "tuoi_xe_toi_thieu": 0,
                "tuoi_xe_toi_da": 80,
                "ma_khong_xac_dinh": [-1],
                "nghiem_trong": [1, 2],
                **quy_tac,
            },
        },
        thu_muc_goc=tmp_path,
    )


def _tao_bang_co_ban() -> pd.DataFrame:
    """Tao bang du lieu mau nho chi gom 7 cot bat buoc.

    Tham so:
        Khong co.

    Tra ve:
        Bang DataFrame 2 dong chua du 7 cot bat buoc hop le.

    Ngoai le:
        Khong phat sinh.
    """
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


def test_lam_sach_khong_lam_mat_vu() -> None:
    """Kiem tra dong co vehicle_type=-1 van duoc giu, khong mat vu tai nan nao."""
    truoc = pd.DataFrame(
        {
            "collision_index": ["V1", "V1", "V2", "V3"],
            "date": ["01/01/2024", "01/01/2024", "02/01/2024", "03/01/2024"],
            "time": ["08:00", "08:00", "12:30", "18:45"],
            "day_of_week": [2, 2, 3, 4],
            "collision_severity": [2, 2, 3, 1],
            "road_type": [6, 6, 6, 3],
            "vehicle_type": [9, -1, -1, 1],
        }
    )

    sau = lam_sach(truoc)

    assert len(sau) == len(truoc)
    assert sau["collision_index"].nunique() == truoc["collision_index"].nunique()
    assert set(sau["collision_index"]) == {"V1", "V2", "V3"}
    assert sau["vehicle_type"].dtype == "int64"
    assert int((sau["vehicle_type"] == -1).sum()) == 2
    assert list(sau.loc[sau["vehicle_type"] == -1, "nhom_phuong_tien"]) == [
        "Không xác định",
        "Không xác định",
    ]


def test_lam_sach_nhom_phuong_tien() -> None:
    """Kiem tra gop dung du 8 nhom phuong tien va ma la roi ve Khac."""
    df = pd.DataFrame(
        {
            "collision_index": [f"K{i}" for i in range(1, 11)],
            "date": ["01/01/2024"] * 10,
            "time": ["09:00"] * 10,
            "day_of_week": [2] * 10,
            "collision_severity": [3] * 10,
            "road_type": [6] * 10,
            "vehicle_type": [1, 3, 9, 11, 19, 33, 90, 99, -1, 999],
        }
    )

    sau = lam_sach(df)

    assert list(sau["nhom_phuong_tien"]) == [
        "Xe đạp",
        "Mô tô",
        "Ô tô",
        "Xe buýt/khách",
        "Xe tải/van",
        "Xe điện cá nhân",
        "Khác",
        "Không xác định",
        "Không xác định",
        "Khác",
    ]


def test_thong_ke_lam_sach_khop_tinh_tay() -> None:
    """Kiem thu bat bien: thong_ke_lam_sach khop dap so tinh tay tren tep mau."""
    truoc = pd.read_csv(
        THU_MUC_MAU / "mau_lam_sach.csv",
        dtype={"collision_index": str},
    )
    sau = lam_sach(truoc)
    ket_qua = thong_ke_lam_sach(truoc, sau)

    assert len(sau) == 4
    assert ket_qua == {
        "gia_tri_thieu": 5,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 17,
    }
    assert all(type(gia_tri) is int for gia_tri in ket_qua.values())

    # Chung minh thong_ke_lam_sach doi chieu that voi bang `sau`
    ket_qua_chua_sach = thong_ke_lam_sach(truoc, truoc)
    assert ket_qua_chua_sach["ban_ghi_trung"] == 0
    assert ket_qua_chua_sach["kieu_sai"] == 0
    assert ket_qua_chua_sach["danh_muc_chuan_hoa"] == 0


def test_thong_ke_phan_biet_ma_thieu_va_ngoai_nguong() -> None:
    """Kiem tra -1 o cot kiem nguong dem vao gia_tri_thieu, con gia tri am khac vao kieu_sai."""
    truoc = _tao_bang_co_ban()
    truoc["speed_limit"] = [-1, -20]
    truoc["age_of_driver"] = [-1, 30]
    truoc["age_of_vehicle"] = [-1, 85]

    sau = lam_sach(truoc)
    ket_qua = thong_ke_lam_sach(truoc, sau)

    assert pd.isna(sau.loc[0, "speed_limit"])
    assert pd.isna(sau.loc[1, "speed_limit"])
    assert pd.isna(sau.loc[0, "age_of_driver"])
    assert pd.isna(sau.loc[0, "age_of_vehicle"])
    assert pd.isna(sau.loc[1, "age_of_vehicle"])
    assert ket_qua["gia_tri_thieu"] == 3
    assert ket_qua["kieu_sai"] == 2


def test_thong_ke_lam_sach_ca_bien() -> None:
    """Kiem tra thong_ke_lam_sach phat dung ngoai le khi truoc rong hoac sau thieu cot."""
    truoc = _tao_bang_co_ban()
    sau = lam_sach(truoc)

    with pytest.raises(BangRongError):
        thong_ke_lam_sach(truoc.iloc[0:0], sau)

    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(truoc, sau.drop(columns=["road_type"]))


def test_lam_sach_chi_bay_cot_bat_buoc() -> None:
    """Kiem tra lam_sach chay tot khi bang chi co dung 7 cot bat buoc."""
    df = _tao_bang_co_ban()
    sau = lam_sach(df)

    assert len(sau) == 2
    assert list(sau["gio"]) == [8, 17]
    assert list(sau["road_type_nhan"]) == ["Single carriageway", "Dual carriageway"]
    assert list(sau["vehicle_type_nhan"]) == ["Car", "Pedal cycle"]
    assert list(sau["nhom_phuong_tien"]) == ["Ô tô", "Xe đạp"]


def test_lam_sach_khong_ghi_tep(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra lam_sach va thong_ke_lam_sach khong tao tep trong thu muc chay."""
    monkeypatch.chdir(tmp_path)
    df = _tao_bang_co_ban()

    sau = lam_sach(df)
    thong_ke_lam_sach(df, sau)

    assert list(tmp_path.iterdir()) == []


def test_bo_lam_sach_len_va_repr() -> None:
    """Kiem tra hai phuong thuc dac biet __len__ va __repr__ cua BoLamSach."""
    bo_lam_sach = BoLamSach(CauHinh.tu_tep())
    df = _tao_bang_co_ban()
    sau = bo_lam_sach.lam_sach(df)

    assert len(bo_lam_sach) == len(sau)
    assert "BoLamSach" in repr(bo_lam_sach)
    assert "so_dong_sach=2" in repr(bo_lam_sach)


def test_lam_sach_doi_nguong_tu_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra BoLamSach doc nguong tu CauHinh thay vi viet cung 0 va 80."""
    cau_hinh_tuy_bien = CauHinh(
        {
            "seed": 42,
            "duong_dan": {"tam": "tam"},
            "nguon": {
                "collisions": {"thu_muc": "tam", "mau_tep": "*.csv"},
                "vehicles": {"thu_muc": "tam", "mau_tep": "*.csv"},
            },
            "khoa_ghep": "collision_index",
            "cot_bat_buoc": {
                "collisions": [
                    "collision_index",
                    "date",
                    "time",
                    "day_of_week",
                    "collision_severity",
                    "road_type",
                ],
                "vehicles": ["collision_index", "vehicle_type"],
            },
            "nguong": {
                "toc_do_toi_thieu": 20,
                "tuoi_lai_toi_thieu": 18,
                "tuoi_xe_toi_thieu": 0,
                "tuoi_xe_toi_da": 10,
                "ma_khong_xac_dinh": [-1],
                "nghiem_trong": [1, 2],
                **_quy_tac_danh_muc(),
            },
        },
        thu_muc_goc=tmp_path,
    )
    df = _tao_bang_co_ban()
    df["speed_limit"] = [10, 30]
    df["age_of_driver"] = [16, 25]
    df["age_of_vehicle"] = [15, 5]

    bo = BoLamSach(cau_hinh_tuy_bien)
    sau = bo.lam_sach(df)

    assert pd.isna(sau.loc[0, "speed_limit"])
    assert sau.loc[1, "speed_limit"] == 30
    assert pd.isna(sau.loc[0, "age_of_driver"])
    assert sau.loc[1, "age_of_driver"] == 25
    assert pd.isna(sau.loc[0, "age_of_vehicle"])
    assert sau.loc[1, "age_of_vehicle"] == 5


@pytest.mark.parametrize(
    "khoa_bo", ["tuoi_xe_toi_da", "ma_khong_xac_dinh", "nhom_phuong_tien", "cot_toa_do"]
)
def test_bo_lam_sach_thieu_khoa_nguong(
    tmp_path: Path, khoa_bo: str
) -> None:
    """Kiem tra BoLamSach phat LoiCauHinhError khi thieu khoa nguong trong cau hinh."""
    nguong = {
        "toc_do_toi_thieu": 0,
        "tuoi_lai_toi_thieu": 0,
        "tuoi_xe_toi_thieu": 0,
        "tuoi_xe_toi_da": 80,
        "ma_khong_xac_dinh": [-1],
        "nghiem_trong": [1, 2],
        **_quy_tac_danh_muc(),
    }
    del nguong[khoa_bo]
    cau_hinh_thieu = CauHinh(
        {
            "seed": 42,
            "duong_dan": {"tam": "tam"},
            "nguon": {
                "collisions": {"thu_muc": "tam", "mau_tep": "*.csv"},
                "vehicles": {"thu_muc": "tam", "mau_tep": "*.csv"},
            },
            "khoa_ghep": "collision_index",
            "cot_bat_buoc": {
                "collisions": [
                    "collision_index",
                    "date",
                    "time",
                    "day_of_week",
                    "collision_severity",
                    "road_type",
                ],
                "vehicles": ["collision_index", "vehicle_type"],
            },
            "nguong": nguong,
        },
        thu_muc_goc=tmp_path,
    )
    with pytest.raises(LoiCauHinhError):
        BoLamSach(cau_hinh_thieu)


def test_lam_sach_nhom_phuong_tien_doc_tu_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra nhom phuong tien va nhom cho ma la deu doc tu cau hinh."""
    quy_tac = _quy_tac_danh_muc()
    del quy_tac["nhom_phuong_tien"]["Xe điện cá nhân"]
    quy_tac["nhom_phuong_tien"]["Mô tô"].append(33)
    quy_tac["nhom_phuong_tien_khac"] = "Nhóm khác"
    df = _tao_bang_co_ban()
    df["vehicle_type"] = [33, 999]

    sau = BoLamSach(_cau_hinh_mau(tmp_path, quy_tac)).lam_sach(df)

    assert list(sau["nhom_phuong_tien"]) == ["Mô tô", "Nhóm khác"]


def test_bo_lam_sach_ma_xe_o_hai_nhom_bao_loi(tmp_path: Path) -> None:
    """Kiem tra phat LoiCauHinhError khi mot ma vehicle_type nam o hai nhom."""
    quy_tac = _quy_tac_danh_muc()
    quy_tac["nhom_phuong_tien"]["Mô tô"].append(9)

    with pytest.raises(LoiCauHinhError, match="hai nhom"):
        BoLamSach(_cau_hinh_mau(tmp_path, quy_tac))


@pytest.mark.parametrize(
    ("khoa", "gia_tri"),
    [
        ("nhom_phuong_tien", ["Xe đạp", "Mô tô"]),
        ("nhom_phuong_tien", {"Ô tô": 9}),
        ("cot_toa_do", "longitude"),
    ],
)
def test_bo_lam_sach_quy_tac_danh_muc_sai_kieu_bao_loi(
    tmp_path: Path, khoa: str, gia_tri: object
) -> None:
    """Kiem tra phat LoiCauHinhError khi quy tac danh muc sai kieu."""
    quy_tac = _quy_tac_danh_muc()
    quy_tac[khoa] = gia_tri

    with pytest.raises(LoiCauHinhError):
        BoLamSach(_cau_hinh_mau(tmp_path, quy_tac))
