# Vai trò Quản trị viên (QTV)

> ⚠️ **Theo mô hình cũ** (người soạn nhập tên một năng lực → AI viết 3 level). Từ 2026-11-25 đã đổi sang tách khung Cốt lõi / Chuyên môn: xem `docs/13-khung-cot-loi-va-chuyen-mon.md`. Tài liệu này sẽ được viết lại hoặc chỉ giữ cho thao tác "Tạo mới". Demo tương ứng: `demo/mo-hinh-cu.html`.

QTV là người **cài đặt một lần và giữ cho tool chạy đúng**. QTV không soạn từng khung; QTV quyết định tool soạn khung *dựa trên cái gì*.

## 1. QTV làm gì và ảnh hưởng tới người soạn ra sao

| Khu quản trị | QTV làm | Ảnh hưởng trực tiếp tới flow người soạn |
|---|---|---|
| **Tổng quan** | Xem danh sách thiết lập còn thiếu, việc cần làm, số liệu | — |
| **Danh mục năng lực** | Thêm, sửa, xóa, công nhận năng lực; sửa mã trùng / sai nhóm | Bước 1: báo trùng, gần giống ngay khi gõ; năng lực thêm mới ở trạng thái *Chờ soạn khung* thì người soạn soạn đúng tên sẽ dùng mã đó. Bước 5: khi sếp duyệt thì cấp mã tự động, năng lực mới vào trạng thái *Thử nghiệm* chờ QTV công nhận |
| **Khuôn đầu ra** | Sửa nội dung Dấu chỉ của 3 level (6 cột cố định) | Cột Dấu chỉ trong kết quả và file xuất |
| **Kho nguồn chung** | Tải nguồn (Chiến lược, Văn hóa, KPI…), đặt hạn hiệu lực, bật/tắt, sắp **thứ tự ưu tiên** | Bước 1: nguồn nào được đọc, cảnh báo nguồn sắp hết hạn. Kết quả: nhãn "Từ tài liệu" |
| **Quy tắc chất lượng** | Bộ động từ theo level, từ mơ hồ, ngưỡng độ dài, ngưỡng chồng lấn; thử quy tắc trên câu bất kỳ | Bước 4: mục nào bị gắn cờ và lý do |
| **Câu hỏi làm rõ** | Bật/tắt, sửa câu hỏi (ba câu bắt buộc chỉ sửa chữ, không tắt được); giới hạn số câu (chỉ cắt câu tùy chọn) | Bước 2: người soạn được hỏi những câu nào |
| **Thuật ngữ nội bộ** | Thêm/sửa từ riêng của công ty | Bước 4: phát hiện thuật ngữ, cảnh báo nếu chưa có nghĩa |
| **Nhật ký** | Xem ai đổi gì, khi nào | Truy vết |

## 2. Flow của QTV

```
Lần đầu (thiết lập)
  1. Danh mục: nhập danh sách năng lực hiện có → sửa mã trùng
  2. Kho nguồn: tải Chiến lược, Văn hóa, KPI → đặt hạn → sắp thứ tự ưu tiên
  3. Khuôn đầu ra, Quy tắc, Câu hỏi, Thuật ngữ: kiểm tra mặc định, chỉnh nếu cần
  4. Tổng quan: tất cả mục "Sẵn sàng" → mở cho người soạn dùng

Định kỳ (vận hành)
  • Công nhận năng lực mới ở trạng thái Thử nghiệm (sau khi sếp duyệt)
  • Cập nhật nguồn sắp hết hạn
  • Xem số liệu → điều chỉnh quy tắc, câu hỏi
```

## 3. Trong web demo

- Nút chuyển vai trò ở thanh trên: **Người soạn khung** / **Quản trị viên**.
- Mọi thay đổi của QTV được lưu trong trình duyệt (chỉ trên máy đó) và **áp dụng ngay** cho flow người soạn. Nút "Khôi phục dữ liệu mẫu" đưa về ban đầu.
- Ví dụ thử nhanh:
  - Sửa chữ câu hỏi "Người làm tốt năng lực này thường làm gì hằng ngày?" → người soạn thấy câu mới ở bước 2. Câu này bắt buộc nên công tắc bị khóa.
  - Thêm "kiểm soát" vào danh sách từ mơ hồ → Level 1 của kết quả bị gắn cờ.
  - Tắt nguồn Chiến lược → Level 2 không còn nhãn "Từ tài liệu".
  - Soạn xong một khung → năng lực mới xuất hiện trong Danh mục với trạng thái Thử nghiệm, QTV bấm "Công nhận".
- Số liệu ở Tổng quan là **số minh họa**.
- Mỗi mục quản trị có một dòng **"Ảnh hưởng tới người soạn"** và nút **Xem thử** — bấm là nhảy sang đúng bước của người soạn để thấy tác động.

## 4. Thiết lập nào thật sự tác động trong demo

| Mục | Tác động thật | Chỉ mang tính hình thức |
|---|---|---|
| Danh mục | Chặn trùng tên, báo gần giống, cho soạn mục Chờ soạn khung, cấp mã, năng lực mới vào danh mục | — |
| Khuôn đầu ra | Cột Dấu chỉ ở kết quả và file CSV | — |
| Kho nguồn chung | Nguồn nào được liệt kê; thứ tự ưu tiên đổi nhãn "Từ tài liệu"; nguồn hết hạn bị loại | Không đọc nội dung file |
| Quy tắc chất lượng | Mục nào bị gắn cờ và lý do | — |
| Câu hỏi làm rõ | Câu nào được hỏi; câu chính đang bật luôn được hỏi, giới hạn chỉ cắt câu tùy chọn | — |
| Thuật ngữ nội bộ | Phát hiện thuật ngữ trong nội dung người soạn nhập; cảnh báo nếu chưa có nghĩa | AI chưa dùng nghĩa để viết (nội dung soạn là mẫu cố định) |
