# Điểm cần sếp chốt và tài liệu cần thu thập

## A. Đã chốt

| Câu hỏi | Trả lời |
|---|---|
| Tool để làm gì | Chỉ soạn khung năng lực |
| Đầu ra | Dạng file, 6 cột: Nhóm · Tên Năng lực · Định nghĩa/Mô tả · Level · Dấu chỉ · Biểu hiện hành vi (mới) |
| Mức tự động | Tùy sức mạnh của tool; mục tiêu cuối là AI tự soạn |
| Nguồn | Người dùng nhập hoặc đưa link; gồm chiến lược, văn hóa, KPI, JD… |
| Thứ tự ưu tiên nguồn | Chiến lược > Văn hóa > KPI > JD > Phỏng vấn (tạm bỏ quy chế bổ nhiệm) |
| Gửi tài liệu nội bộ lên AI bên ngoài | **Không** |
| Ca chính | Năng lực mới; sếp duyệt cuối |
| Phạm vi trước mắt | MVP |
| **Hai loại khung** (2026-11-25) | Tách hẳn **Cốt lõi** (một bộ cho cả công ty, không khác theo phòng ban) và **Chuyên môn** (mỗi phòng ban một bộ, thay "Vai trò"); hai flow riêng. Xem `docs/13` |
| Cách tạo khung | Quản trị viên tải tài liệu → AI chẩn đoán → AI tạo tên năng lực + 3 level; người dùng chỉ giữ, bỏ, thêm |
| Nguồn theo loại khung | Cốt lõi: Văn hóa + Chiến lược · Chuyên môn: JD + KPI + Chiến lược |
| JD | Theo phòng ban (gộp các vị trí); sau này người dùng tự tải thêm JD theo vị trí |
| Người dùng chọn gì khi vào | Phòng ban + vị trí; vị trí tạm chỉ để lọc và hiển thị |
| Phân quyền | Chưa làm; tạm thời ai cũng toàn quyền |
| Level, Dấu chỉ | Vẫn 3 level, Dấu chỉ cố định |
| File đầu ra | **7 cột**, thêm cột Phòng ban cho mọi file; 3 kiểu tải: cốt lõi, chuyên môn, bộ đầy đủ của phòng |
| Cùng năng lực chuyên môn ở nhiều phòng | Dùng chung một năng lực (một mã, một nội dung) |
| Khung cốt lõi áp cho | Mọi nhân viên |

## B. Cần sếp chốt

| # | Câu hỏi | Vì sao quan trọng |
|---|---|---|
| 0 | **Đồng ý thêm cột Phòng ban** (file thành 7 cột)? Ai duyệt khung cốt lõi, ai duyệt khung chuyên môn khi có phân quyền? | Thay khuôn sếp đã đưa; xem `docs/13` mục 14 |
| ~~1~~ | ~~"Năng lực vai trò" có gồm vai trò kiểu FDE?~~ | Đã thay bằng "Năng lực chuyên môn" theo phòng ban |
| ~~2~~ | ~~Năng lực vai trò có đủ 6 cột?~~ | Đã chốt: cả hai loại dùng chung khuôn, 3 level, Dấu chỉ cố định |
| 3 | Ai giữ danh mục và kho nguồn chung, cập nhật theo chu kỳ nào? | Kho nguồn lỗi thời làm sai mọi khung |
| 4 | Ai phê duyệt thêm năng lực mới vào danh mục, ai gán mã? | Mã hiện không nhất quán |
| 5 | Hạ tầng AI nội bộ: có sẵn model hoặc máy chủ GPU không? | Rủi ro kỹ thuật lớn nhất |
| 6 | Chỉ tiêu thành công: giảm thời gian bao nhiêu, tỷ lệ phải sửa tối đa bao nhiêu? | Để chứng minh hiệu quả |
| ~~7~~ | ~~Hướng A (nhập tên năng lực) hay hướng B (tool đề xuất năng lực)?~~ | Đã chốt gần hướng B: tool tạo khung từ JD + KPI của phòng ban |

## C. Câu hỏi cho người đang soạn khung

1. Hiện làm một năng lực mất bao lâu, qua mấy vòng sửa? (baseline)
2. Lấy nội dung từ đâu?
3. Ai duyệt, duyệt theo tiêu chí gì?
4. File "Map" dùng để làm gì? Vì sao chỉ năng lực vai trò được chuyển đổi?
5. Các mã thiếu hoặc trùng (CL04, CL05, VT02, CL08) là do đâu?
6. **Những năng lực nào khó viết nhất và vì sao?** (nguồn ca khó thật cho bộ thử)

## D. Câu hỏi cho IT / an ninh thông tin

1. Có nền tảng AI nội bộ không? Nếu không, ai quyết định đầu tư?
2. Tool đọc tài liệu trên Google Drive có được phép không, hay phải tải file thủ công?
3. Dữ liệu đã ẩn tên hoặc rút gọn có được dùng với AI bên ngoài để thử nghiệm không?

## E. Tài liệu cần xin

| Tài liệu | Dùng để |
|---|---|
| Chiến lược, giá trị văn hóa, KPI (bản chính thức) | Kho nguồn chung |
| JD và KPI của 2–3 phòng ban (bản chính thức) | Nguồn của khung chuyên môn; chạy thử khả thi |
| JD các chức danh quản lý | Chi tiết hành vi |
| Bản cũ của khung (trước "(mới)") và bản nháp bị loại | Biết người duyệt sửa gì, thế nào là "sai" |
| Danh mục năng lực chính thức (nếu có) | Kiểm tra trùng, cấp mã |
| Bộ nguồn gốc đã dùng để viết vài năng lực mẫu | Chạy thử "có nguồn" và so sánh |
| Danh sách thuật ngữ nội bộ | Bảng thuật ngữ cho AI |
