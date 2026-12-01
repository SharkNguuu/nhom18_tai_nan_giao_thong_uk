"""Đọc, kiểm tra và cung cấp tham số từ cau_hinh.yaml."""
from pathlib import Path

import yaml

from .lop_co_so import LoiCauHinhError

_KHOA_BAT_BUOC = ("seed", "duong_dan", "nguon", "khoa_ghep", "cot_bat_buoc", "nguong")


class CauHinh:
    """Cung cấp đường dẫn, ngưỡng, seed và danh sách cột cho các lớp xử lý."""

    def __init__(self, du_lieu: dict, thu_muc_goc):
        self._du_lieu = du_lieu
        self._goc = Path(thu_muc_goc)
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan="cau_hinh.yaml"):
        """Tạo CauHinh từ tệp YAML; thư mục chứa tệp được coi là gốc dự án."""
        duong_dan = Path(duong_dan)
        if not duong_dan.is_file():
            raise LoiCauHinhError(f"Không tìm thấy tệp cấu hình: {duong_dan}")
        with duong_dan.open(encoding="utf-8") as f:
            du_lieu = yaml.safe_load(f)
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Tệp cấu hình rỗng hoặc sai định dạng")
        return cls(du_lieu, duong_dan.resolve().parent)

    def _kiem_tra(self):
        thieu = [k for k in _KHOA_BAT_BUOC if k not in self._du_lieu]
        if thieu:
            raise LoiCauHinhError(f"Cấu hình thiếu khoá: {thieu}")
        if not isinstance(self._du_lieu["seed"], int):
            raise LoiCauHinhError("seed phải là số nguyên")
        if not isinstance(self._du_lieu["nguong"], dict):
            raise LoiCauHinhError("nguong phải là một khối khoá: giá trị")

    @property
    def seed(self) -> int:
        return self._du_lieu["seed"]

    @property
    def khoa_ghep(self) -> str:
        return self._du_lieu["khoa_ghep"]

    @property
    def nguong(self) -> dict:
        """Bản sao các ngưỡng, để bên ngoài không sửa nhầm cấu hình gốc."""
        return dict(self._du_lieu["nguong"])

    def cot_bat_buoc(self, bang: str) -> list:
        """Danh sách cột bắt buộc của bảng 'collisions' hoặc 'vehicles'."""
        try:
            return list(self._du_lieu["cot_bat_buoc"][bang])
        except KeyError:
            raise LoiCauHinhError(f"Không có danh sách cột cho bảng {bang!r}")

    def duong_dan(self, ten: str) -> Path:
        """Đường dẫn thư mục theo tên khoá trong mục duong_dan (raw, ket_qua, ...)."""
        try:
            return self._goc / self._du_lieu["duong_dan"][ten]
        except KeyError:
            raise LoiCauHinhError(f"Không có đường dẫn {ten!r}")
    
    def tep_nguon(self, ten: str) -> Path:
        """Đường dẫn đầy đủ tới tệp nguồn: collisions, vehicles hoặc tra_cuu."""
        try:
            ten_tep = self._du_lieu["nguon"][ten]
        except KeyError:
            raise LoiCauHinhError(f"Không có tệp nguồn {ten!r}")
        thu_muc = "external" if ten == "tra_cuu" else "raw"
        return self.duong_dan(thu_muc) / ten_tep

    def __repr__(self) -> str:
        return f"CauHinh(seed={self.seed}, khoa_ghep={self.khoa_ghep!r})"