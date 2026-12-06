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

Mô-đun `src/tai_nan_uk/bieu_do.py` cung cấp hàm `ve_bieu_do(cau_hinh, bang, tra_cuu)`,
vẽ và lưu 4 biểu đồ vào `ket_qua/hinh/`:

1. Số vụ tai nạn theo giờ trong ngày.
2. Số vụ tai nạn theo loại đường.
3. Tỷ lệ vụ nghiêm trọng (tử vong hoặc nặng) theo loại đường.
4. Heatmap số vụ theo thứ trong tuần và giờ.

Bảng đầu vào cần có các cột `time`, `day_of_week`, `road_type`, `collision_severity`.

## Kiểm thử

```powershell
pytest -q
```