# Quy tắc chất lượng: kiểm tra, nhãn nguồn, gắn cờ

> Từ 2026-11-25: quy tắc cho từng câu vẫn dùng cho cả khung Cốt lõi và Chuyên môn. Bộ động từ và từ mơ hồ dưới đây là **bộ mặc định**; chẩn đoán tài liệu bổ sung riêng cho từng phòng ban. Nhãn nguồn và cờ theo mô hình mới: `docs/13` mục 5, 6, 8.

Các con số và danh sách bên dưới nằm trong `config/quy-tac.json`, quản trị viên chỉnh được. Script `scripts/kiem_tra_khung.py` thực hiện các kiểm tra đánh dấu **[script]**.

## 1. Kiểm tra cấu trúc [script] — lỗi (bắt buộc sửa)

- Đủ 7 cột: Phòng ban · Nhóm · Tên Năng lực · Định nghĩa/Mô tả · Level · Dấu chỉ · Biểu hiện hành vi (mới). File 6 cột cũ (thiếu Phòng ban) chỉ bị cảnh báo.
- Năng lực Cốt lõi ghi Phòng ban là "Toàn công ty"; năng lực Chuyên môn ghi tên phòng, không ghi "Toàn công ty".
- Năng lực Chuyên môn không trùng tên năng lực Cốt lõi (trong file và so với bộ mẫu).
- Mỗi năng lực đúng 3 dòng, thứ tự Level 1 → 2 → 3.
- Dòng đầu mỗi năng lực có Phòng ban, Nhóm, Tên, Định nghĩa; các dòng sau để trống 4 cột này.
- Dấu chỉ đúng nội dung cố định của từng level.
- Biểu hiện hành vi không trống.
- Không trùng tên năng lực trong cùng phòng ban (một năng lực Chuyên môn dùng chung được xuất hiện ở nhiều phòng).

## 2. Kiểm tra nội dung [script] — cảnh báo (người duyệt xem)

| Kiểm tra | Cách làm |
|---|---|
| **Độ dài** biểu hiện | Từ 6 đến 60 từ |
| **Kết thúc câu** | Có dấu chấm |
| **Động từ đúng cấp độ** (gợi ý) | Mỗi level nên có ít nhất một động từ trong bộ động từ của level đó. Trên web chỉ gợi ý, **không gắn cờ, không chặn** (chốt 2026-11-26) |
| **Level 1 không dùng động từ cấp cao** | Ví dụ "thiết lập", "dẫn dắt", "định hướng" xuất hiện ở Level 1 → cảnh báo |
| **Từ mơ hồ** | "xuất sắc", "hiểu biết sâu sắc", "tốt nhất"… → cảnh báo |
| **Chồng lấn level kề** | Độ giống từ ngữ giữa hai level liền kề vượt ngưỡng (mặc định 0,6) |
| **Lặp khuôn năng lực khác** | Cùng level, giống năng lực khác (trong file hoặc bộ mẫu) vượt ngưỡng (mặc định 0,7) |
| **Nhóm hợp lệ** | Bắt đầu bằng "NL Cốt lõi" hoặc "NL Vai trò" |
| **Văn phong định nghĩa** | Nên bắt đầu bằng "Khả năng…" (gợi ý, không bắt buộc) |

### Bộ động từ theo cấp độ (rút từ 17 mẫu)

| Level | Động từ đặc trưng |
|---|---|
| 1 – Thực hiện | xác định, theo dõi, tổ chức, kiểm soát, thực hiện, nắm bắt, ghi nhận, hỗ trợ, sử dụng, áp dụng, lựa chọn, hiểu, thích nghi |
| 2 – Quản trị | phân tích, chủ động, xử lý, điều chỉnh, đánh giá, điều phối, kết hợp, lập kế hoạch, cải thiện |
| 3 – Dẫn dắt | thiết lập, dẫn dắt, xây dựng, cải tiến, định hướng, dự báo, chuẩn hóa, nhận diện sớm, phòng ngừa, khởi xướng, tối ưu |

## 3. Kiểm tra cần người hoặc AI (chưa tự động trong MVP)

- Định nghĩa có khớp với 3 biểu hiện không.
- Level có tăng dần về **phạm vi ảnh hưởng** (bản thân → đội ngũ → tổ chức) không.
- Dùng đúng thuật ngữ nội bộ (`docs/07-thuat-ngu.md`).
- Nội dung có bám đúng nguồn được trích không.

## 4. Nhãn nguồn cho từng mục

| Nhãn | Nghĩa |
|---|---|
| **Từ tài liệu** | Có đoạn trích từ nguồn (chiến lược, văn hóa, KPI, JD…), ghi mã đoạn |
| **Từ lời người dùng** | Dựa trên câu trả lời ở bước 2 — phản ánh góc nhìn người nhập, không tự động là "đúng" |
| **AI bổ sung** | Không có nguồn, AI viết theo khuôn chung → luôn gắn cờ |

## 5. Quy tắc gắn cờ 🚩 (MVP, đơn giản)

Một mục bị gắn cờ khi có **ít nhất một** điều sau, và cờ luôn kèm lý do bằng chữ:

1. Nhãn là "AI bổ sung".
2. Có cảnh báo từ kiểm tra nội dung (mục 2), trừ "Động từ đúng cấp độ" vì mục đó chỉ là gợi ý.
3. Tự sửa hết 3 vòng vẫn còn lỗi.
4. Nguồn mâu thuẫn (ghi rõ hai nguồn nào).

Ví dụ lý do: *"Level 2 không có nguồn nào nhắc tới; AI viết theo khuôn chung."*

Điểm tin cậy dạng số và ngưỡng (cao / trung bình / thấp) để **sau MVP**, khi đã có dữ liệu để hiệu chỉnh.

## 6. Thứ tự ưu tiên khi nguồn mâu thuẫn

**Chiến lược > Giá trị văn hóa > KPI/OKR > JD > Phỏng vấn, ghi chú > Khung cũ** (khung cũ chỉ để so sánh).

Nguồn cấp cao thắng; nguồn cấp thấp vẫn được dùng để bổ sung chi tiết hành vi cho Level 1, 2.
