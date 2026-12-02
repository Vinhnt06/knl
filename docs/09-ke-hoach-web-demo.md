# Kế hoạch làm web demo

> **Lưu ý:** đây là kế hoạch ban đầu với 9 màn, không còn cập nhật. Flow đang dùng là **5 bước**; xem `docs/11-flow-nguoi-dung.md`.

## 1. Mục tiêu

Cho sếp **bấm thử** flow soạn khung năng lực mới trong 3–5 phút, thấy được:
- Người dùng chỉ làm vài thao tác.
- AI hỏi lại khi thiếu thông tin và xác nhận hiểu trước khi soạn.
- Kết quả có nhãn nguồn và cờ 🚩 kèm lý do.
- Người sửa được, sếp duyệt, xuất ra đúng file 6 cột.

**Không** nhằm chứng minh chất lượng AI. Toàn bộ nội dung là mẫu cố định theo `docs/08-kich-ban-demo.md`.

## 2. Phạm vi

| Có trong demo | Không có |
|---|---|
| 9 màn theo kịch bản | AI thật, gọi API |
| Ô nhập sửa được, nút chọn | Đăng nhập, phân quyền |
| Sửa trực tiếp câu trong bảng kết quả | Lưu dữ liệu lên server |
| Lệnh sửa ngắn (trả về câu mẫu) | Đọc file / link nguồn thật |
| Tải file CSV thật (6 cột, mở được bằng Excel) | Màn quản trị viên |
| Nút "Làm lại từ đầu" | Nhiều năng lực cùng lúc |

## 3. Công nghệ đề xuất

**Một file HTML duy nhất** (HTML + CSS + JavaScript thuần), không cần cài đặt, không gọi dịch vụ ngoài.

Lý do:
- Mở bằng trình duyệt là chạy, gửi sếp dễ (đính kèm hoặc mở trên máy).
- Chạy offline, không có dữ liệu nào rời máy → hợp chính sách dữ liệu.
- Đủ cho mục đích trải nghiệm; không tốn công dựng hạ tầng.

Phương án khác (nếu muốn phát triển tiếp thành sản phẩm): React + Vite. Tốn công hơn, chỉ nên chọn khi đã chốt sẽ xây thật trên nền này.

## 4. Bố cục giao diện

```
┌──────────────────────────────────────────────────────────────┐
│ Soạn khung năng lực                    [DEMO · nội dung mẫu] │
├──────────────────────────────────────────────────────────────┤
│ ①Nhập ─ ②Kiểm tra ─ ③Làm rõ ─ ④Xác nhận ─ ⑤Soạn ─ ⑥Kết quả  │
│        ─ ⑦Sửa ─ ⑧Duyệt ─ ⑨Xuất                               │
├──────────────────────────────────────────────┬───────────────┤
│                                              │ Bước này:     │
│         NỘI DUNG MÀN HIỆN TẠI                │ 👤 Ai làm     │
│                                              │ 🤖 Hệ thống   │
│                                              │    làm gì     │
├──────────────────────────────────────────────┴───────────────┤
│ [Quay lại]                                      [Tiếp tục →] │
└──────────────────────────────────────────────────────────────┘
```

- **Thanh bước** ở trên: biết đang ở đâu trong flow.
- **Khung giải thích** bên phải: mỗi màn có 2–3 dòng "ai làm gì, vì sao" — giúp sếp hiểu flow mà không cần người thuyết minh. Có thể ẩn đi.
- Trên điện thoại: khung giải thích chuyển xuống dưới.

## 5. Chi tiết 9 màn

| # | Màn | Thành phần | Tương tác thật |
|---|---|---|---|
| 1 | Nhập | Ô tên, chọn nhóm, ô mô tả, ô nguồn (giả lập), tick kho nguồn chung | Sửa được; nút "Điền mẫu" |
| 2 | Kiểm tra | Thẻ "gần giống Quản trị thực thi 33%", thẻ kho nguồn | Chọn [Vẫn tạo mới] / [Dùng năng lực cũ] (nhánh này hiện thông báo kết thúc) |
| 3 | Làm rõ | "Mình đã hiểu…", 3 câu hỏi với trả lời mẫu | Sửa câu trả lời; nút "Để AI đề xuất" đổi ô thành nhãn "AI bổ sung" |
| 4 | Xác nhận hiểu | Đoạn tóm tắt 3 gạch | [Đúng, soạn đi] / [Sửa lại] (quay về màn 3) |
| 5 | Đang soạn | 5 dòng tiến trình hiện lần lượt (~3 giây) | Tự chuyển sang màn 6 |
| 6 | Kết quả | Bảng Định nghĩa + 3 level, cột Dấu chỉ, nhãn nguồn, ✅/🚩, báo cáo chất lượng | Bấm vào 🚩 xem lý do; sửa trực tiếp ô chữ |
| 7 | Sửa | Ô lệnh ngắn + gợi ý sẵn "Bỏ phần công cụ, làm Level 3 cụ thể hơn" | Gửi lệnh → Level 3 thay bằng câu mẫu mới, 🚩 thành ✅ |
| 8 | Sếp duyệt | Nút "Gửi sếp duyệt" → trạng thái chờ → "Sếp đã duyệt" + ghi chú | Chỉ bật khi không còn 🚩 |
| 9 | Xuất | Xem trước bảng 6 cột, thông báo đã thêm danh mục VD01 | **Tải CSV thật**; [Soạn năng lực khác] |

Quy tắc trải nghiệm:
- Nút "Gửi sếp duyệt" **khóa** khi còn 🚩 → thể hiện vai trò người duyệt.
- Câu người dùng sửa ở màn 6 được giữ nguyên khi xuất file.

## 6. Dữ liệu mẫu

Đặt trong một khối dữ liệu ở đầu file để dễ đổi kịch bản:
- Đầu vào mẫu (màn 1), năng lực gần giống (màn 2), câu hỏi + trả lời mẫu (màn 3), tóm tắt (màn 4).
- Kết quả: Định nghĩa, 3 Biểu hiện hành vi, nhãn nguồn, cờ + lý do.
- Câu Level 3 sau khi sửa (màn 7), ghi chú của sếp (màn 8).
- Dấu chỉ lấy đúng theo `config/quy-tac.json`.

Mở rộng nếu cần: thêm kịch bản thứ hai (ví dụ người dùng không trả lời được → tool từ chối soạn), chọn kịch bản ở màn đầu.

## 7. Các bước thực hiện

| Bước | Việc | Kết quả |
|---|---|---|
| 1 | Khung trang: tiêu đề, nhãn DEMO, thanh bước, khung giải thích, nút điều hướng | Bấm qua lại 9 màn trống |
| 2 | Màn 1–4 (nhập, kiểm tra, làm rõ, xác nhận) | Đi được tới "Đúng, soạn đi" |
| 3 | Màn 5–7 (đang soạn, kết quả, sửa) | Thấy 🚩, sửa được, cờ biến mất |
| 4 | Màn 8–9 (duyệt, xuất) + tải CSV | File tải về đúng 6 cột |
| 5 | Hoàn thiện: làm lại từ đầu, giao diện điện thoại, chế độ tối/sáng, chữ tiếng Việt | Demo trơn tru |
| 6 | Kiểm thử (mục 8) | Sẵn sàng trình sếp |

## 8. Kiểm thử và nghiệm thu

- [ ] Đi hết 9 màn không lỗi, mất dưới 5 phút.
- [ ] Nhánh "Dùng năng lực cũ" và "Sửa lại" hoạt động.
- [ ] "Gửi sếp duyệt" bị khóa khi còn 🚩.
- [ ] Câu sửa tay ở màn 6 xuất hiện trong file CSV.
- [ ] File CSV mở bằng Excel không lỗi font tiếng Việt.
- [ ] File CSV **qua được** `scripts/kiem_tra_khung.py` (0 lỗi).
- [ ] Hiển thị ổn trên laptop và điện thoại.
- [ ] Không có yêu cầu mạng nào khi chạy (kiểm tra trong trình duyệt).

## 9. Rủi ro

| Rủi ro | Cách xử lý |
|---|---|
| Sếp tưởng AI đã chạy thật | Nhãn "DEMO · nội dung mẫu" luôn hiện; câu mở đầu khi trình bày |
| Demo trông "quá dễ", che mất phần khó | Khung giải thích nêu rõ chỗ nào cần AI nội bộ và người duyệt |
| Phạm vi phình ra | Giữ đúng 9 màn; ý mới ghi vào danh sách làm sau |

## 10. Cần chốt trước khi làm

1. Một file HTML (đề xuất) hay React + Vite?
2. Có cần khung giải thích bên phải không, hay chỉ giao diện người dùng thuần?
3. Một kịch bản hay thêm kịch bản thứ hai (từ chối soạn khi thiếu thông tin)?
4. Demo chạy trên máy anh/chị khi trình bày, hay cần gửi file/link cho sếp tự mở?
