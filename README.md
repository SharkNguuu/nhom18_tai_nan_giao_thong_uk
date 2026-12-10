# Tai nạn giao thông tại Vương quốc Anh năm 2024 (Nhóm 18)

## Câu hỏi nghiên cứu

Trong năm 2024 tại Vương quốc Anh, các vụ tai nạn giao thông tập trung cao nhất vào
những khung giờ nào, và mức độ nghiêm trọng (tử vong hoặc chấn thương nặng) chênh lệch
ra sao giữa các loại đường?

## Thành viên

| MSSV | Họ tên |
|---|---|
| 24110249 | Trần Ngọc Thông |
| 24110239 | Vũ Văn Thắng |
| 24110270 | Đồng Thanh Tuấn |
| 24110243 | Lương Trọng Thiên |

Phân công chi tiết xem trong `PHAN_CONG.md`.

## Dữ liệu

Dữ liệu là UK Road Safety Data 2024 (bảng vụ tai nạn và bảng phương tiện). Dữ liệu
không được đưa lên Git. Mỗi người tự đặt tệp vào đúng thư mục:

- `data/raw/`: tệp CSV vụ tai nạn (tên chứa `collision`) và tệp CSV phương tiện (tên chứa `vehicle`).
- `data/external/ma_tra_cuu.json`: bảng tra cứu mã sang nhãn.

Khi đọc `data/interim/hop_nhat.csv` bằng pandas, phải dùng
`dtype={"collision_index": str}`, nếu không khóa ghép sẽ bị sai.

## Cài đặt

Yêu cầu Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Chạy chương trình

```powershell
python chay.py --giai-doan nap
```

Các giai đoạn: `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`. Tham số
`--cau-hinh` chọn tệp cấu hình (mặc định `cau_hinh.yaml`). Giai đoạn nào chưa được
cài đặt trong `chay.py` thì chương trình báo lỗi.

## Biểu đồ

Mô-đun `src/tai_nan_uk/bieu_do.py` cung cấp hàm `ve_bieu_do(df, thu_muc_ra)`, vẽ và lưu
4 biểu đồ PNG (150 dpi) vào `thu_muc_ra` (mặc định của dự án là `ket_qua/hinh/`):

1. Heatmap số vụ tai nạn theo giờ trong ngày và thứ trong tuần.
2. Tỷ lệ vụ nghiêm trọng (tử vong hoặc nặng) theo loại đường.
3. Tỷ lệ nghiêm trọng theo nhóm phương tiện.
4. Phân bố giờ xảy ra tai nạn: ngày làm việc so với cuối tuần.

Bảng đầu vào là `data/processed/sach.csv` (đã làm sạch, cấp phương tiện). Cả 4 biểu đồ
tính theo vụ. Ở biểu đồ 3, mỗi cặp (vụ, nhóm phương tiện) được đếm một lần, nên vụ có xe
thuộc nhiều nhóm được tính cho từng nhóm đó; nhóm "Không xác định" bị bỏ qua.

## Kiểm thử

```powershell
pytest -q
```