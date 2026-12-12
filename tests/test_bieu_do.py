"""Kiểm thử BoVeBieuDo và ve_bieu_do."""
import pandas as pd
import pytest
from matplotlib.figure import Figure

from tai_nan_uk.bieu_do import BoVeBieuDo, ve_bieu_do
from tai_nan_uk.cau_hinh import CauHinh
from tai_nan_uk.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    LoiCauHinhError,
    ThieuCotError,
)


def _du_lieu_cau_hinh():
    """Tạo từ điển cấu hình mẫu mới, để mỗi test tự chỉnh sửa theo ý."""
    return {
        "seed": 42,
        "duong_dan": {"hinh": "ket_qua/hinh"},
        "nguon": {},
        "khoa_ghep": "collision_index",
        "cot_bat_buoc": {},
        "nguong": {
            "ma_khong_xac_dinh": [-1],
            "ma_loai_duong_loai_tru_so_sanh": [9],
            "nghiem_trong": [1, 2],
        },
        "phan_tich": {
            "ten_thu": {
                1: "Chủ nhật",
                2: "Thứ Hai",
                3: "Thứ Ba",
                4: "Thứ Tư",
                5: "Thứ Năm",
                6: "Thứ Sáu",
                7: "Thứ Bảy",
            },
            "nhan_khong_xac_dinh": "Không xác định",
            "ma_cuoi_tuan": [7, 1],
            "dpi_hinh": 150,
            "nhan_loai_duong": {
                1: "Vòng xuyến",
                2: "Đường một chiều",
                3: "Đường đôi (có dải phân cách)",
                6: "Đường đơn hai chiều",
                7: "Đường nhánh (ra/vào)",
                9: "Không xác định",
                12: "Đường một chiều / đường nhánh",
            },
        },
    }


@pytest.fixture
def cau_hinh(tmp_path):
    """Cấu hình mẫu đầy đủ khoá, dùng chung cho các test."""
    return CauHinh(_du_lieu_cau_hinh(), thu_muc_goc=tmp_path)


@pytest.fixture
def bang_mau():
    """Bảng cấp phương tiện: vụ A có 3 xe, vụ B có 1 xe, vụ C có 2 xe."""
    return pd.DataFrame(
        {
            "collision_index": ["A", "A", "A", "B", "C", "C"],
            "time": ["00:30", "00:30", "00:30", "08:10", "17:45", "17:45"],
            "day_of_week": [2, 2, 2, 1, 6, 6],
            "road_type": [6, 6, 6, 3, 6, 6],
            "collision_severity": [1, 1, 1, 3, 2, 2],
            "nhom_phuong_tien": ["Ô tô", "Ô tô", "Mô tô", "Ô tô", "Xe đạp", "Ô tô"],
        }
    )


def test_luu_hinh_tao_thu_muc_va_tep_png(cau_hinh, tmp_path):
    """Lưu hình tạo thư mục đầu ra và tệp PNG đúng tên."""
    hinh = Figure()
    hinh.subplots().plot([1, 2, 3])
    duong_dan = BoVeBieuDo(cau_hinh).luu_hinh(hinh, tmp_path / "moi" / "hinh", "thu")
    assert duong_dan.name == "thu.png"
    assert duong_dan.is_file()


def test_doi_nhan_giu_nhan_chu_va_ma_la():
    """Đổi nhãn giữ nguyên nhãn chữ và mã không có trong từ điển."""
    cot = pd.Series([6, "Roundabout", 99])
    ket_qua = BoVeBieuDo._doi_nhan(cot, {6: "Đường đơn"})
    assert ket_qua.tolist() == ["Đường đơn", "Roundabout", "99"]


def test_ve_heatmap_thu_gio_dem_moi_vu_mot_lan(cau_hinh, bang_mau):
    """Heatmap đếm mỗi vụ một lần dù vụ có nhiều phương tiện."""
    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang_mau)
    ma_tran = hinh.axes[0].images[0].get_array()
    assert ma_tran.shape == (7, 24)
    assert int(ma_tran.sum()) == 3
    assert int(ma_tran[1, 0]) == 1
    assert int(ma_tran[0, 8]) == 1
    assert int(ma_tran[5, 17]) == 1


def test_ve_heatmap_thu_gio_hang_dau_la_chu_nhat(tmp_path, bang_mau):
    """Nhãn heatmap theo mã thứ, kể cả khi ten_thu khai báo theo thứ tự khác."""
    du_lieu = _du_lieu_cau_hinh()
    ten_thu = du_lieu["phan_tich"]["ten_thu"]
    du_lieu["phan_tich"]["ten_thu"] = dict(reversed(list(ten_thu.items())))
    cau_hinh = CauHinh(du_lieu, thu_muc_goc=tmp_path)

    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang_mau)

    nhan = [tick.get_text() for tick in hinh.axes[0].get_yticklabels()]
    assert nhan[0] == "Chủ nhật"
    assert nhan[6] == "Thứ Bảy"


def test_ve_heatmap_thu_gio_thieu_collision_index(cau_hinh, bang_mau):
    """Thiếu cột collision_index thì heatmap báo ThieuCotError."""
    bang = bang_mau.drop(columns=["collision_index"])
    with pytest.raises(ThieuCotError):
        BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang)


def test_ve_ty_le_nghiem_trong_theo_loai_duong_tinh_theo_vu(cau_hinh, bang_mau):
    """Tỷ lệ nghiêm trọng theo loại đường tính theo vụ, không theo xe."""
    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang_mau)
    do_rong = [thanh.get_width() for thanh in hinh.axes[0].patches]
    assert do_rong == pytest.approx([0.0, 100.0])


def test_ve_ty_le_nghiem_trong_theo_loai_duong_bo_ma_loai_tru(cau_hinh, bang_mau):
    """Mã loại đường trong cấu hình bị loại khỏi biểu đồ loại đường."""
    them = pd.DataFrame(
        {
            "collision_index": ["D"],
            "time": ["10:00"],
            "day_of_week": [3],
            "road_type": [9],
            "collision_severity": [1],
            "nhom_phuong_tien": ["Ô tô"],
        }
    )
    bang = pd.concat([bang_mau, them], ignore_index=True)

    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang)

    nhan = [tick.get_text() for tick in hinh.axes[0].get_yticklabels()]

    assert not any("Không xác định" in ten for ten in nhan)
    assert len(hinh.axes[0].patches) == 2


def test_ve_ty_le_nghiem_trong_theo_nhom_phuong_tien_tinh_theo_vu(cau_hinh, bang_mau):
    """Tỷ lệ theo nhóm phương tiện đếm mỗi cặp (vụ, nhóm) một lần."""
    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang_mau)
    do_rong = [thanh.get_width() for thanh in hinh.axes[0].patches]
    assert do_rong == pytest.approx([200 / 3, 100.0, 100.0])


def test_ve_ty_le_nghiem_trong_theo_nhom_phuong_tien_bo_khong_xac_dinh(tmp_path, bang_mau):
    """Nhóm phương tiện bị loại theo nhan_khong_xac_dinh trong cấu hình."""
    du_lieu = _du_lieu_cau_hinh()
    du_lieu["phan_tich"]["nhan_khong_xac_dinh"] = "Chưa rõ"
    cau_hinh = CauHinh(du_lieu, thu_muc_goc=tmp_path)
    them = pd.DataFrame(
        {
            "collision_index": ["D"],
            "time": ["10:00"],
            "day_of_week": [3],
            "road_type": [6],
            "collision_severity": [1],
            "nhom_phuong_tien": ["Chưa rõ"],
        }
    )
    bang = pd.concat([bang_mau, them], ignore_index=True)

    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang)

    assert len(hinh.axes[0].patches) == 3


def test_ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan_tinh_phan_tram(cau_hinh, bang_mau):
    """Phân bố giờ tính theo phần trăm trong từng nhóm ngày."""
    hinh = BoVeBieuDo(cau_hinh).ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan(bang_mau)
    lam_viec, cuoi_tuan = hinh.axes[0].lines
    assert lam_viec.get_ydata()[0] == pytest.approx(50.0)
    assert lam_viec.get_ydata()[17] == pytest.approx(50.0)
    assert cuoi_tuan.get_ydata()[8] == pytest.approx(100.0)


@pytest.mark.parametrize(
    ("khoi", "khoa"),
    [
        ("nguong", "ma_khong_xac_dinh"),
        ("nguong", "nghiem_trong"),
        ("nguong", "ma_loai_duong_loai_tru_so_sanh"),
        ("phan_tich", "ten_thu"),
        ("phan_tich", "nhan_khong_xac_dinh"),
        ("phan_tich", "ma_cuoi_tuan"),
        ("phan_tich", "nhan_loai_duong"),
        ("phan_tich", "dpi_hinh"),
    ],
)
def test_khoi_tao_thieu_khoa_cau_hinh_bao_loi(tmp_path, khoi, khoa):
    """Cấu hình thiếu khoá bắt buộc thì báo LoiCauHinhError."""
    du_lieu = _du_lieu_cau_hinh()
    del du_lieu[khoi][khoa]
    with pytest.raises(LoiCauHinhError):
        BoVeBieuDo(CauHinh(du_lieu, thu_muc_goc=tmp_path))


def test_khoi_tao_ten_thu_thieu_ma_bao_loi(tmp_path):
    """ten_thu thiếu một mã thứ thì báo LoiCauHinhError."""
    du_lieu = _du_lieu_cau_hinh()
    del du_lieu["phan_tich"]["ten_thu"][7]
    with pytest.raises(LoiCauHinhError):
        BoVeBieuDo(CauHinh(du_lieu, thu_muc_goc=tmp_path))


def test_ve_bieu_do_tao_du_tep_png(bang_mau, tmp_path):
    """ve_bieu_do tạo đủ 4 tệp PNG trong thư mục đầu ra."""
    cac_tep = ve_bieu_do(bang_mau, tmp_path)
    assert len(cac_tep) == 4
    assert all(tep.suffix == ".png" and tep.is_file() for tep in cac_tep)
    assert all(tep.parent == tmp_path for tep in cac_tep)


def test_ve_bieu_do_bang_rong(bang_mau, tmp_path):
    """Bảng rỗng thì ve_bieu_do báo BangRongError."""
    with pytest.raises(BangRongError):
        ve_bieu_do(bang_mau.iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot(bang_mau, tmp_path):
    """Bảng thiếu cột nhom_phuong_tien thì báo ThieuCotError."""
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns=["nhom_phuong_tien"]), tmp_path)


def test_ve_bieu_do_cot_toan_thieu(bang_mau, tmp_path):
    """Cột road_type toàn mã -1 thì báo CotToanThieuError."""
    with pytest.raises(CotToanThieuError):
        ve_bieu_do(bang_mau.assign(road_type=-1), tmp_path)


def test_ve_bieu_do_bat_bien_dau_vao(bang_mau, tmp_path):
    """ve_bieu_do không sửa bảng đầu vào và cho kết quả lặp lại được."""
    ban_sao = bang_mau.copy()
    lan_1 = ve_bieu_do(bang_mau, tmp_path / "lan1")
    lan_2 = ve_bieu_do(bang_mau, tmp_path / "lan2")
    pd.testing.assert_frame_equal(bang_mau, ban_sao)
    assert [tep.name for tep in lan_1] == [tep.name for tep in lan_2]


def test_ve_ty_le_nghiem_trong_bo_ma_khong_xac_dinh(cau_hinh, bang_mau):
    """Nhóm phương tiện và loại đường không xác định đều bị loại khỏi hình."""
    them = pd.DataFrame(
        {
            "collision_index": ["D", "E"],
            "time": ["10:00", "11:00"],
            "day_of_week": [3, 4],
            "road_type": [6, -1],
            "collision_severity": [3, 3],
            "nhom_phuong_tien": ["Không xác định", "Ô tô"],
        }
    )
    bang = pd.concat([bang_mau, them], ignore_index=True)
    bo_ve = BoVeBieuDo(cau_hinh)
    hinh_xe = bo_ve.ve_ty_le_nghiem_trong_theo_nhom_phuong_tien(bang)
    assert len(hinh_xe.axes[0].patches) == 3
    hinh_duong = bo_ve.ve_ty_le_nghiem_trong_theo_loai_duong(bang)
    assert len(hinh_duong.axes[0].patches) == 2


def test_ve_heatmap_thu_gio_tieu_de_co_nam(cau_hinh, bang_mau):
    """Bảng có cột date năm 2024 thì tiêu đề hình chứa (2024)."""
    bang = bang_mau.assign(date="05/01/2024")
    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang)
    assert "(2024)" in hinh.axes[0].get_title()


def test_ve_heatmap_thu_gio_tieu_de_khong_co_nam(cau_hinh, bang_mau):
    """Bảng không có cột date thì tiêu đề hình không có năm."""
    hinh = BoVeBieuDo(cau_hinh).ve_heatmap_thu_gio(bang_mau)
    assert "(" not in hinh.axes[0].get_title()


def test_nhan_nam_nhieu_nam_va_ngay_khong_doc_duoc():
    """Nhiều năm thì ghi khoảng năm; không đọc được ngày nào thì trả chuỗi rỗng."""
    nhieu_nam = pd.DataFrame({"date": ["31/12/2023", "01/01/2024"]})
    assert BoVeBieuDo._nhan_nam(nhieu_nam) == " (2023–2024)"
    hong = pd.DataFrame({"date": ["khong phai ngay", None]})
    assert BoVeBieuDo._nhan_nam(hong) == ""


def test_ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan_chu_giai_theo_ten_thu(cau_hinh, bang_mau):
    """Chú giải ghi tên thứ lấy từ ten_thu và ma_cuoi_tuan trong cấu hình."""
    hinh = BoVeBieuDo(cau_hinh).ve_phan_bo_gio_ngay_lam_viec_cuoi_tuan(bang_mau)
    nhan = [chu.get_text() for chu in hinh.axes[0].get_legend().get_texts()]
    assert nhan == [
        "Ngày làm việc (Thứ Hai đến Thứ Sáu)",
        "Cuối tuần (Thứ Bảy, Chủ nhật)",
    ]


def test_ve_ty_le_nghiem_trong_theo_loai_duong_nhan_lay_tu_cau_hinh(tmp_path, bang_mau):
    """Nhãn loại đường trên trục lấy từ nhan_loai_duong trong cấu hình."""
    du_lieu = _du_lieu_cau_hinh()
    du_lieu["phan_tich"]["nhan_loai_duong"][6] = "Đường hai chiều"
    cau_hinh = CauHinh(du_lieu, thu_muc_goc=tmp_path)

    hinh = BoVeBieuDo(cau_hinh).ve_ty_le_nghiem_trong_theo_loai_duong(bang_mau)

    nhan = [tick.get_text() for tick in hinh.axes[0].get_yticklabels()]
    assert any(ten.startswith("Đường hai chiều (n=") for ten in nhan)


def test_luu_hinh_dung_dpi_trong_cau_hinh(tmp_path):
    """luu_hinh truyền dpi_hinh của cấu hình cho savefig."""

    class HinhGia:
        """Hình giả, chỉ ghi lại tham số được truyền cho savefig."""

        def savefig(self, duong_dan, **tham_so):
            self.tham_so = tham_so

    du_lieu = _du_lieu_cau_hinh()
    du_lieu["phan_tich"]["dpi_hinh"] = 200
    hinh = HinhGia()

    BoVeBieuDo(CauHinh(du_lieu, thu_muc_goc=tmp_path)).luu_hinh(hinh, tmp_path, "thu")

    assert hinh.tham_so["dpi"] == 200


@pytest.mark.parametrize(
    ("khoa", "gia_tri"),
    [
        ("dpi_hinh", 100),
        ("dpi_hinh", "150"),
        ("ma_cuoi_tuan", [0, 8]),
        ("ma_cuoi_tuan", []),
    ],
)
def test_khoi_tao_gia_tri_cau_hinh_sai_bao_loi(tmp_path, khoa, gia_tri):
    """dpi_hinh dưới 150 hoặc ma_cuoi_tuan sai miền giá trị thì báo LoiCauHinhError."""
    du_lieu = _du_lieu_cau_hinh()
    du_lieu["phan_tich"][khoa] = gia_tri
    with pytest.raises(LoiCauHinhError):
        BoVeBieuDo(CauHinh(du_lieu, thu_muc_goc=tmp_path))
