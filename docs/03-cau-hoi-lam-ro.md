# Bước 2: Câu hỏi làm rõ

> ⚠️ **Theo mô hình cũ** (người soạn nhập tên một năng lực → AI viết 3 level). Từ 2026-11-25 đã đổi sang tách khung Cốt lõi / Chuyên môn: xem `docs/13-khung-cot-loi-va-chuyen-mon.md`. Tài liệu này sẽ được viết lại hoặc chỉ giữ cho thao tác "Tạo mới".

## Nguyên tắc

- **Chỉ hỏi phần nguồn chưa trả lời.** Nếu mô tả hoặc JD đã nói, bỏ qua và ghi "đã có từ nguồn".
- Cho phép **dán một đoạn mô tả tự do**; AI tự tách thành các ý rồi chỉ hỏi phần thiếu.
- Ngắn, dễ trả lời (1–3 câu mỗi ý), kèm ví dụ gợi ý.
- **Câu bắt buộc** (3, 4, 5: mỗi level một câu) phải do người soạn trả lời, không có nút để AI đề xuất.
- Các câu còn lại có nút **"Để AI đề xuất"**.
- **5 câu chính** + 2 câu tùy chọn; câu chính đang bật luôn được hỏi, giới hạn số câu (mặc định 6, quản trị viên chỉnh được) chỉ cắt bớt câu tùy chọn.
- **Ai cần năng lực này** không còn là câu hỏi: đó là một ô ngắn ở bước 1 (chức danh, cấp quản lý, mảng; không bắt buộc), để AI viết đúng tầm.

## 5 câu chính

| # | Câu hỏi | Dùng để viết | Nếu không trả lời |
|---|---|---|---|
| 1 | **Năng lực này là gì, làm tốt thì được lợi gì?** Trả lời trong 1–2 câu | Định nghĩa | AI đề xuất |
| 2 | **Ranh giới:** khác gì và dễ nhầm với năng lực nào? (hệ thống gợi ý năng lực gần giống) | Định nghĩa, tránh trùng | AI so với năng lực gần nhất |
| 3 | **Việc hằng ngày:** người làm tốt thường làm những việc gì? (1–3 việc) | Level 1 | **Bắt buộc** — không soạn |
| 4 | **Người giỏi:** khi gặp trở ngại hoặc bị chậm, họ xử lý thế nào? | Level 2 | **Bắt buộc** — không soạn |
| 5 | **Người dẫn dắt:** làm được gì mà người khác chưa làm được? | Level 3 | **Bắt buộc** — không soạn |

## 2 câu tùy chọn

| # | Câu hỏi | Dùng để |
|---|---|---|
| 6 | Có người hoặc đơn vị đang làm tốt không? Họ khác ở điểm nào? | Lấy tình huống thực |
| 7 | *(Nhóm Vai trò)* Mảng này đo thành công bằng gì, làm việc với những bên nào? | Level 2, 3 cho năng lực vai trò |

## Xác nhận hiểu (bước 3 của flow người dùng)

Sau khi đủ ý, AI tóm tắt và người dùng chốt trước khi soạn:

```
"Năng lực này là …
 Không bao gồm / khác [năng lực gần] ở chỗ …
 Mức cao nhất là …
 Đúng chưa?"   [Đúng]  [Sửa]
```

## Ví dụ minh họa (giả định, không phải dữ liệu FTEL)

Năng lực mới: **"Triển khai giải pháp tại khách hàng"**, nhóm Vai trò, không có nguồn.

| Câu | Trả lời mẫu | Dùng cho |
|---|---|---|
| 1 | Đưa sản phẩm vào dùng thật ở khách hàng và tùy chỉnh cho khớp bài toán của họ; làm tốt thì khách dùng được sản phẩm thật, phản hồi về đội sản phẩm nhanh | Định nghĩa |
| 2 | Không trùng. Khác Quản trị dự án ở chỗ trực tiếp chỉnh giải pháp, không chỉ quản tiến độ | Định nghĩa |
| 3 | Làm việc cùng khách, cài đặt, chỉnh cấu hình, xử lý lỗi tại chỗ | Level 1 |
| 4 | Tìm nguyên nhân gốc rồi sửa | Level 2 |
| 5 | Biến cách làm thành quy trình dùng lại được cho cả đội | Level 3 |

Tóm tắt để xác nhận:

> Năng lực này là đưa sản phẩm vào dùng thật tại khách và tùy chỉnh theo bài toán. Khác Quản trị dự án ở chỗ tự tay chỉnh giải pháp, không chỉ quản tiến độ. Mức cao nhất là biến cách làm thành quy trình dùng lại được. Đúng chưa?

## Khi người dùng không trả lời được

Nếu thiếu **một câu bắt buộc** (3, 4, 5), hoặc bỏ trống **từ 2 câu chính** trở lên: tool **không soạn**, báo "Chưa đủ thông tin để soạn khung đáng tin. Cần: …" và gợi ý người có thể trả lời (chuyên gia mảng, người đề xuất năng lực).
