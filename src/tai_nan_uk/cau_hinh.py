"""Đọc, kiểm tra và cung cấp tham số từ cau_hinh.yaml."""
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError, TepKhongTonTaiError

_KHOA_BAT_BUOC = ("seed", "duong_dan", "nguon", "khoa_ghep", "cot_bat_buoc", "nguong")

# Thư mục gốc của kho: tệp này nằm ở <goc>/src/tai_nan_uk/cau_hinh.py.
_THU_MUC_GOC = Path(__file__).resolve().parents[2]


class CauHinh:
    """Cung cấp đường dẫn, ngưỡng, seed và danh sách cột cho các lớp xử lý.

    Tham so:
        du_lieu: nội dung của cau_hinh.yaml dạng từ điển.
        thu_muc_goc: thư mục gốc của kho (xem __init__).

    Tra ve:
        Khong co (các giá trị cấu hình lấy qua property và phương thức).

    Ngoai le:
        LoiCauHinhError: khi tạo đối tượng mà cấu hình thiếu khoá bắt buộc hoặc sai kiểu.
    """

    def __init__(self, du_lieu: dict[str, Any], thu_muc_goc: str | Path = _THU_MUC_GOC) -> None:
        """Khởi tạo từ một từ điển đã đọc và kiểm tra tính hợp lệ.

        Tham so:
            du_lieu: nội dung của cau_hinh.yaml.
            thu_muc_goc: thư mục gốc của kho, dùng để đổi đường dẫn tương đối.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiCauHinhError: khi thiếu khoá bắt buộc hoặc sai kiểu.
        """
        self._du_lieu = du_lieu
        self._goc = Path(thu_muc_goc)
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Tạo CauHinh từ tệp YAML, không phụ thuộc thư mục đang chạy.

        Tham so:
            duong_dan: đường dẫn tới tệp YAML, tính từ thư mục gốc của kho.

        Tra ve:
            Đối tượng CauHinh.

        Ngoai le:
            LoiCauHinhError: khi tệp không tồn tại, không phải YAML hợp lệ hoặc thiếu khoá.
        """
        tep = _THU_MUC_GOC / Path(duong_dan)
        if not tep.is_file():
            raise LoiCauHinhError(f"Không tìm thấy tệp cấu hình: {duong_dan}")
        try:
            with tep.open(encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as loi:
            raise LoiCauHinhError(f"Tệp cấu hình {tep.name} không phải YAML hợp lệ") from loi
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError(f"Tệp cấu hình {tep.name} rỗng hoặc sai định dạng")
        return cls(du_lieu, _THU_MUC_GOC)

    def _kiem_tra(self) -> None:
        """Kiểm tra cấu hình có đủ khoá bắt buộc và đúng kiểu ngay khi khởi tạo.

        Tham so:
            Khong co.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiCauHinhError: khi thiếu khoá bắt buộc, seed không phải số nguyên,
                nguong không phải từ điển, mã loại đường loại trừ không phải danh sách,
                hoặc một nguồn thiếu thu_muc hay mau_tep.
        """
        thieu = [k for k in _KHOA_BAT_BUOC if k not in self._du_lieu]
        if thieu:
            raise LoiCauHinhError(f"Cấu hình thiếu khoá: {thieu}")
        if not isinstance(self._du_lieu["seed"], int):
            raise LoiCauHinhError("seed phải là số nguyên")
        if not isinstance(self._du_lieu["nguong"], dict):
            raise LoiCauHinhError("nguong phải là một khối khoá: giá trị")
        ma_loai_duong_loai_tru = self._du_lieu["nguong"].get(
            "ma_loai_duong_loai_tru_so_sanh", []
        )
        if not isinstance(ma_loai_duong_loai_tru, list):
            raise LoiCauHinhError(
                "nguong.ma_loai_duong_loai_tru_so_sanh phải là danh sách"
            )
        for ten, muc in self._du_lieu["nguon"].items():
            if not isinstance(muc, dict) or "thu_muc" not in muc or "mau_tep" not in muc:
                raise LoiCauHinhError(f"nguon.{ten} phải có thu_muc và mau_tep")

    @property
    def seed(self) -> int:
        """Hạt giống cho mọi chỗ có yếu tố ngẫu nhiên.

        Tham so:
            Khong co.

        Tra ve:
            Số nguyên seed đọc từ cau_hinh.yaml.

        Ngoai le:
            Khong phat sinh.
        """
        return self._du_lieu["seed"]

    @property
    def khoa_ghep(self) -> str:
        """Tên cột khoá dùng để ghép hai bảng.

        Tham so:
            Khong co.

        Tra ve:
            Tên cột khoá ghép, ví dụ collision_index.

        Ngoai le:
            Khong phat sinh.
        """
        return self._du_lieu["khoa_ghep"]

    @property
    def thu_muc_goc(self) -> Path:
        """Thư mục gốc của kho.

        Tham so:
            Khong co.

        Tra ve:
            Đường dẫn thư mục gốc của kho.

        Ngoai le:
            Khong phat sinh.
        """
        return self._goc

    @property
    def nguong(self) -> dict[str, Any]:
        """Bản sao các ngưỡng, để bên ngoài không sửa nhầm cấu hình gốc.

        Tham so:
            Khong co.

        Tra ve:
            Từ điển các ngưỡng (bản sao).

        Ngoai le:
            Khong phat sinh.
        """
        return dict(self._du_lieu["nguong"])

    @property
    def ma_loai_duong_loai_tru_so_sanh(self) -> list[Any]:
        """Các mã loại đường vẫn hiện trong bảng nhưng không dùng để so sánh.

        Tham so:
            Khong co.

        Tra ve:
            Danh sách mã bị loại khỏi so sánh (bản sao).

        Ngoai le:
            LoiCauHinhError: khi nguong không khai báo ma_loai_duong_loai_tru_so_sanh.
        """
        try:
            return deepcopy(self._du_lieu["nguong"]["ma_loai_duong_loai_tru_so_sanh"])
        except KeyError:
            raise LoiCauHinhError(
                "Cấu hình thiếu khoá nguong.ma_loai_duong_loai_tru_so_sanh"
            ) from None

    @property
    def bang_tong_hop(self) -> dict[str, list[str]]:
        """Các bảng tổng hợp cần xuất: tên bảng và danh sách cột dùng để nhóm.

        Tham so:
            Khong co.

        Tra ve:
            Từ điển (bản sao) ánh xạ tên bảng sang danh sách tên cột nhóm.

        Ngoai le:
            LoiCauHinhError: khi thiếu khoá bang_tong_hop, khối rỗng, hoặc một bảng
                không khai báo danh sách cột không rỗng.
        """
        bang = self._du_lieu.get("bang_tong_hop")
        if not isinstance(bang, dict) or not bang:
            raise LoiCauHinhError("Cấu hình thiếu khối bang_tong_hop hoặc khối này rỗng")
        for ten, cot in bang.items():
            if not isinstance(cot, list) or not cot:
                raise LoiCauHinhError(f"bang_tong_hop.{ten} phải là danh sách cột không rỗng")
        return deepcopy(bang)

    def cot_bat_buoc(self, bang: str) -> list[str]:
        """Danh sách cột bắt buộc của một bảng.

        Tham so:
            bang: tên bảng, "collisions" hoặc "vehicles".

        Tra ve:
            Danh sách tên cột.

        Ngoai le:
            LoiCauHinhError: khi cấu hình không có danh sách cột cho bảng đó.
        """
        try:
            return list(self._du_lieu["cot_bat_buoc"][bang])
        except KeyError:
            raise LoiCauHinhError(f"Không có danh sách cột cho bảng {bang!r}") from None

    def duong_dan(self, ten: str) -> Path:
        """Đường dẫn thư mục theo tên khoá trong mục duong_dan.

        Tham so:
            ten: tên khoá, ví dụ "raw", "external", "ket_qua".

        Tra ve:
            Đường dẫn đầy đủ, tính từ thư mục gốc của kho.

        Ngoai le:
            LoiCauHinhError: khi khoá không có trong cấu hình.
        """
        try:
            return self._goc / self._du_lieu["duong_dan"][ten]
        except KeyError:
            raise LoiCauHinhError(f"Không có đường dẫn {ten!r}") from None

    def tim_tep(self, ten: str, thu_muc: str | Path | None = None) -> Path:
        """Tìm tệp nguồn theo mẫu tên trong cấu hình.

        Tham so:
            ten: tên nguồn trong mục nguon: "collisions", "vehicles" hoặc "tra_cuu".
            thu_muc: thư mục để tìm; đường dẫn tương đối tính từ thư mục gốc của kho.
                Mặc định là thư mục khai báo trong cấu hình cho nguồn đó.

        Tra ve:
            Đường dẫn tới đúng một tệp khớp mẫu.

        Ngoai le:
            LoiCauHinhError: khi nguồn không có trong cấu hình hoặc mẫu khớp nhiều tệp.
            TepKhongTonTaiError: khi không có tệp nào khớp mẫu.
        """
        try:
            muc = self._du_lieu["nguon"][ten]
        except KeyError:
            raise LoiCauHinhError(f"Không có nguồn {ten!r}") from None
        goc_tim = self.duong_dan(muc["thu_muc"]) if thu_muc is None else self._goc / Path(thu_muc)
        ung_vien = sorted(goc_tim.glob(muc["mau_tep"]))
        if not ung_vien:
            raise TepKhongTonTaiError(f"Không có tệp khớp {muc['mau_tep']!r} trong {goc_tim}")
        if len(ung_vien) > 1:
            ten_tep = [t.name for t in ung_vien]
            raise LoiCauHinhError(f"Mẫu {muc['mau_tep']!r} khớp nhiều tệp: {ten_tep}")
        return ung_vien[0]

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Ban sao cau hinh danh cho BoPhanTich.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao muc phan_tich trong cau hinh.

        Ngoai le:
            Khong phat sinh.
        """
        return deepcopy(self._du_lieu.get("phan_tich", {}))

    @property
    def nhom(self) -> str:
        """Mã nhóm thực hiện dự án.

        Tham so:
            Khong co.

        Tra ve:
            Chuỗi mã nhóm, ví dụ "18".

        Ngoai le:
            Khong phat sinh.
        """
        return self._du_lieu["du_an"]["nhom"]

    @property
    def thanh_vien(self) -> list[str]:
        """Bản sao danh sách mã số sinh viên trong nhóm.

        Tham so:
            Khong co.

        Tra ve:
            Danh sách mã số sinh viên (bản sao).

        Ngoai le:
            Khong phat sinh.
        """
        return list(self._du_lieu["du_an"]["thanh_vien"])

    @property
    def cau_hoi(self) -> str:
        """Câu hỏi nghiên cứu của dự án.

        Tham so:
            Khong co.

        Tra ve:
            Chuỗi câu hỏi nghiên cứu.

        Ngoai le:
            Khong phat sinh.
        """
        return self._du_lieu["du_an"]["cau_hoi"]

    def mo_ta_nguon(self) -> list[dict[str, str]]:
        """Mô tả các nguồn dữ liệu và đường dẫn tương đối tới tệp tìm được.

        Tham so:
            Khong co.

        Tra ve:
            Danh sách từ điển, mỗi từ điển có ba khoá ten, loai, duong_dan.

        Ngoai le:
            TepKhongTonTaiError: khi không tìm thấy tệp của một nguồn.
            LoiCauHinhError: khi mẫu tên tệp của một nguồn khớp nhiều tệp.
        """
        return [
            {
                "ten": muc["ten"],
                "loai": muc["loai"],
                "duong_dan": self.tim_tep(ten_nguon).relative_to(self._goc).as_posix(),
            }
            for ten_nguon, muc in self._du_lieu["nguon"].items()
        ]

    def __repr__(self) -> str:
        """Mô tả ngắn gọn: seed và khoá ghép.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta doi tuong.

        Ngoai le:
            Khong phat sinh.
        """
        return f"CauHinh(seed={self.seed}, khoa_ghep={self.khoa_ghep!r})"
