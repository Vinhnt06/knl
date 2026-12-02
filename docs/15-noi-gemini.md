# Luật và lệnh để nối Gemini

> Viết 2026-11-27. Web demo đã dựng sẵn lệnh cho từng việc AI làm; chưa gọi AI thật.
> Web tự dựng lệnh từ cấu hình **Quy tắc AI** (xem ở **Quy tắc AI → Lệnh gửi AI**). `config/ai-rules.json` chỉ là bản chụp để tham khảo, máy chủ không đọc file này.

## 1. Điều kiện trước khi nối

- **Khóa API chỉ để ở máy chủ trung gian**, không để trong `demo/index.html` hay bất kỳ trang web nào.
- **Chưa được duyệt thì chỉ gửi dữ liệu giả.** Câu hỏi "tài liệu nội bộ có được gửi lên Gemini không" vẫn chưa có câu trả lời.
- Gói free chỉ hợp để chạy thử.

## 2. Cách chạy

```
Web ──(lệnh: luật + dữ liệu + khuôn JSON)──▶ Máy chủ ──(thêm khóa API)──▶ Gemini
 ▲                                              │
 └──────────(JSON kết quả)─────────────────────┘
Web kiểm lại bằng chính luật đó; sai thì yêu cầu làm lại
```

Trong web, hàm `promptFor(việc, dữ_liệu)` trả về `{ system, input, schema }`. Máy chủ gửi `system` làm lệnh hệ thống, `input` làm nội dung, và yêu cầu Gemini trả JSON theo `schema`.

## 3. Bốn việc AI làm

| Việc | Khi nào | AI trả về |
|---|---|---|
| `analyze` | Bước 2, sau khi chọn nguồn | Level của từng việc trong JD kèm lý do; tối đa N câu hỏi chỉ về chỗ còn thiếu, mỗi câu gắn vị trí hoặc giá trị trong nguồn |
| `draft` | Bấm Soạn khung | Danh sách năng lực: tên, định nghĩa, 3 level, ý nguồn đã dùng (`from`), level phải suy ra (`inferredLevels`) |
| `regen` | Bấm Gen lại ở một năng lực | Chỉ phần được chọn, viết theo yêu cầu người dùng; `note` nếu yêu cầu trái luật |
| `more` | Bấm Gen thêm | Tối đa 5 năng lực còn thiếu, kèm lý do và nguồn |

## 4. Luật bắt buộc trong mọi lệnh

Lấy từ cấu hình **Quy tắc AI**; quản trị viên đổi ở web là lệnh đổi theo.

1. File đúng **6 cột**: Nhóm, Tên Năng lực, Định nghĩa/Mô tả, Level, Dấu chỉ, Biểu hiện hành vi (mới). Mỗi năng lực đúng 3 level.
2. Phân biệt 3 level theo Dấu chỉ, phạm vi và **động từ của từng level**.
3. **Cấm từ mơ hồ** (danh sách ở Chất lượng câu chữ).
4. Level 1 không dùng động từ cấp cao.
5. Định nghĩa bắt đầu bằng "Khả năng"; mỗi biểu hiện 6–60 từ, kết thúc bằng dấu chấm.
6. Hai level liền kề không giống nhau quá ngưỡng.
7. MECE: không trùng ý; mỗi ý nguồn cần phủ nằm trong `from` của ít nhất một năng lực.
8. Chỉ dùng dữ liệu được gửi; chỗ suy ra phải đánh dấu.
9. Thuật ngữ nội bộ (nếu có nghĩa).
10. Chỉ trả về khung. Không tạo năng lực từ tiêu đề mục, thông tin chung, yêu cầu ứng viên, quyền lợi; khi nối, web chỉ gửi dòng đã qua lọc (`contentLines`) và AI vẫn phải tự bỏ qua phần lọt lưới.

## 5. Kiểm lại sau khi AI trả về

Web dùng đúng các hàm kiểm tra đang có, không tin kết quả AI:

| Kiểm | Hàm trong web | Sai thì |
|---|---|---|
| Đủ tên, định nghĩa, 3 level | `hasEmpty` | Yêu cầu làm lại |
| Từ mơ hồ | `vagueOf` | Chặn, yêu cầu làm lại |
| Độ dài, dấu chấm, động từ cấp cao, chồng lấn | `itemIssues` | Gắn cờ cho người dùng |
| Trùng ý trong khung và với Cốt lõi | `pairs` | Hiện ở mục Không trùng |
| Ý nguồn chưa phủ | `openGaps` | Hiện ở mục Không sót |

Câu hỏi của `analyze`: AI tự chọn nhưng máy chủ và web **cắt bớt nếu vượt số tối đa** quản trị viên đặt, bỏ câu trùng.

Đề xuất: làm lại tối đa 2 lần, rồi hiện kết quả kèm cờ để người dùng sửa.

## 6. Chỗ thay trong code khi nối

| Hiện tại (giả lập) | Thay bằng |
|---|---|
| `analysis()` xếp level theo động từ, câu hỏi theo mẫu | Gọi `analyze`, giữ mẫu làm gợi ý văn phong |
| `generate()` lấy từ kho mẫu và khuôn câu | Gọi `draft` |
| `regenWith()` hiểu "ngắn gọn", "tập trung vào …" | Gọi `regen` với nguyên văn yêu cầu |
| `moreCandidates()` | Gọi `more` |

Giao diện, kiểm tra, lưu phiên bản, xuất file giữ nguyên.
