# Từ điển dữ liệu — Tai nạn giao thông Vương quốc Anh năm 2024 (STATS19)

**Nhóm 18 — MTH10605 (Python cho Khoa học Dữ liệu)**  
**Phụ trách tài liệu:** Thành viên 2 — Vũ Văn Thắng (MSSV: `24110239`)

---

## 1. Tổng quan nguồn dữ liệu và quy ước chung

- **Cơ quan cung cấp:** Bộ Giao thông Vận tải Vương quốc Anh (*Department for Transport — DfT*, hệ thống báo cáo **STATS19** năm 2024).
- **Trang tải chính thức:** https://www.gov.uk/government/statistical-data-sets/road-safety-open-data
- **Giấy phép sử dụng:** *Open Government Licence v3.0 (OGL v3.0)* — dữ liệu công khai, không chứa thông tin định danh cá nhân (phi PII).
- **Quy mô các tệp dữ liệu:**
  - `data/raw/dft-road-casualty-statistics-collision-2024.csv`: `100.927` dòng × `44` cột (`18,32 MB`) — cấp **vụ tai nạn** (mỗi dòng một vụ).
  - `data/raw/dft-road-casualty-statistics-vehicle-2024.csv`: `183.514` dòng × `32` cột (`19,36 MB`) — cấp **phương tiện** (mỗi dòng một xe tham gia trong vụ; trung bình `1,82` xe/vụ).
  - `data/external/ma_tra_cuu.json`: bảng tra cứu ánh xạ mã số nguyên sang nhãn tiếng Anh chuẩn STATS19 cho `5` cột phân loại (`collision_severity`, `road_type`, `weather_conditions`, `light_conditions`, `vehicle_type`).
  - **Bảng hợp nhất (`data/interim/hop_nhat.csv`):** `183.514` dòng × `73` cột (`44` cột từ `Collisions` + `29` cột riêng từ `Vehicles`, sau khi gộp `2` cột trùng tên `collision_year`, `collision_ref_no` và ghép trái theo khoá `collision_index`; `0` khoá không khớp).
  - **Bảng sạch (`data/processed/sach.csv`):** `183.514` dòng × `80` cột (`73` cột hợp nhất + `7` cột phái sinh từ `lam_sach.py`), bảo toàn đầy đủ **`100.927` vụ tai nạn duy nhất** (`0` dòng bị mất).

### Quy ước đọc tệp và xử lý mã thiếu `-1`
1. **Giữ khoá ghép dạng chuỗi:** khi đọc `data/interim/hop_nhat.csv` hoặc `data/processed/sach.csv` bằng `pandas`, luôn truyền `dtype={"collision_index": str}` để không làm biến dạng mã định danh có cả chữ lẫn số (ví dụ `202417H100324`).
2. **Mã thiếu chuẩn STATS19 (`-1`):** trong dữ liệu thô, giá trị thiếu không để trống (`NaN`) mà ghi bằng `-1` (hoặc chuỗi `"-1"`), xuất hiện ở `45/73` cột (tổng `0` ô `NaN` gốc).
   - **Trên các cột phụ** (trừ `2` cột toạ độ `longitude`, `latitude` và `3` cột kiểm ngưỡng riêng `speed_limit`, `age_of_driver`, `age_of_vehicle`): mã `-1` (đọc từ `nguong.ma_khong_xac_dinh`) và chuỗi rỗng được chuyển thành `NaN`, khiến cột số nguyên chuyển sang `float64` khi lưu CSV.
   - **Trên 4 cột mã nguyên bắt buộc** (`day_of_week`, `collision_severity`, `road_type`, `vehicle_type`): **`BoLamSach` giữ nguyên kiểu `int64` và giữ mã `-1`** (không chuyển thành `NaN`, không xoá dòng), đồng thời vẫn đếm đủ vào `gia_tri_thieu`. Lý do: trên tập 2024 có `6` dòng `vehicle_type = -1` thuộc `6` vụ (trong đó `1` vụ chỉ có duy nhất xe `-1`); giữ `-1` giúp **không làm mất vụ tai nạn thật** và tránh lỗi pandas đọc cột mã thành `float64` (`6.0`) khi truyền qua CSV. Khâu phân tích (`phan_tich.py`) và biểu đồ (`bieu_do.py`) tự lọc bỏ mã `-1` và nhãn `"Không xác định"` theo cấu hình.
   - **Cột toạ độ (`longitude`, `latitude`):** không coi giá trị âm là mã thiếu vì Vương quốc Anh có kinh độ Tây âm (`-7,39°` đến `+1,76°`).

---

## 2. Ngưỡng cấu hình (`cau_hinh.yaml`) và đơn vị của `thong_ke_lam_sach`

### 2.1. Các ngưỡng đọc từ `cau_hinh.yaml`

| Khoá trong `cau_hinh.yaml` | Giá trị | Cột áp dụng | Quy tắc xử lý / sử dụng |
| :--- | :---: | :--- | :--- |
| `nguong.toc_do_toi_thieu` | `0` | `speed_limit` | Giá trị `< 0` là phi lý → chuyển thành `NaN`, đếm vào `kieu_sai` (`3` ô). |
| `nguong.tuoi_lai_toi_thieu` | `0` | `age_of_driver` | Giá trị `< 0` là phi lý → chuyển thành `NaN`, đếm vào `kieu_sai` (`28.622` ô). |
| `nguong.tuoi_xe_toi_thieu` | `0` | `age_of_vehicle` | Giá trị `< 0` là phi lý → chuyển thành `NaN`, đếm vào `kieu_sai` (`50.442` ô). |
| `nguong.tuoi_xe_toi_da` | `80` | `age_of_vehicle` | Giá trị `> 80` là phi lý → chuyển thành `NaN`, đếm vào `kieu_sai` (`4` ô: `81, 84, 86, 87`). |
| `nguong.ma_khong_xac_dinh` | `[-1]` | Các cột mã / chuỗi | Nhận diện giá trị thiếu chuẩn STATS19; giữ `-1` ở 4 cột mã nguyên bắt buộc, đổi sang `NaN` ở cột phụ; lọc khi tổng hợp/vẽ biểu đồ. |
| `nguong.ma_loai_duong_loai_tru_so_sanh` | `[9]` | `road_type` | Giữ nguyên trong bảng sạch và bảng tổng hợp (`9` = *Unknown*, `7,75%`), nhưng loại khi chọn loại đường có tỷ lệ nghiêm trọng cao nhất / thấp nhất ở `phan_tich.py`. |
| `nguong.nghiem_trong` | `[1, 2]` | `collision_severity` | Định nghĩa vụ tai nạn nghiêm trọng (`1` = tử vong *Fatal*, `2` = chấn thương nặng *Serious*). |

### 2.2. Đơn vị và ý nghĩa 4 chỉ số trong `thong_ke_lam_sach` (`ket_qua/tom_tat.json`)

| Khoá thống kê | Giá trị thực tế (2024) | Đơn vị | Cách tính & Thành phần chi tiết |
| :--- | :---: | :---: | :--- |
| `gia_tri_thieu` | `1.657.680` | **Ô** (cell) | Tổng số ô `NaN` gốc, số ô mang mã `-1` ở các cột phụ đã chuyển sang `NaN`, cộng `6` ô `vehicle_type = -1` ghi nhận ở 4 cột mã nguyên bắt buộc (không đếm trùng 3 cột kiểm ngưỡng `speed_limit`, `age_of_driver`, `age_of_vehicle`). |
| `ban_ghi_trung` | `0` | **Dòng** (row) | Số bản ghi trùng lặp hoàn toàn đã bị loại giữa bảng trước và bảng sau (`0` dòng trên tập 2024; đã kiểm thử bất biến trên tập mẫu có chèn dòng trùng). |
| `kieu_sai` | `79.071` | **Ô** (cell) | Tổng số ô sai định dạng ngày/giờ/thứ (`0` ô) cộng số ô vượt ngưỡng cấu hình đã chuyển sang `NaN`: `3` (`speed_limit < 0`) + `28.622` (`age_of_driver < 0`) + `50.446` (`age_of_vehicle < 0` hoặc `> 80`) = `79.071` ô. |
| `danh_muc_chuan_hoa` | `920.830` | **Ô** (cell) | `917.555` ô khớp ánh xạ trên `5` cột `*_nhan` (`5 × 183.514 - 15` ô `NaN` của `light_conditions`) cộng `3.275` ô chuẩn hoá ở `generic_make_model` (`3.256` ô chứa `REDACTED` đổi sang `NaN` + `19` ô sai khoảng trắng/chữ hoa). |

---

## 3. Bảng gộp mã `vehicle_type` thành 8 nhóm phương tiện (`nhom_phuong_tien`)

Để phục vụ câu hỏi nghiên cứu ở `phan_tich.py` và `bieu_do.py`, cột `nhom_phuong_tien` gộp `23` mã thực tế năm 2024 của `vehicle_type` thành **8 nhóm** như sau (mã lạ chưa xuất hiện trong bảng ánh xạ sẽ tự động rơi vào nhóm `Khác`):

| Nhóm phương tiện (`nhom_phuong_tien`) | Mã STATS19 (`vehicle_type`) | Số lượt xe (`sach.csv`) | Số vụ có nhóm xe | Tỷ lệ nghiêm trọng theo vụ | Ghi chú quy ước nhóm |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Ô tô** | `8`, `9` | `128.678` | `87.080` | `23,12%` | Taxi/xe dịch vụ (`8`), xe con (`9`) |
| **Mô tô** | `2`, `3`, `4`, `5`, `23`, `97` | `17.166` | `16.736` | `34,13%` | Mô tô các dung tích, mô tô điện (`23`), mô tô không rõ dung tích (`97`) |
| **Xe đạp** | `1` | `15.362` | `15.042` | `25,61%` | Xe đạp (`Pedal cycle`) |
| **Xe tải/van** | `19`, `20`, `21`, `98` | `15.215` | `13.992` | `24,55%` | Xe van và xe tải các mức tải trọng (`19, 20, 21, 98`) |
| **Xe buýt/khách** | `10`, `11` | `3.448` | `3.392` | `24,32%` | Minibus 8–16 chỗ (`10`), xe buýt/xe khách ≥ 17 chỗ (`11`) |
| **Khác** | `16`, `17`, `18`, `22`, `90` (và mã lạ) | `2.009` | `1.955` | `31,30%` | Ngựa cưỡi (`16`), xe nông nghiệp (`17`), tàu điện (`18`), xe lăn điện (`22`), xe khác (`90`) |
| **Xe điện cá nhân** | `33` | `1.354` | `1.344` | `31,55%` | Tách riêng mã `33` (*Personal powered transporter*, chủ yếu e-scooter) do tỷ lệ nghiêm trọng cao (`31,55%`) |
| **Không xác định** | `-1`, `99` | `282` | `274` | `22,63%` *(bỏ khi so sánh)* | Gom mã thiếu `-1` (`6` lượt) và mã `99` tự khai không rõ loại xe (`276` lượt); tự lọc bỏ ở `phan_tich.py` và `bieu_do.py` |

---

## 4. Từ điển đầy đủ 80 cột của bảng sạch (`data/processed/sach.csv`)

### 4.1. Nhóm cột phái sinh do `lam_sach.py` tạo thêm (7 cột)

| Tên cột | Nguồn | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị / Mã |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gio` | Phái sinh (`lam_sach.py`) | `int64` | Giờ nguyên xảy ra tai nạn trích từ cột `time` | Giờ trong ngày (`0–23`) | `0` – `23` (`0` thiếu) |
| `collision_severity_nhan` | Phái sinh (`lam_sach.py`) | `str` | Nhãn tiếng Anh chuẩn STATS19 của `collision_severity` (từ `ma_tra_cuu.json`) | Không có (nhãn phân loại) | `Fatal`, `Serious`, `Slight` (`0` thiếu) |
| `road_type_nhan` | Phái sinh (`lam_sach.py`) | `str` | Nhãn tiếng Anh chuẩn STATS19 của `road_type` | Không có (nhãn phân loại) | `Roundabout`, `One way street`, `Dual carriageway`, `Single carriageway`, `Slip road`, `Unknown` (`0` thiếu) |
| `weather_conditions_nhan` | Phái sinh (`lam_sach.py`) | `str` | Nhãn tiếng Anh chuẩn STATS19 của `weather_conditions` | Không có (nhãn phân loại) | `9` nhãn thời tiết chuẩn (`Fine no high winds`, `Raining no high winds`, ..., `Unknown`; `0` thiếu) |
| `light_conditions_nhan` | Phái sinh (`lam_sach.py`) | `str` | Nhãn tiếng Anh chuẩn STATS19 của `light_conditions` | Không có (nhãn phân loại) | `5` nhãn ánh sáng chuẩn (`Daylight`, `Darkness - lights lit`, ...); `15` ô `NaN` tương ứng `15` ô `light_conditions = -1` |
| `vehicle_type_nhan` | Phái sinh (`lam_sach.py`) | `str` | Nhãn tiếng Anh chuẩn STATS19 của `vehicle_type` | Không có (nhãn phân loại) | `23` nhãn loại phương tiện chuẩn (`Car`, `Pedal cycle`, ..., `Data missing or out of range`; `0` thiếu) |
| `nhom_phuong_tien` | Phái sinh (`lam_sach.py`) | `str` | Nhóm phương tiện tiếng Việt gộp từ `vehicle_type` dùng trực tiếp cho phân tích và biểu đồ | Không có (nhãn phân loại) | `8` giá trị: `Ô tô`, `Mô tô`, `Xe đạp`, `Xe tải/van`, `Xe buýt/khách`, `Xe điện cá nhân`, `Khác`, `Không xác định` (`0` thiếu) |

### 4.2. Nhóm cột trọng tâm dùng trực tiếp cho làm sạch, phân tích & biểu đồ (14 cột)

*(Gồm 7 cột bắt buộc khai báo trong `cau_hinh.yaml` và 7 cột kiểm ngưỡng / phân loại trọng yếu.)*

| Tên cột | Nguồn | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị / Mã |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `collision_index` *(bắt buộc)* | Collisions / Vehicles | `str` | Mã định danh duy nhất của từng vụ tai nạn, làm khoá ghép 1–nhiều giữa 2 bảng | Không có (định danh) | `100.927` chuỗi 13 ký tự không trống (vd `202417H100324`); đọc CSV bắt buộc `dtype=str` |
| `date` *(bắt buộc)* | Collisions | `datetime64` trong bộ nhớ (`str` ISO `YYYY-MM-DD` khi ghi CSV) | Ngày xảy ra vụ tai nạn (gốc dạng `DD/MM/YYYY`) | Ngày (`YYYY-MM-DD`) | `2024-01-01` – `2024-12-31` (`366` ngày của năm nhuận 2024; `0` thiếu) |
| `time` *(bắt buộc)* | Collisions | `str` | Thời điểm (giờ:phút) xảy ra tai nạn | Giờ:phút (`HH:MM`) | `00:00` – `23:59` (`1.439` mốc phút thực tế; `0` thiếu) |
| `day_of_week` *(bắt buộc)* | Collisions | `int64` | Thứ trong tuần xảy ra tai nạn (chuẩn STATS19: `1` = Chủ nhật .. `7` = Thứ bảy) | Không có (mã phân loại) | `1` – `7` (giữ `int64`, không chuyển `-1` thành `NaN`; `0` thiếu) |
| `collision_severity` *(bắt buộc)* | Collisions | `int64` | Mức độ nghiêm trọng của vụ tai nạn | Không có (mã phân loại) | `1` (*Fatal*), `2` (*Serious*), `3` (*Slight*); `-1` giữ `int64` nếu có (`0` thiếu trên tập 2024) |
| `road_type` *(bắt buộc)* | Collisions | `int64` | Loại đường nơi xảy ra tai nạn | Không có (mã phân loại) | `1` (Vòng xuyến), `2` (Một chiều), `3` (Đường đôi), `6` (Đường đơn 2 chiều), `7` (Đường nhánh), `9` (Không rõ — loại khi so sánh cao/thấp); mã chuẩn còn có `12`, `-1` |
| `vehicle_type` *(bắt buộc)* | Vehicles | `int64` | Loại phương tiện tham gia tai nạn | Không có (mã phân loại) | `22` mã hợp lệ (`1, 2, 3, 4, 5, 8, 9, 10, 11, 16, 17, 18, 19, 20, 21, 22, 23, 33, 90, 97, 98, 99`) + `-1` (`6` ô giữ `int64`) |
| `speed_limit` | Collisions | `float64` (gốc `int64`) | Giới hạn tốc độ cho phép tại đoạn đường xảy ra tai nạn | Dặm/giờ (`mph`) | `20, 30, 40, 50, 60, 70` mph; `3` ô `< 0` (`-1`) đã chuyển sang `NaN` |
| `weather_conditions` | Collisions | `int64` | Điều kiện thời tiết lúc xảy ra tai nạn | Không có (mã phân loại) | `1` – `9` (`1` quang đãng .. `9` không rõ; xem `ma_tra_cuu.json`; `0` thiếu) |
| `light_conditions` | Collisions | `float64` (gốc `int64`) | Điều kiện ánh sáng lúc xảy ra tai nạn | Không có (mã phân loại) | `1` (Ban ngày), `4` (Tối có đèn), `5` (Đèn tắt), `6` (Không đèn), `7` (Không rõ đèn); `15` ô `-1` đã chuyển sang `NaN` |
| `age_of_driver` | Vehicles | `float64` (gốc `int64`) | Tuổi người điều khiển phương tiện | Năm (tuổi) | `1` – `99` tuổi (`>= 0`); `28.622` ô `< 0` (`-1`) đã chuyển sang `NaN` |
| `age_of_vehicle` | Vehicles | `float64` (gốc `int64`) | Tuổi phương tiện tính đến năm xảy ra tai nạn | Năm (tuổi) | `0` – `80` năm; `50.446` ô ngoài ngưỡng (`50.442` ô `< 0` và `4` ô `> 80`) đã chuyển sang `NaN` |
| `generic_make_model` | Vehicles | `str` | Hãng và dòng xe chuẩn hoá (viết hoa, gộp khoảng trắng) | Không có (danh mục) | `729` mẫu xe chuẩn hoá (vd `AUDI Q7`, `NISSAN JUKE`); `52.449` ô `NaN` (`49.193` ô `-1` + `3.256` ô `REDACTED`) |
| `vehicle_reference` | Vehicles | `int64` | Số thứ tự phương tiện trong từng vụ tai nạn (tạo khoá tự nhiên với `collision_index`) | Không có (số thứ tự) | `1` – `964` (`0` thiếu) |

### 4.3. Các cột còn lại từ bảng `Collisions` (35 cột)

| Tên cột | Nguồn | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị / Mã |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `collision_year` | Collisions / Vehicles | `int64` | Năm xảy ra vụ tai nạn | Năm dương lịch | `2024` (`0` thiếu) |
| `collision_ref_no` | Collisions / Vehicles | `str` | Số tham chiếu vụ tai nạn do lực lượng cảnh sát cấp | Không có (định danh) | `100.927` chuỗi (vd `17H100324`; `0` thiếu) |
| `location_easting_osgr` | Collisions | `int64` | Toạ độ Đông theo hệ lưới Quốc gia Anh (OSGB36) | Mét (`OSGR`) | `75.390` – `655.160` m (`0` thiếu) |
| `location_northing_osgr` | Collisions | `int64` | Toạ độ Bắc theo hệ lưới Quốc gia Anh (OSGB36) | Mét (`OSGR`) | `10.211` – `1.162.541` m (`0` thiếu) |
| `longitude` | Collisions | `float64` | Kinh độ địa lý của vị trí vụ tai nạn | Độ (`WGS84`) | `-7,38868°` – `1,75622°` (`0` thiếu; giá trị âm là kinh độ Tây hợp lệ) |
| `latitude` | Collisions | `float64` | Vĩ độ địa lý của vị trí vụ tai nạn | Độ (`WGS84`) | `49,91221°` – `60,34480°` (`0` thiếu) |
| `police_force` | Collisions | `int64` | Mã lực lượng cảnh sát ghi nhận vụ tai nạn | Không có (mã hành chính) | `44` mã cảnh sát trong khoảng `1` – `99` (`0` thiếu) |
| `number_of_vehicles` | Collisions | `int64` | Tổng số phương tiện liên quan trong vụ tai nạn | Xe | `1` – `26` xe (`0` thiếu) |
| `number_of_casualties` | Collisions | `int64` | Tổng số người thương vong trong vụ tai nạn | Người | `1` – `21` người (`0` thiếu) |
| `local_authority_district` | Collisions | `float64` (gốc `int64`) | Mã quận/huyện cũ (đã ngừng thu thập năm 2024, thay bằng mã ONS) | Không có (mã hành chính) | `100%` `NaN` sau làm sạch (`183.514` ô `-1` gốc) |
| `local_authority_ons_district` | Collisions | `str` | Mã quận/huyện theo chuẩn Cục Thống kê Quốc gia Anh (ONS) | Không có (mã hành chính) | `351` mã chuỗi dạng `E06...`, `E09...`, `S12...`, `W06...` (`0` thiếu) |
| `local_authority_highway` | Collisions | `str` | Mã cơ quan quản lý đường bộ địa phương (theo kỳ báo cáo) | Không có (mã hành chính) | `208` mã ONS chuỗi (`0` thiếu) |
| `local_authority_highway_current` | Collisions | `str` | Mã cơ quan quản lý đường bộ địa phương cập nhật theo địa giới hiện hành | Không có (mã hành chính) | `207` mã ONS chuỗi (`0` thiếu) |
| `first_road_class` | Collisions | `int64` | Cấp hạng tuyến đường chính nơi xảy ra tai nạn | Không có (mã phân loại) | `1` (Motorway), `2` (A(M)), `3` (A), `4` (B), `5` (C), `6` (Unclassified) |
| `first_road_number` | Collisions | `int64` | Số hiệu tuyến đường chính | Không có (mã tuyến đường) | `0` – `9.999` (`0` = đường không đánh số / chưa rõ; `0` thiếu) |
| `junction_detail_historic` | Collisions | `float64` (gốc `int64`) | Chi tiết nút giao theo bộ mã STATS19 giai đoạn cũ | Không có (mã phân loại) | `0, 1, 2, 3, 5, 6, 7, 8, 9, 99`; `108.792` ô `NaN` (`59,28%`) |
| `junction_detail` | Collisions | `float64` (gốc `int64`) | Chi tiết nút giao theo bộ mã STATS19 mới cập nhật | Không có (mã phân loại) | `0, 13, 16, 17, 18, 19, 99` (`0` = không tại nút giao); `13.088` ô `NaN` |
| `junction_control` | Collisions | `float64` (gốc `int64`) | Hình thức điều tiết giao thông tại nút giao | Không có (mã phân loại) | `1` (Người điều khiển), `2` (Đèn tín hiệu), `3` (Biển Stop), `4` (Nhường đường/không kiểm soát), `9` (Không rõ); `76.072` ô `NaN` |
| `second_road_class` | Collisions | `float64` (gốc `int64`) | Cấp hạng tuyến đường giao cắt thứ hai (nếu tại nút giao) | Không có (mã phân loại) | `0` – `6`; `20.703` ô `NaN` |
| `second_road_number` | Collisions | `float64` (gốc `int64`) | Số hiệu tuyến đường giao cắt thứ hai | Không có (mã tuyến đường) | `0` – `9.993`; `43.330` ô `NaN` |
| `pedestrian_crossing_human_control_historic` | Collisions | `float64` (gốc `int64`) | Người điều tiết lối sang đường cho người đi bộ (bộ mã cũ) | Không có (mã phân loại) | `0, 1, 2, 9`; `108.237` ô `NaN` (`58,98%`) |
| `pedestrian_crossing_physical_facilities_historic` | Collisions | `float64` (gốc `int64`) | Hạ tầng lối sang đường cho người đi bộ (bộ mã cũ) | Không có (mã phân loại) | `0, 1, 4, 5, 7, 8, 9`; `108.248` ô `NaN` (`58,99%`) |
| `pedestrian_crossing` | Collisions | `float64` (gốc `int64`) | Tình trạng lối sang đường cho người đi bộ trong phạm vi 50 m (bộ mã mới) | Không có (mã phân loại) | `0, 11, 12, 13, 14, 15, 16, 17, 99`; `1.887` ô `NaN` |
| `road_surface_conditions` | Collisions | `float64` (gốc `int64`) | Tình trạng mặt đường (khô, ướt, tuyết, băng, ngập) | Không có (mã phân loại) | `1` (Khô), `2` (Ướt/ẩm), `3` (Tuyết), `4` (Băng giá), `5` (Ngập nước), `9` (Không rõ); `1.226` ô `NaN` |
| `special_conditions_at_site` | Collisions | `float64` (gốc `int64`) | Điều kiện đặc biệt tại hiện trường (thi công, đèn hỏng, dầu loang...) | Không có (mã phân loại) | `0` – `7`, `9`; `108.239` ô `NaN` (`58,98%`) |
| `carriageway_hazards_historic` | Collisions | `float64` (gốc `int64`) | Chướng ngại vật trên mặt đường (bộ mã cũ) | Không có (mã phân loại) | `0, 1, 2, 3, 6, 7, 9`; `108.240` ô `NaN` (`58,98%`) |
| `carriageway_hazards` | Collisions | `float64` (gốc `int64`) | Chướng ngại vật trên mặt đường (bộ mã mới) | Không có (mã phân loại) | `0, 11` – `21, 99`; `772` ô `NaN` |
| `urban_or_rural_area` | Collisions | `int64` | Phân loại khu vực đô thị hay nông thôn | Không có (mã phân loại) | `1` (Đô thị), `2` (Nông thôn), `3` (Chưa phân vùng) |
| `did_police_officer_attend_scene_of_accident` | Collisions | `int64` | Cảnh sát có mặt tại hiện trường hay người dân tự khai báo | Không có (mã phân loại) | `1` (Có mặt), `2` (Không có mặt), `3` (Tự khai báo) |
| `trunk_road_flag` | Collisions | `float64` (gốc `int64`) | Cờ xác định tuyến đường trục quốc gia (Anh và Xứ Wales) | Không có (mã phân loại) | `1` (Đường trục), `2` (Không phải đường trục); `12.335` ô `NaN` (chủ yếu Scotland) |
| `lsoa_of_accident_location` | Collisions | `str` | Mã khu vực thống kê nhỏ (LSOA) của vị trí xảy ra tai nạn | Không có (mã hành chính) | `27.199` mã ONS dạng `E01...`, `W01...`; `7.263` ô `NaN` |
| `enhanced_severity_collision` | Collisions | `float64` (gốc `int64`) | Mức độ nghiêm trọng chi tiết theo hệ thống ghi nhận chấn thương mới (CRASH) | Không có (mã phân loại) | `1, 3, 5, 6, 7`; `75.281` ô `NaN` (`41,02%`) |
| `collision_injury_based` | Collisions | `int64` | Cờ cho biết lực lượng cảnh sát dùng hệ thống phân loại theo chấn thương (IBRS) | Không có (cờ nhị phân) | `0` (Không), `1` (Có) |
| `collision_adjusted_severity_serious` | Collisions | `float64` | Xác suất điều chỉnh vụ tai nạn ở mức chấn thương nặng theo mô hình DfT | Xác suất (`0–1`) | `0,0` – `1,0` (`0` thiếu) |
| `collision_adjusted_severity_slight` | Collisions | `float64` | Xác suất điều chỉnh vụ tai nạn ở mức nhẹ theo mô hình DfT | Xác suất (`0–1`) | `0,0` – `1,0` (`0` thiếu) |

### 4.4. Các cột còn lại từ bảng `Vehicles` (24 cột)

| Tên cột | Nguồn | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị / Mã |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `towing_and_articulation` | Vehicles | `float64` (gốc `int64`) | Tình trạng kéo rơ-moóc hoặc xe khớp nối | Không có (mã phân loại) | `0` (Không kéo) – `5`, `9` (Không rõ); `2.376` ô `NaN` |
| `vehicle_manoeuvre_historic` | Vehicles | `float64` (gốc `int64`) | Thao tác di chuyển của phương tiện trước va chạm (bộ mã cũ) | Không có (mã phân loại) | `1` – `18`, `99`; `110.561` ô `NaN` (`60,25%`) |
| `vehicle_manoeuvre` | Vehicles | `float64` (gốc `int64`) | Thao tác di chuyển của phương tiện trước va chạm (bộ mã mới) | Không có (mã phân loại) | `1` – `15`, `19, 20, 99`; `5.582` ô `NaN` |
| `vehicle_direction_from` | Vehicles | `float64` (gốc `int64`) | Hướng la bàn phương tiện đi tới (8 hướng chính + đứng yên/không rõ) | Không có (mã phương hướng) | `0` (Đứng yên), `1` (Bắc) – `8` (Tây Bắc), `9` (Không rõ); `5.497` ô `NaN` |
| `vehicle_direction_to` | Vehicles | `float64` (gốc `int64`) | Hướng la bàn phương tiện dự định đi về | Không có (mã phương hướng) | `0` – `9`; `5.535` ô `NaN` |
| `vehicle_location_restricted_lane_historic` | Vehicles | `float64` (gốc `int64`) | Vị trí xe đối với làn đường hạn chế (bộ mã cũ) | Không có (mã phân loại) | `0` – `9`, `99`; `108.255` ô `NaN` (`58,99%`) |
| `vehicle_location_restricted_lane` | Vehicles | `float64` (gốc `int64`) | Vị trí xe đối với làn đường hạn chế (làn buýt, làn xe đạp... — bộ mã mới) | Không có (mã phân loại) | `0, 1, 2, 4, 5, 6, 9, 99`; `3.224` ô `NaN` |
| `junction_location` | Vehicles | `float64` (gốc `int64`) | Vị trí phương tiện tương đối so với nút giao lúc va chạm | Không có (mã phân loại) | `0` (Không tại nút giao) – `9`; `1.334` ô `NaN` |
| `skidding_and_overturning` | Vehicles | `float64` (gốc `int64`) | Hiện tượng trượt bánh, lật xe hoặc gập thân rơ-moóc | Không có (mã phân loại) | `0` (Không) – `5`, `9` (Không rõ); `3.148` ô `NaN` |
| `hit_object_in_carriageway` | Vehicles | `float64` (gốc `int64`) | Vật thể trên lòng đường mà phương tiện đâm phải | Không có (mã phân loại) | `0` (Không), `1, 2, 4` – `12, 99`; `3.129` ô `NaN` |
| `vehicle_leaving_carriageway` | Vehicles | `float64` (gốc `int64`) | Tình trạng phương tiện lao ra khỏi lòng đường | Không có (mã phân loại) | `0` (Không) – `9`; `3.152` ô `NaN` |
| `hit_object_off_carriageway` | Vehicles | `float64` (gốc `int64`) | Vật thể ngoài lòng đường mà phương tiện đâm phải (cây, cột đèn, tường...) | Không có (mã phân loại) | `0` (Không) – `11, 99`; `447` ô `NaN` |
| `first_point_of_impact` | Vehicles | `float64` (gốc `int64`) | Vị trí va chạm đầu tiên trên thân phương tiện | Không có (mã phân loại) | `0` (Không va chạm), `1` (Trước), `2` (Sau), `3` (Phải/lề ngoài), `4` (Trái/lề trong), `9` (Không rõ); `3.399` ô `NaN` |
| `vehicle_left_hand_drive` | Vehicles | `float64` (gốc `int64`) | Phương tiện tay lái nghịch (vô-lăng bên trái tại Anh) hay không | Không có (mã phân loại) | `1` (Không), `2` (Có), `9` (Không rõ); `53` ô `NaN` |
| `journey_purpose_of_driver_historic` | Vehicles | `float64` (gốc `int64`) | Mục đích chuyến đi của người lái (bộ mã cũ) | Không có (mã phân loại) | `1, 2, 3, 4, 6`; `109.726` ô `NaN` (`59,79%`) |
| `journey_purpose_of_driver` | Vehicles | `float64` (gốc `int64`) | Mục đích chuyến đi của người lái (bộ mã mới) | Không có (mã phân loại) | `1` (Đang làm việc), `2` (Đi làm), `6` (Không rõ), `7, 8, 9`; `1.639` ô `NaN` |
| `sex_of_driver` | Vehicles | `float64` (gốc `int64`) | Giới tính người điều khiển phương tiện | Không có (mã phân loại) | `1` (Nam), `2` (Nữ), `3` (Không rõ); `3.536` ô `NaN` |
| `age_band_of_driver` | Vehicles | `float64` (gốc `int64`) | Nhóm tuổi người điều khiển phương tiện theo 11 bậc STATS19 | Không có (mã nhóm tuổi) | `1` (`0–5` tuổi) .. `11` (`>= 75` tuổi); `28.622` ô `NaN` |
| `engine_capacity_cc` | Vehicles | `float64` (gốc `int64`) | Dung tích xi-lanh động cơ phương tiện | `cm³` (`cc`) | `25` – `48.000` cc; `54.397` ô `NaN` (`29,64%`) |
| `propulsion_code` | Vehicles | `float64` (gốc `int64`) | Loại nhiên liệu / hệ truyền động (xăng, dầu, điện, hybrid...) | Không có (mã phân loại) | `1, 2, 3, 5, 6, 7, 8, 12`; `50.464` ô `NaN` (`27,50%`) |
| `driver_imd_decile` | Vehicles | `float64` (gốc `int64`) | Thập phân vị Chỉ số Thiếu thốn Đa chiều (IMD) nơi cư trú của người lái | Không có (thứ bậc 1–10) | `1` (Thiếu thốn nhất 10%) – `10` (Ít thiếu thốn nhất 10%); `40.516` ô `NaN` |
| `lsoa_of_driver` | Vehicles | `str` | Mã khu vực thống kê nhỏ (LSOA) nơi cư trú của người lái | Không có (mã hành chính) | `33.463` mã ONS chuỗi; `46.131` ô `NaN` (`25,14%`) |
| `escooter_flag` | Vehicles | `int64` | Cờ xác định phương tiện liên quan có phải xe trượt điện (e-scooter) | Không có (cờ nhị phân) | `0` (Không), `1` (Có) (`0` thiếu) |
| `driver_distance_banding` | Vehicles | `float64` (gốc `int64`) | Khoảng cách từ nơi cư trú của người lái tới hiện trường tai nạn | Nhóm khoảng cách (`km`) | `1` (`<= 5 km`), `2` (`5–10 km`), `3` (`10–20 km`), `4` (`20–100 km`), `5` (`> 100 km`); `40.516` ô `NaN` |
