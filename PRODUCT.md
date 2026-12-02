# Product

## Register

product

## Users

HR (quản trị viên) và trưởng phòng ở FTEL, làm việc trên máy tính văn phòng (laptop hoặc màn hình lớn). Điện thoại chỉ cần xem được.

- **Quản trị viên (HR):** tải tài liệu công ty (Giá trị văn hóa, Chiến lược) và tài liệu từng phòng ban (JD, KPI), xác nhận kết quả AI chẩn đoán, tạo khung Cốt lõi và khung mẫu Chuyên môn.
- **Phòng ban (trưởng phòng):** chọn phòng ban và vị trí, xem khung Cốt lõi, giữ / bỏ / thêm năng lực trong khung Chuyên môn của phòng, gửi duyệt, tải file.
- Người dùng hay bị rối bởi thuật ngữ; giao diện phải tự giải thích bằng tiếng Việt đơn giản.

## Product Purpose

Tool đọc tài liệu của công ty và từng phòng ban để tạo sẵn khung năng lực: một khung Cốt lõi chung cho cả công ty và khung Chuyên môn riêng từng phòng. Mỗi mục ghi rõ nguồn. Thành công là: từ lúc tải tài liệu đến lúc khung được duyệt nhanh, phần lớn năng lực AI tạo được giữ lại, và không ai nhầm Cốt lõi với Chuyên môn.

Chi tiết nghiệp vụ: `docs/13-khung-cot-loi-va-chuyen-mon.md`.

## Brand Personality

Gọn · rõ · đáng tin. Giống phần mềm nội bộ chuyên nghiệp: ít màu, chữ rõ, nhìn vào biết ngay đang ở đâu và phải làm gì tiếp. Giọng văn ngắn, trực tiếp, không thuật ngữ thừa.

## Anti-references

- Bảng tính Excel rối mắt: quá nhiều ô, chữ nhỏ, không biết đang ở bước nào.
- Dashboard sặc sỡ nhiều số: biểu đồ, số to, màu mè.
- Trang quảng cáo bóng bẩy: hiệu ứng, ảnh lớn, chữ marketing.

## Design Principles

1. **Luôn biết mình đang ở khung nào.** Cốt lõi và Chuyên môn phân biệt bằng màu, nhãn và vị trí, không chỉ bằng chữ.
2. **Một việc chính mỗi màn.** Màn nào cũng chỉ ra rõ bước tiếp theo.
3. **Nguồn trước, nội dung sau.** Mọi mục AI tạo đều cho thấy lấy từ tài liệu nào; mục không có nguồn bị gắn cờ kèm lý do.
4. **Không chặn khi chỉ cần nhắc.** Chỉ chặn khi vi phạm quy tắc nghiệp vụ (trùng cốt lõi, còn cờ); còn lại nhắc nhẹ.
5. **Nói thật về giới hạn.** Demo dùng dữ liệu mẫu, chưa có AI thật; giao diện ghi rõ điều đó.

## Accessibility & Inclusion

Chữ rõ, tương phản tốt (chữ thân ≥ 4.5:1), dùng được bằng bàn phím, có trạng thái focus rõ, tôn trọng `prefers-reduced-motion`. Không đặt chuẩn WCAG riêng.
