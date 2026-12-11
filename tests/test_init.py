"""Kiểm thử giao diện công khai của gói tai_nan_uk."""
import inspect

import tai_nan_uk

HAM_CONG_KHAI = {
    "nap_du_lieu": ["duong_dan"],
    "lam_sach": ["df"],
    "tong_hop": ["df", "theo"],
    "tra_loi_cau_hoi": ["df"],
    "ve_bieu_do": ["df", "thu_muc_ra"],
}


def test_all_dung_sau_ham_cong_khai():
    """__all__ xuất đúng sáu hàm công khai của mục 5.2."""
    assert sorted(tai_nan_uk.__all__) == sorted([*HAM_CONG_KHAI, "thong_ke_lam_sach"])


def test_moi_ham_goi_duoc_va_dung_ten_tham_so():
    """Mỗi hàm công khai gọi được và có đúng tên, thứ tự tham số."""
    for ten, tham_so in HAM_CONG_KHAI.items():
        ham = getattr(tai_nan_uk, ten)
        assert callable(ham)
        assert list(inspect.signature(ham).parameters) == tham_so


def test_thong_ke_lam_sach_nhan_hai_bang():
    """thong_ke_lam_sach nhận đúng hai tham số truoc và sau."""
    assert len(inspect.signature(tai_nan_uk.thong_ke_lam_sach).parameters) == 2
