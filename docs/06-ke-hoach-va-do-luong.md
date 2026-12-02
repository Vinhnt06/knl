# Kế hoạch thực hiện và đo lường

## 1. Thứ tự thực hiện

### P0 — Trước khi xây

| # | Việc | Trạng thái |
|---|---|---|
| 1 | **Chạy thử khả thi:** AI nội bộ soạn lại 3–4 năng lực từ 17 mẫu (giấu bản gốc), so với bản người viết | Chờ hạ tầng AI nội bộ |
| 2 | Bộ kiểm tra tự động: cấu trúc, động từ cấp độ, từ mơ hồ, chồng lấn, lặp khuôn | **Đã có** — `scripts/kiem_tra_khung.py` |
| 3 | Cờ kèm lý do + nhãn nguồn 3 loại | Đã thiết kế (`docs/04`) |
| 4 | Soạn lại từng phần + sửa bằng lệnh ngắn | Thiết kế |

### P1 — Cùng MVP

5. Dùng 17 mẫu làm ví dụ cho AI + bảng thuật ngữ nội bộ
6. Dán mô tả tự do, AI tự tách ý (`docs/03`)
7. Bộ kiểm thử hồi quy trên 17 mẫu
8. Chỉ tiêu thành công + phản hồi 1 chạm "ổn / chưa"

### P2 — Sau MVP

9. Nhập nhiều năng lực + kiểm tra nhất quán cả bộ
10. Cập nhật khung cũ khi chiến lược đổi
11. Nguồn PDF scan, kết nối Google Drive
12. Biến thể theo đơn vị; điểm tin cậy tinh vi

## 2. Phép thử khả thi (P0-1)

1. Chọn 3–4 năng lực từ 17 mẫu, gồm cả Cốt lõi và Vai trò.
2. Với mỗi năng lực, cho AI **chỉ tên + nhóm** (và nếu có, tài liệu gốc đã dùng).
3. AI soạn Định nghĩa + 3 Biểu hiện hành vi.
4. Chạy `scripts/kiem_tra_khung.py` cho kết quả.
5. Người soạn khung chấm từng mục: **Dùng được / Sửa nhẹ / Viết lại**.
6. Ghi lại thời gian.

Kết luận đi tiếp nếu (đề xuất, chốt cùng sếp): ≥ 70% mục "Dùng được" hoặc "Sửa nhẹ", không mục nào sai nghĩa nghiêm trọng.

## 3. Bộ ca thử (15–20 ca)

| Loại ca | Số lượng gợi ý | Ví dụ |
|---|---|---|
| Năng lực có sẵn (giấu bản gốc) | 5–6 | Từ 17 mẫu |
| Năng lực mới, có nguồn | 3–4 | Có JD hoặc mô tả |
| Năng lực mới, không nguồn | 3 | Chỉ có câu trả lời bước 2 |
| Tên mơ hồ hoặc quá rộng | 2 | "Tư duy", "Chủ động" |
| Gần giống năng lực đã có | 2 | Để thử bước kiểm tra gần giống |
| Chuyên môn sâu | 2 | Tài chính, kỹ thuật chuyên sâu |
| Ca khó do người soạn khung kể | 2–3 | Hỏi trực tiếp |

Ghi cho mỗi ca: đạt / không đạt, hỏng ở bước nào, vì sao.

## 4. Chỉ tiêu theo dõi

| Chỉ tiêu | Cách đo |
|---|---|
| Thời gian soạn một khung | Từ lúc nhập đến lúc xuất; so với baseline làm tay |
| Tỷ lệ nội dung phải sửa | Số mục bị sửa / tổng số mục |
| Tỷ lệ bỏ sót | Mục không bị gắn cờ nhưng vẫn bị sửa |
| Tỷ lệ gắn cờ | Quá cao thì người duyệt mệt, quá thấp thì dễ lọt lỗi |
| Số vòng sửa trước khi sếp duyệt | Đếm |

