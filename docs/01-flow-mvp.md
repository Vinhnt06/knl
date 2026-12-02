# Flow MVP: tool tạo khung năng lực

> Cập nhật 2026-11-25 theo mô hình **tách khung Cốt lõi và khung Chuyên môn**. Chi tiết đầy đủ: `docs/13-khung-cot-loi-va-chuyen-mon.md`.

## 1. Mục tiêu và phạm vi

| | |
|---|---|
| Mục tiêu cuối | Tải tài liệu lên là AI tạo được khung năng lực; người chỉ tùy chỉnh rồi hoàn tất |
| Hai loại khung | **Cốt lõi**: một bộ cho cả công ty · **Chuyên môn**: mỗi phòng ban một bộ |
| Đầu ra | File **7 cột**, mỗi năng lực 3 dòng: Phòng ban · Nhóm · Tên Năng lực · Định nghĩa/Mô tả · Level · Dấu chỉ · Biểu hiện hành vi (mới) |
| AI phải tạo | **Tên năng lực** + Định nghĩa + Biểu hiện hành vi Level 1, 2, 3 |
| Hệ thống điền | Dấu chỉ (L1 Thực hiện · L2 Quản trị · L3 Dẫn dắt) |
| Ngoài phạm vi | 10 tiêu chuẩn hành vi (signals), câu hỏi phỏng vấn, luật "xét đạt AI", level yêu cầu theo vị trí |
| Phân quyền | **Chưa có**: ai cũng làm được mọi việc |
| Ràng buộc | AI chạy nội bộ, không gửi tài liệu ra ngoài |

## 2. Màn hình

Chưa phân quyền nên ai cũng bấm được cả hai vùng.

| Vùng thanh bên | Việc | Mục |
|---|---|---|
| **Quản trị viên** | Chuẩn bị nguồn, tạo khung, cài đặt | Nguồn hiện có · Tạo khung Cốt lõi · Tạo khung Chuyên môn · ▸ Dữ liệu công ty (Phòng ban, Danh mục, Nhật ký) · ▸ Cách AI soạn (Động từ theo Level, Câu hỏi làm rõ, Quy tắc, Thuật ngữ, Khuôn đầu ra) |
| **Người dùng** | Tạo từng năng lực | Tạo năng lực Cốt lõi · Tạo năng lực Chuyên môn |

Hai nhóm ▸ đóng sẵn, bấm mới mở.

## 3. Tài liệu nguồn

| Tài liệu | Cấp | Nuôi khung |
|---|---|---|
| Giá trị văn hóa | Công ty (tài liệu tĩnh) | Cốt lõi |
| Chiến lược | Công ty (theo kỳ) | Cốt lõi + Chuyên môn |
| JD | Phòng ban (gộp các vị trí); sau này thêm JD theo vị trí | Chuyên môn |
| KPI | Phòng ban (theo năm) | Chuyên môn |

Ưu tiên khi mâu thuẫn: **Chiến lược > Văn hóa > KPI > JD**.

## 4. Flow tạo khung (Quản trị viên, cả hai loại khung)

```
1 Tài liệu → 2 Chẩn đoán → (AI tạo) → 3 Chỉnh khung → 4 Hoàn tất → tải file
(không có bước phê duyệt)
```

| | Cốt lõi (một bộ cho cả công ty) | Chuyên môn (mỗi phòng một bộ) |
|---|---|---|
| Tài liệu | Văn hóa, Chiến lược | JD, KPI của phòng, Chiến lược |
| AI tạo khung | 5–8 năng lực | 4–8 năng lực; không trùng Cốt lõi |
| Sau khi hiệu lực | Áp cho mọi nhân viên | Hiệu lực cho phòng; tải 3 kiểu file |

### Người dùng: tạo năng lực (không tạo khung)

```
1 Nhập → 2 Làm rõ → 3 Xác nhận → (AI soạn) → 4 Xem & sửa → 5 Hoàn tất (thêm vào khung, tải file)
```

| | Năng lực Cốt lõi | Năng lực Chuyên môn |
|---|---|---|
| Thêm vào | Khung Cốt lõi, mã CL | Khung của phòng, mã CM |
| Nguồn | Văn hóa, Chiến lược | Chiến lược, KPI, JD của phòng |

- Chưa có khung thì chưa thêm được.
- Hai loại tách biệt, không được trùng tên nhau; trùng trong khung hoặc danh mục cũng bị chặn.

**Chẩn đoán** = AI đọc tài liệu và đề xuất: hành động xếp theo level, cụm mơ hồ, thuật ngữ chuyên môn, mục "thực chất là cốt lõi", chỗ JD / KPI / chiến lược không khớp. Mọi mục được đồng ý sẵn; người dùng chỉ sửa hoặc bỏ mục sai rồi bấm xác nhận.

**Quy tắc cứng:**
- Khung cốt lõi không khác nhau giữa các phòng ban.
- Năng lực chuyên môn không trùng năng lực cốt lõi.
- Hai phòng cùng một năng lực chuyên môn thì dùng chung (một mã, một nội dung). Không được có hai năng lực cùng tên mà khác mã; trùng thì không hoàn tất được khung.

## 5. Học và đo (chạy ngầm)

- Lưu khung, nguồn, kết quả chẩn đoán và lịch sử tùy chỉnh (ai giữ, bỏ, thêm gì, vì sao) để truy vết.
- Năng lực phòng ban hay bỏ hoặc hay thêm → tín hiệu để AI tạo khung mẫu tốt hơn.
- Mỗi lần đổi model hoặc cách hỏi AI: chạy lại trên bộ mẫu (kiểm thử hồi quy).
- Chỉ tiêu: thời gian từ lúc tải tài liệu đến khung được hoàn tất · tỷ lệ năng lực AI tạo được giữ lại.

## 6. Làm sau MVP

- Phân quyền theo vai trò.
- Level yêu cầu theo vị trí ("trưởng nhóm cần Level 2").
- Chiến lược cấp khối hoặc phòng ban (nếu có).
- Nguồn PDF scan, kết nối Google Drive.
- Điểm tin cậy tinh vi, tạo nhiều lần để đo độ ổn định.

## 7. Câu nói với sếp

> Tool đọc tài liệu của công ty và từng phòng ban để tạo sẵn khung năng lực: một khung cốt lõi chung cho cả công ty, và khung chuyên môn riêng từng phòng. Phòng ban chỉ cần giữ, bỏ, thêm năng lực, rồi hoàn tất và tải file. Mọi mục đều ghi nguồn từ tài liệu nào. Bước đầu là chạy thử trên JD và KPI thật của 2–3 phòng để kiểm chứng chất lượng AI nội bộ.
