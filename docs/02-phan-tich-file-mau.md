# Phân tích 4 file mẫu

Nguồn: 4 file CSV xuất từ Google Sheets "[CBQL] KHUNG NĂNG LỰC" (CBQL = cán bộ quản lý).

## 1. Bốn file và quan hệ

| File | Nội dung | Ghi chú |
|---|---|---|
| **[Khung] NL Vai trò** | 9 năng lực vai trò (VT01, VT03–VT10), đều dạng "Quản trị X" | Chỉ có: Nhóm, Tên, Level, Biểu hiện hành vi, Tiêu chuẩn hành vi. **Không có** Định nghĩa, Dấu chỉ |
| **[Khung] NL Cốt lõi** | 8 năng lực cốt lõi | Đầy đủ nhất: thêm Định nghĩa, Dấu chỉ, 2 câu hỏi phỏng vấn, cột "xét đạt AI" |
| **Map** | Năng lực cốt lõi, rút gọn cột, 1 câu hỏi chung mỗi năng lực | Có vẻ là bản trung gian để gắn câu hỏi (cần xác nhận) |
| **Kết quả_Đã chuyển đổi** | Năng lực vai trò, mỗi năng lực 1 dòng | Biến đổi cơ học từ file Vai trò: gộp level vào 1 ô, bỏ số thứ tự, đổi sang gạch đầu dòng |

Suy đoán luồng hiện tại (cần xác nhận):

```
Soạn tay (Vai trò, Cốt lõi) → Map (gắn câu hỏi) → Đã chuyển đổi (định dạng nhập hệ thống)
```

## 2. Cấu trúc khung

```
Tên năng lực
 ├─ Level 1 (Thực hiện) → 1 câu biểu hiện hành vi + 3 tiêu chuẩn hành vi
 ├─ Level 2 (Quản trị)  → 1 câu biểu hiện hành vi + 3 tiêu chuẩn hành vi
 └─ Level 3 (Dẫn dắt)   → 1 câu biểu hiện hành vi + 4 tiêu chuẩn hành vi
```

- Tiêu chuẩn hành vi đánh số liên tục 1–10 qua 3 level.
- **Phạm vi MVP chỉ cần:** Nhóm, Tên, Định nghĩa, Level, Dấu chỉ, Biểu hiện hành vi (bỏ tiêu chuẩn hành vi, câu hỏi, xét đạt).

## 3. Phát hiện quan trọng

1. **Dấu chỉ cố định theo level**, giống hệt ở cả 8 năng lực cốt lõi:
   - Level 1: "Thực hiện: Thực hiện tốt trong phạm vi công việc/đội ngũ phụ trách"
   - Level 2: "Quản trị: Chủ động phân tích, tổ chức, xử lý và cải tiến"
   - Level 3: "Dẫn dắt: Thiết lập cách làm, giải quyết vấn đề phức tạp và tạo ảnh hưởng rộng"

   → AI không cần sinh cột này.
2. **Khuôn tiến cấp rõ ràng:** Level 1 làm tốt trong phạm vi · Level 2 chủ động phân tích, xử lý, điều chỉnh · Level 3 thiết lập cơ chế, cải tiến, định hướng đội ngũ.
3. **Định nghĩa** ở nhóm Cốt lõi thường bắt đầu bằng "Khả năng…".
4. Cột "xét đạt AI" cho thấy khung này cũng được dùng để AI chấm câu trả lời ứng viên (ngoài phạm vi MVP).

## 4. Vấn đề chất lượng trong mẫu

| # | Vấn đề | Ví dụ |
|---|---|---|
| 1 | **Mã không nhất quán** | "Quản trị thực thi" mang 3 mã (CL01/02/03); 3 năng lực khác nhau cùng mã CL08; thiếu CL04, CL05, VT02 |
| 2 | **Lặp khuôn giữa các năng lực** | Level 2 của Kinh doanh và Kỹ thuật gần như cùng mẫu "phân tích nguyên nhân → xử lý điểm nghẽn → điều chỉnh theo kết quả thực tế" |
| 3 | **Chồng lấn giữa level** | Quản trị địa bàn: tiêu chuẩn Level 1 "Vận dụng mối quan hệ địa phương…" gần trùng biểu hiện Level 2 |
| 4 | **Lỗi trình bày** | Thiếu dấu chấm, chú thích "(hành vi đơn lẻ)" lẫn trong nội dung, ô merge, tiêu đề cột trống |
| 5 | **Hai nhóm không đồng đều** | Nhóm Vai trò thiếu Định nghĩa và Dấu chỉ |

→ Các vấn đề này được đưa vào bộ kiểm tra tự động (`docs/04`, `scripts/kiem_tra_khung.py`).

## 5. Vai trò của 17 mẫu trong tool

- **Ví dụ cho AI** học khuôn và văn phong.
- **Bộ đo chất lượng:** giấu một năng lực, cho AI soạn lại, so với bản người viết.
- **Căn cứ kiểm tra trùng** khi tạo năng lực mới.

Lưu ý: 17 mẫu phần lớn dạng "Quản trị X" cho cán bộ quản lý, nên AI dễ học lệch về khuôn này với năng lực khác loại.
