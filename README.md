# Tai nạn giao thông tại Vương quốc Anh năm 2024 (Nhóm 18)

## Cau hoi phan tich

Trong năm 2024 tại Vương quốc Anh, số vụ tai nạn giao thông tập trung cao nhất vào những khung giờ nào trong tuần, và tỷ lệ tai nạn nghiêm trọng (tử vong hoặc chấn thương nặng) chênh lệch ra sao giữa các loại đường và các nhóm phương tiện tham gia giao thông?

## Nguon du lieu

Dữ liệu là UK Road Safety Data 2024 của Bộ Giao thông Vương quốc Anh (DfT), gồm bảng vụ tai nạn và bảng phương tiện.
- Trang tải: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data
- Giấy phép: Open Government Licence v3.0.

Dữ liệu CSV không được đưa lên Git. Tệp `data/external/ma_tra_cuu.json` đã được cung cấp sẵn trong repository.
Người dùng cần tải hai tệp CSV sau và đặt vào thư mục `data/raw/`:
- `dft-road-casualty-statistics-collision-2024.csv`: https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2024.csv
- `dft-road-casualty-statistics-vehicle-2024.csv`: https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-vehicle-2024.csv

**Bổ sung ngày 18/12/2026:** được giảng viên cho phép, nhóm đã đưa hai tệp CSV gốc trên vào `data/raw/` trong kho. Clone về là chạy được ngay, không cần tải từ hai link trên nữa; hai link được giữ lại để ghi nguồn. Các tệp trong `data/interim/`, `data/processed/` và `ket_qua/` vẫn không đưa lên Git vì được tạo ra khi chạy chương trình.

Lưu ý: Khi đọc các tệp `data/interim/hop_nhat.csv` và
`data/processed/sach.csv` bằng pandas, cần sử dụng
`dtype={"collision_index": str}` để giữ nguyên định dạng mã định danh.

## Cach chay

Chạy từ đầu đến cuối (PowerShell, Windows):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
# Tải 2 tệp CSV ở mục Nguon du lieu, đặt vào data/raw/
# (Bổ sung 18/12/2026: 2 tệp CSV đã có sẵn trong kho, bỏ qua bước tải này)
python chay.py --giai-doan tat-ca
python -m pytest -q
```

Các giai đoạn: `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`. Tham số
`--cau-hinh` chọn tệp cấu hình (mặc định `cau_hinh.yaml`).

Lệnh `python -m pytest -q` ở trên có kết quả mong đợi là 121 passed. Kiểm thử gồm `test_init`, `test_chay`, `test_nap`, `test_lam_sach`, `test_phan_tich`, `test_bieu_do`, dùng dữ liệu mẫu nhỏ trong `tests/du_lieu_mau/`.

**Bổ sung ngày 18/12/2026:** notebook `notebooks/2.0-bao-cao-tong-hop.ipynb` trình bày toàn bộ đồ án từ câu hỏi, dữ liệu, làm sạch đến kết quả và kiểm chứng. Kết quả đã lưu sẵn nên mở ra là xem được. Muốn chạy lại thì cài thêm `ipykernel` (`python -m pip install ipykernel`), mở notebook và chọn Run All.

## Cau truc thu muc

```text
nhom18_tai_nan_giao_thong_uk/
├── chay.py                 điểm vào duy nhất
├── cau_hinh.yaml           đường dẫn, ngưỡng, cột, thông tin dự án
├── requirements.txt
├── pytest.ini
├── PHAN_CONG.md
├── README.md
├── data/
│   ├── raw/                CSV gốc (không đưa lên Git; bổ sung 18/12/2026: đã có sẵn trong kho)
│   ├── external/           ma_tra_cuu.json
│   ├── interim/            hop_nhat.csv
│   └── processed/          sach.csv
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb
│   └── 2.0-bao-cao-tong-hop.ipynb   báo cáo từ đầu đến cuối (bổ sung 18/12/2026)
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
│   └── du_lieu_mau/        collisions_mau.csv, vehicles_mau.csv, ma_tra_cuu_mau.json, mau_lam_sach.csv
├── ket_qua/                bang/, hinh/, tom_tat.json, nhat_ky.log
└── tai_lieu/               tu_dien_du_lieu.md, BAO_CAO.pdf, SLIDE.pdf
```

## Danh sach lop

Các lớp nằm trong `src/tai_nan_uk/`:

| Lớp | Tệp | Vai trò |
|---|---|---|
| `BoNapDuLieu` (lớp trừu tượng) | `lop_co_so.py` | giao diện chung cho bộ nạp, có phương thức `nap()` |
| `NapCsv`, `NapJson` | `nap.py` | kế thừa `BoNapDuLieu`: đọc CSV (kiểm tra cột bắt buộc) và bảng tra JSON |
| `BoHopNhatDuLieu` | `nap.py` | ghép trái bảng vụ với bảng phương tiện theo khóa |
| `CauHinh` | `cau_hinh.py` | đọc và kiểm tra `cau_hinh.yaml`, cung cấp đường dẫn và ngưỡng |
| `BoLamSach` | `lam_sach.py` | kiểm tra đầu vào, làm sạch trên bản sao, thống kê |
| `BoPhanTich` | `phan_tich.py` | đếm vụ duy nhất, tính tỷ lệ nghiêm trọng, tìm khung giờ cao điểm |
| `BoVeBieuDo` | `bieu_do.py` | vẽ và lưu bốn biểu đồ PNG (150 dpi) |
| `LoiDuLieuError` và 6 lớp con | `lop_co_so.py` | `ThieuCotError`, `BangRongError`, `CotToanThieuError`, `LoiCauHinhError`, `TepKhongTonTaiError`, `LoiHopNhatError` |

Mỗi lớp xử lý có một hàm bao bọc (`nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`) để `chay.py` gọi đơn giản.

Thành viên (phân công chi tiết và số commit xem trong `PHAN_CONG.md`):

| MSSV | Họ tên |
|---|---|
| 24110249 | Trần Ngọc Thông |
| 24110239 | Vũ Văn Thắng |
| 24110270 | Đồng Thanh Tuấn |
| 24110243 | Lương Trọng Thiên |

## Quyet dinh lam sach du lieu

`BoLamSach` làm việc trên bản sao. Trước khi xử lý, bước kiểm tra đầu vào bảo đảm bảng không rỗng, đủ cột bắt buộc và không có cột bắt buộc nào toàn giá trị thiếu; nếu không thì báo lỗi ngay thay vì chạy tiếp trên dữ liệu hỏng.

| Khuyết tật | Cách xử lý | Lý do |
|---|---|---|
| Giá trị thiếu ghi bằng mã −1 hoặc ô rỗng (1.736.747 ô) | Đổi thành NaN. Riêng bốn cột mã nguyên bắt buộc (`day_of_week`, `collision_severity`, `road_type`, `vehicle_type`) giữ −1. Dòng thiếu ở các cột bắt buộc còn lại bị loại | Nếu xoá dòng thì mất vụ tai nạn thật; giữ −1 ở bốn cột mã để các bước sau loại hoặc gán nhãn "Không xác định" một cách tường minh, không để mã −1 lọt vào phép tính như một giá trị thật |
| Bản ghi trùng hoàn toàn (0 dòng) | Loại bản ghi trùng | Nếu giữ lại thì cùng một vụ bị đếm nhiều lần, làm sai số vụ và tỷ lệ nghiêm trọng |
| Kiểu sai hoặc ngoài ngưỡng (4 ô) | `date` theo dd/mm/yyyy, `time` theo HH:MM (thêm cột `gio`), `day_of_week` từ 1 đến 7: dòng sai ngày, giờ hoặc thứ bị loại. `speed_limit` và `age_of_driver` không âm, `age_of_vehicle` từ 0 đến 80: giá trị ngoài ngưỡng đổi thành NaN, không loại dòng | Ngày, giờ, thứ là trục chính của phân tích nên dòng sai không dùng được. Còn ở các cột tuổi và tốc độ, nếu xoá cả dòng vì một ô sai thì mất vụ thật; đổi thành NaN thì vụ vẫn được giữ và các cột còn lại vẫn dùng được |
| Danh mục chưa chuẩn hoá (920.830 ô) | Thêm cột `<cột>_nhan` theo `ma_tra_cuu.json`; chuẩn hoá `generic_make_model` (cắt khoảng trắng, chữ hoa, "REDACTED" thành NaN); gộp `vehicle_type` thành `nhom_phuong_tien` gồm 8 nhóm | Nếu để mã số thì biểu đồ và bảng khó đọc; nếu không chuẩn hoá tên mẫu xe thì cùng một mẫu viết khác nhau bị tính thành nhiều loại; nếu không gộp nhóm thì hàng chục loại xe làm biểu đồ rối và mỗi nhóm quá ít vụ để so sánh |
| Khoá không khớp khi hợp nhất (0 khoá) | Ghép trái theo `collision_index`, đếm và ghi nhật ký số khoá không khớp | Nếu ghép trong thì vụ không có phương tiện mất âm thầm; ghép trái và ghi nhật ký thì biết chính xác mất bao nhiêu |

Tám nhóm phương tiện: Xe đạp (mã 1), Mô tô (2, 3, 4, 5, 23, 97), Ô tô (8, 9), Xe buýt/khách (10, 11), Xe tải/van (19, 20, 21, 98), Xe điện cá nhân (33), Khác (16, 17, 18, 22, 90) và Không xác định (−1, 99).

Kết quả (`ket_qua/tom_tat.json`): 183.514 dòng trước và sau làm sạch (không dòng nào bị loại), 1.736.747 ô giá trị thiếu, 0 bản ghi trùng, 4 ô sai kiểu hoặc ngoài ngưỡng, 920.830 ô danh mục được chuẩn hóa.

## Ket qua chinh

- **Giờ cao điểm:** Thứ Sáu 15:00–16:00 với **1.522 vụ**. Ngày làm việc có hai đỉnh (sáng 8:00 và chiều 15:00–18:00); cuối tuần chỉ có một đỉnh rộng quanh 14:00.
- **Loại đường:** đường đơn hai chiều (mã 6) có tỷ lệ vụ nghiêm trọng cao nhất, **26,70%**; vòng xuyến (mã 1) thấp nhất, **16,78%** (không tính mã 9 là không xác định), chênh 9,92 điểm phần trăm.
- **Nhóm phương tiện:** mô tô cao nhất, **34,13%**; ô tô thấp nhất, **23,12%**, chênh 11,01 điểm phần trăm.

| Loại đường | Số vụ | Tỷ lệ nghiêm trọng |
|---|---|---|
| Đường đơn hai chiều (mã 6) | 73.618 | 26,70% |
| Đường đôi, có dải phân cách (mã 3) | 14.671 | 23,67% |
| Đường một chiều (mã 2) | 2.224 | 18,26% |
| Đường nhánh, ra/vào (mã 7) | 1.642 | 17,78% |
| Vòng xuyến (mã 1) | 6.204 | 16,78% |
| Không xác định (mã 9, không xếp hạng) | 2.568 | 7,75% |

| Nhóm phương tiện | Số vụ có xe thuộc nhóm | Tỷ lệ nghiêm trọng |
|---|---|---|
| Mô tô | 16.736 | 34,13% |
| Xe điện cá nhân | 1.344 | 31,55% |
| Khác | 1.955 | 31,30% |
| Xe đạp | 15.042 | 25,61% |
| Xe tải/van | 13.992 | 24,55% |
| Xe buýt/khách | 3.392 | 24,32% |
| Ô tô | 87.080 | 23,12% |

Lưu ý về nhãn: các hình dùng nhãn tiếng Việt (ví dụ “Đường đơn hai chiều”, “Vòng xuyến”), còn `ket_qua/tom_tat.json` dùng nhãn gốc tiếng Anh của STATS19. Tương ứng: mã 6 là Single carriageway, mã 3 là Dual carriageway, mã 2 là One way street, mã 7 là Slip road, mã 1 là Roundabout, mã 9 là Unknown.

Mô-đun `src/tai_nan_uk/bieu_do.py` cung cấp hàm `ve_bieu_do(df, thu_muc_ra)`, vẽ và lưu 4 biểu đồ PNG (150 dpi) vào `thu_muc_ra` (mặc định của dự án là `ket_qua/hinh/`):

1. Heatmap số vụ tai nạn theo giờ trong ngày và thứ trong tuần.
2. Tỷ lệ vụ nghiêm trọng (tử vong hoặc nặng) theo loại đường.
3. Tỷ lệ nghiêm trọng theo nhóm phương tiện.
4. Phân bố giờ xảy ra tai nạn: ngày làm việc so với cuối tuần.

Bảng đầu vào là `data/processed/sach.csv` (đã làm sạch, cấp phương tiện).
Các biểu đồ tính theo vụ: mỗi vụ chỉ được đếm một lần.

Ở biểu đồ tỷ lệ nghiêm trọng theo loại đường, các mã nằm trong
`ma_loai_duong_loai_tru_so_sanh` của `cau_hinh.yaml` được loại khỏi
biểu đồ và phép so sánh tỷ lệ cao nhất/thấp nhất.

Ở biểu đồ nhóm phương tiện, nhóm "Không xác định" bị loại, và mỗi cặp (vụ, nhóm phương tiện) được đếm một lần. Vì vậy, một vụ có xe thuộc nhiều nhóm sẽ được tính vào từng nhóm tương ứng; tổng số vụ của các nhóm có thể lớn hơn tổng số vụ toàn bộ.

Các tệp PNG nằm trong `ket_qua/hinh/` và được tạo khi chạy giai đoạn `bieu-do` (thư mục `ket_qua/` nằm trong `.gitignore` nên hình không được đưa lên Git): `heatmap_thu_gio.png`, `phan_bo_gio_ngay_lam_viec_cuoi_tuan.png`, `ty_le_nghiem_trong_theo_loai_duong.png`, `ty_le_nghiem_trong_theo_nhom_phuong_tien.png`.

## Moi truong

Yêu cầu Python 3.13.

Đã chạy thử trên Windows 11 với Python 3.13.0 và 3.13.17.
