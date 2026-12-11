# Tai nạn giao thông tại Vương quốc Anh năm 2024 (Nhóm 18)

## Cau hoi phan tich

Trong năm 2024 tại Vương quốc Anh, các vụ tai nạn giao thông tập trung cao nhất vào
những khung giờ nào, và mức độ nghiêm trọng (tử vong hoặc chấn thương nặng) chênh lệch
ra sao giữa các loại đường?

## Nguon du lieu

Dữ liệu là UK Road Safety Data 2024 (bảng vụ tai nạn và bảng phương tiện). Dữ liệu
không được đưa lên Git. Mỗi người tự đặt tệp vào đúng thư mục:

- `data/raw/`: tệp CSV vụ tai nạn (tên chứa `collision`) và tệp CSV phương tiện (tên chứa `vehicle`).
- `data/external/ma_tra_cuu.json`: bảng tra cứu mã sang nhãn.

Khi đọc `data/interim/hop_nhat.csv` bằng pandas, phải dùng
`dtype={"collision_index": str}`, nếu không khóa ghép sẽ bị sai.

## Cach chay
1. Chạy toàn bộ (nạp, làm sạch, phân tích, biểu đồ):
```powershell
python chay.py --giai-doan nap
```

Các giai đoạn: `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`. Tham số
`--cau-hinh` chọn tệp cấu hình (mặc định `cau_hinh.yaml`). Giai đoạn nào chưa được
cài đặt trong `chay.py` thì chương trình báo lỗi.

2. Kiểm thử
```powershell
pytest -q
```
Kiểm thử gồm test_init, test_chay, test_nap, test_lam_sach, test_phan_tich, test_bieu_do, dùng dữ liệu mẫu nhỏ trong tests/du_lieu_mau/



## Cau truc thu muc
nhom18_tai_nan_giao_thong_uk/
├── chay.py                 điểm vào duy nhất
├── cau_hinh.yaml           đường dẫn, ngưỡng, cột, thông tin dự án
├── requirements.txt
├── pytest.ini
├── PHAN_CONG.md
├── README.md
├── data/
│   ├── raw/                CSV gốc (không đưa lên Git)
│   ├── external/           ma_tra_cuu.json
│   ├── interim/            hop_nhat.csv
│   └── processed/          sach.csv
├── src/tai_nan_uk/
│   ├── __init__.py
│   ├── lop_co_so.py        ngoại lệ và BoNapDuLieu
│   ├── cau_hinh.py         CauHinh
│   ├── nap.py              NapCsv, NapJson, BoHopNhatDuLieu
│   ├── lam_sach.py         BoLamSach
│   ├── phan_tich.py        BoPhanTich
│   └── bieu_do.py          BoVeBieuDo
├── tests/
│   ├── test_init.py, test_chay.py, test_nap.py
│   ├── test_lam_sach.py, test_phan_tich.py, test_bieu_do.py
│   └── du_lieu_mau/        collisions_mau.csv, vehicles_mau.csv, ma_tra_cuu_mau.json
├── ket_qua/                bang/, hinh/, tom_tat.json, nhat_ky.log
└── tai_lieu/               tu_dien_du_lieu.md, BAO_CAO.pdf

## Danh sach lop

| MSSV | Họ tên |
|---|---|
| 24110249 | Trần Ngọc Thông |
| 24110239 | Vũ Văn Thắng |
| 24110270 | Đồng Thanh Tuấn |
| 24110243 | Lương Trọng Thiên |

Phân công chi tiết xem trong `PHAN_CONG.md`.

## Quyet dinh lam sach du lieu

BoLamSach làm việc trên bản sao, theo thứ tự:

1. Kiểm tra đầu vào: bảng không rỗng, đủ cột bắt buộc, không có cột bắt buộc nào toàn giá trị thiếu.
2. Loại bản ghi trùng hoàn toàn.
3. Giá trị thiếu: mã −1 và ô rỗng đổi thành NaN. Riêng bốn cột mã nguyên bắt buộc (day_of_week, collision_severity, road_type, vehicle_type) vẫn giữ −1 để các bước sau loại hoặc gán nhãn “Không xác định” một cách tường minh. Dòng thiếu ở các cột bắt buộc còn lại bị loại.
4. Kiểu dữ liệu và ngưỡng: date theo dd/mm/yyyy, time theo HH:MM, thêm cột gio, day_of_week từ 1 đến 7; dòng sai ngày, giờ hoặc thứ bị loại. speed_limit và age_of_driver không âm, age_of_vehicle từ 0 đến 80; giá trị ngoài ngưỡng đổi thành NaN, không loại dòng.
5. Chuẩn hóa danh mục: thêm cột <cột>_nhan theo ma_tra_cuu.json; chuẩn hóa generic_make_model (cắt khoảng trắng, chữ hoa, “REDACTED” thành NaN).
6. Nhóm phương tiện: gộp vehicle_type thành nhom_phuong_tien gồm Xe đạp, Mô tô (mã 2, 3, 4, 5, 23, 97), Ô tô (8, 9), Xe buýt/khách (10, 11), Xe tải/van (19, 20, 21, 98), Khác và Không xác định.

Kết quả (ket_qua/tom_tat.json): 183.514 dòng trước và sau làm sạch (không dòng nào bị loại), 1.657.680 ô giá trị thiếu, 0 bản ghi trùng, 79.071 ô sai kiểu hoặc ngoài ngưỡng, 920.830 ô danh mục được chuẩn hóa.



## Ket qua chinh

Mô-đun `src/tai_nan_uk/bieu_do.py` cung cấp hàm `ve_bieu_do(df, thu_muc_ra)`, vẽ và lưu
4 biểu đồ PNG (150 dpi) vào `thu_muc_ra` (mặc định của dự án là `ket_qua/hinh/`):

1. Heatmap số vụ tai nạn theo giờ trong ngày và thứ trong tuần.
2. Tỷ lệ vụ nghiêm trọng (tử vong hoặc nặng) theo loại đường.
3. Tỷ lệ nghiêm trọng theo nhóm phương tiện.
4. Phân bố giờ xảy ra tai nạn: ngày làm việc so với cuối tuần.

Bảng đầu vào là `data/processed/sach.csv` (đã làm sạch, cấp phương tiện). Cả 4 biểu đồ
tính theo vụ. Ở biểu đồ 3, mỗi cặp (vụ, nhóm phương tiện) được đếm một lần, nên vụ có xe
thuộc nhiều nhóm được tính cho từng nhóm đó; nhóm "Không xác định" bị bỏ qua.


## Moi truong

Yêu cầu Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```