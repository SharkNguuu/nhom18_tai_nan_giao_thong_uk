# Kết quả thăm dò phân tích dữ liệu tai nạn 2024

Ngày chạy: 2026-12-07; nhánh: `feat/phan-tich-12-commits`

## Cách chạy

Nạp và ghép hai tệp CSV collisions, vehicles năm 2024 bằng `nap_du_lieu`, sau đó tạo `nhom_phuong_tien` tạm trong bộ nhớ từ `vehicle_type` theo danh sách nhóm đang đề xuất. Không sửa hay ghi đè dữ liệu gốc.

Tập ghép có 183.514 dòng phương tiện và 100.927 mã vụ tai nạn. Lần chạy này chưa qua bước làm sạch; cần chạy lại sau khi tích hợp `lam_sach`.

## Khung giờ cao điểm

Khung có nhiều vụ nhất là thứ Sáu, 15:00–16:00, với 1.522 vụ. Mã `day_of_week` trong dữ liệu là `6`.

## Tỷ lệ vụ nghiêm trọng theo nhóm phương tiện đề xuất

Vụ nghiêm trọng gồm mức tử vong hoặc chấn thương nặng (`collision_severity` 1 hoặc 2). Mỗi vụ được đếm một lần trong từng nhóm phương tiện có liên quan.

| Nhóm | Vụ nghiêm trọng / tổng vụ trong nhóm | Tỷ lệ |
|---|---:|---:|
| Mô tô | 5.712 / 16.736 | 34,13% |
| Khác | 1.093 / 3.553 | 30,76% |
| Xe đạp | 3.853 / 15.042 | 25,61% |
| Xe tải/van | 3.435 / 13.992 | 24,55% |
| Xe buýt/khách | 825 / 3.392 | 24,32% |
| Ô tô | 20.134 / 87.080 | 23,12% |
| Không xác định (`-1`) | 0 / 6 | 0,00% |

Đây là tỷ lệ vụ tai nạn nghiêm trọng trong các vụ có nhóm phương tiện đó, không phải rủi ro trên mỗi phương tiện hay tỷ lệ thương vong cá nhân. Một vụ có thể xuất hiện ở nhiều nhóm nếu có nhiều loại xe.

## Mã cần xem lại

- Mã `99` đang được xếp vào “khác”, nhưng quy cách STATS20 2024 định nghĩa đây là loại xe không xác định trong trường hợp người dân tự khai báo. Dữ liệu có 276 dòng xe, thuộc 268 vụ, mang mã này.
- Mã `33` là Personal Powered Transporter. Có 1.354 dòng xe thuộc 1.344 vụ; tỷ lệ nghiêm trọng là 31,55%. Có thể tách thành nhóm riêng để tránh trộn với các loại xe khác.
- Mã `-1` xuất hiện 6 lần trong CSV, nhưng không nằm trong danh sách mã phương tiện của quy cách STATS20 2024. Cần xác nhận ý nghĩa khi tích hợp bước làm sạch.
- Nếu tách mã `33` và chuyển `99` sang nhóm chưa xác định (gộp với `-1`), nhóm “khác” còn các mã `[16, 17, 18, 22, 90]`: 1.955 vụ, tỷ lệ nghiêm trọng 31,30%. Nhóm chưa xác định có 274 vụ, tỷ lệ 22,63%; không nên dùng nhóm này để kết luận nhóm có tỷ lệ thấp nhất.

## Tỷ lệ theo loại đường

Loại đường mã `6` có tỷ lệ cao nhất: 19.659 / 73.618 vụ, tương đương 26,70%. Loại đường mã `9` hiện thấp nhất: 199 / 2.568 vụ, tương đương 7,75%; quy cách STATS20 2024 định nghĩa mã `9` là chưa xác định trong trường hợp người dân tự khai báo. Nếu bỏ mã chưa xác định khỏi so sánh, mức thấp nhất là mã `1` với 16,78%; khoảng chênh giữa cao nhất và thấp nhất là 9,92 điểm phần trăm, thay vì 18,95.

## Kết luận thăm dò

Khung giờ cao điểm và tỷ lệ cao nhất ở nhóm mô tô là các kết quả có thể giải thích được. Nên thống nhất với bước làm sạch cách xử lý mã `99`, `-1`, `33` và loại đường mã `9` trước khi dùng các nhóm cao nhất/thấp nhất trong báo cáo.

Nguồn quy cách mã: [STATS20 2024, loại phương tiện](https://assets.publishing.service.gov.uk/media/68373908e11dd1e85b0cbb24/STATS20_2024_specification.pdf#page=5), [loại đường](https://assets.publishing.service.gov.uk/media/68373908e11dd1e85b0cbb24/STATS20_2024_specification.pdf#page=2).
