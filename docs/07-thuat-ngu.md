# Thuật ngữ

## A. Thuật ngữ của dự án

| Từ | Nghĩa |
|---|---|
| **Khung năng lực** | Bộ năng lực, mỗi năng lực mô tả theo 3 level: tên, định nghĩa, dấu chỉ, biểu hiện hành vi từng level |
| **Khung Cốt lõi** | Một bộ duy nhất cho cả công ty; phòng ban không được thêm, bớt, viết lại |
| **Khung Chuyên môn** | Mỗi phòng ban một bộ; phòng ban được giữ, bỏ, thêm năng lực |
| **Khung mẫu** | Khung AI tạo từ tài liệu, trước khi phòng ban tùy chỉnh |
| **Level** | Mức độ năng lực: 1 Thực hiện · 2 Quản trị · 3 Dẫn dắt |
| **Dấu chỉ** | Nhãn cố định mô tả ý nghĩa của từng level |
| **Biểu hiện hành vi** | Câu tổng quát mô tả người ở level đó làm được gì |
| **Tiêu chuẩn hành vi (signals)** | Các hành vi cụ thể dưới mỗi level (3 + 3 + 4). **Ngoài phạm vi MVP** |
| **Năng lực cốt lõi** | Điều mọi nhân viên FTEL phải có, làm ở phòng nào cũng vậy (mã `CL…`) |
| **Năng lực chuyên môn** | Điều cần để làm tốt việc của một phòng ban (mã `CM…`). Thay cho "năng lực vai trò" của mô hình cũ |
| **Thư viện năng lực chuyên môn** | Mọi năng lực chuyên môn đã hoàn tất; hai phòng cùng một năng lực thì dùng chung |
| **Danh mục năng lực** | Danh sách chính thức các năng lực của tổ chức, mỗi cái có tên và mã |
| **Tài liệu tĩnh** | Tài liệu cấp công ty, ít thay đổi: Giá trị văn hóa, Chiến lược |
| **Tài liệu phòng ban** | JD (gộp các vị trí, sau này thêm JD theo vị trí) và KPI của từng phòng |
| **Chẩn đoán** | AI đọc tài liệu và đề xuất: hành động theo level, cụm mơ hồ, thuật ngữ, mục thực chất là cốt lõi, chỗ các nguồn không khớp; quản trị viên xác nhận |
| **Cần rà soát** | Nhãn gắn cho khung đang hiệu lực khi tài liệu nguồn của nó có bản mới |
| **Nhãn nguồn** | Từ văn hóa / Từ chiến lược / Từ JD / Từ KPI / AI bổ sung (mô hình cũ: Từ tài liệu / Từ lời người dùng / AI bổ sung) |
| **Cờ 🚩** | Đánh dấu mục cần người xem kỹ, luôn kèm lý do |
| **Ngưỡng** | Mốc số để quyết định gắn cờ (ví dụ độ giống > 0,6 thì cảnh báo chồng lấn) |
| **Kiểm thử hồi quy** | Mỗi lần đổi model hoặc cách hỏi AI, chạy lại trên bộ mẫu xem có tệ đi không |

## B. Bảng thuật ngữ nội bộ (cho AI đọc trước khi soạn)

Quản trị viên/HR bổ sung dần. Mỗi dòng: từ = nghĩa ngắn gọn, ghi chú cách dùng nếu cần.

| Từ | Nghĩa trong FTEL | Ghi chú |
|---|---|---|
| Cán bộ nguồn | Chương trình đào tạo nhân sự tiềm năng; hoàn thành là tiêu chí bắt buộc để bổ nhiệm Trưởng/Phó phòng | Không hiểu là "nguồn nhân lực" chung |
| Đội nguồn | Nhóm nhân sự tiềm năng đang được phát triển lên quản lý; số đông chưa từng làm quản lý | |
| Địa bàn | Khu vực hoạt động của đơn vị, gắn với quan hệ với chính quyền địa phương | |
| Liên đơn vị | *(cần HR điền: "đơn vị" gồm những cấp nào)* | |
| CBQL | Cán bộ quản lý | |
| *(bổ sung)* | | |
