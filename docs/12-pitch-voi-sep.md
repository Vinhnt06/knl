# Pitch với sếp: tool tạo khung năng lực

> Mục đích buổi pitch: **xin đồng ý cho chạy thử khả thi**, không phải tuyên bố tool đã xong.
> Thời lượng gợi ý: 15–17 phút (7–8 phút demo). Chỗ có dấu **[điền]** là số liệu anh/chị cần lấy trước buổi họp; **không bịa số**.
> Mô hình: `docs/13-khung-cot-loi-va-chuyen-mon.md`. Kịch bản bấm chi tiết: `docs/08-kich-ban-demo.md`.

## 1. Một câu mở đầu

> Em đề xuất tool đọc tài liệu của công ty và từng phòng ban để **tạo sẵn khung năng lực**: một khung Cốt lõi chung cho cả công ty, và khung Chuyên môn riêng cho từng phòng. Phòng ban chỉ cần giữ, bỏ, thêm năng lực rồi hoàn tất và tải file. Hôm nay em có bản demo, và xin đồng ý chạy thử trên JD, KPI thật của 2–3 phòng trước khi đầu tư tiếp.

## 2. Vấn đề (1–2 phút)

Cần số liệu thật trước buổi họp:

| Câu hỏi | Hỏi ai | Số liệu |
|---|---|---|
| Soạn khung năng lực cho một phòng mất bao lâu? Qua mấy vòng sửa? | Người đang soạn khung | **[điền]** giờ · **[điền]** vòng |
| Khung cốt lõi hiện có khác nhau giữa các ban không? | Người soạn khung, HR | **[điền]** |
| Bao nhiêu phòng có JD và KPI bản mới nhất? | HR | **[điền]** / **[điền]** phòng |
| Bước nào tốn công nhất? | Người soạn khung | **[điền]** |

Nếu chưa có số, nói thẳng: "Em đang thu thập, sẽ có trong tuần này." Không nêu con số ước đoán như thể đã đo.

## 3. Giải pháp (1 phút)

| | **Khung Cốt lõi** | **Khung Chuyên môn** |
|---|---|---|
| Là gì | Điều mọi nhân viên phải có | Điều cần để làm tốt việc của một phòng |
| Lấy từ | Giá trị văn hóa, Chiến lược | JD, KPI của phòng, Chiến lược |
| Số bộ | Một bộ cho cả công ty | Mỗi phòng một bộ |
| Ai tạo khung | Quản trị viên | Quản trị viên |

```
QUẢN TRỊ VIÊN tạo khung (cả hai loại)
Tài liệu → Chẩn đoán → (AI tạo: tên + 3 level) → Chỉnh khung (giữ / bỏ / thêm)
→ Hoàn tất → tải file (demo chưa có bước phê duyệt)

NGƯỜI DÙNG tạo từng năng lực: Cốt lõi và Chuyên môn là hai mục riêng
Nhập → Làm rõ → Xác nhận → Xem & sửa → thêm vào khung
```

**Chẩn đoán** là bước AI đọc tài liệu và đề xuất: việc nào thuộc Level 1, 2, 3; câu nào mơ hồ; câu nào thực chất là cốt lõi; chỗ JD, KPI, chiến lược không khớp. Người xác nhận từng mục trước khi AI tạo khung.

## 4. Demo (7–8 phút)

Mở `demo/index.html`, bấm **Khôi phục dữ liệu mẫu** trước khi bắt đầu.

| Thời gian | Làm gì | Điều sếp cần thấy |
|---|---|---|
| 0:00 | **Nguồn hiện có** | Đang có tài liệu gì, thiếu gì (phòng thiếu KPI) |
| 0:30 | Quản trị viên: **Tạo khung Cốt lõi** → Cho AI đọc tài liệu → Xác nhận & tạo khung | Giá trị văn hóa thành hành vi; năng lực không có nguồn bị **gắn cờ kèm lý do** |
| 1:45 | Xác nhận mục có cờ → **Hoàn tất khung** | Có mã CL01–CL06, áp cho toàn công ty |
| 2:30 | Quản trị viên: **Tạo khung Chuyên môn** · Phòng Kinh doanh | Việc trong JD xếp thành **3 cột Level**; chỉ ra KPI không khớp JD |
| 3:15 | Xác nhận & tạo khung | AI tạo **cả tên năng lực** |
| 3:45 | Chỉnh khung: bỏ "Đàm phán hợp đồng", ghi lý do | Bỏ phải có lý do; không được trùng khung Cốt lõi |
| 4:30 | Tải JD vị trí Trưởng nhóm → thêm gợi ý | AI chỉ gợi ý, không ghi đè phần đã chỉnh |
| 5:00 | **Tiếp: Hoàn tất**: xem tóm tắt → **Hoàn tất khung** | Biết rõ đã thêm, bỏ gì và vì sao; có lịch sử phiên bản |
| 5:45 | Xem trước **Bộ đầy đủ của phòng** → Tải file | File 7 cột: cốt lõi ghi "Toàn công ty", chuyên môn ghi tên phòng |
| 6:00 | Người dùng: **Tạo năng lực Chuyên môn** rồi **Tạo năng lực Cốt lõi**: thử tên trùng, điền mẫu, soạn, sửa cờ, thêm vào khung | **Hai loại tách biệt, trùng tên bị chặn**; **động từ theo level** hiện ngay khi soạn; năng lực mới tự vào đúng khung |
| 6:45 | Nguồn hiện có → tải KPI bản mới | Khung của phòng được nhắc **Cần rà soát**, bản cũ vẫn hiệu lực |

Nói rõ trong lúc demo: **dữ liệu là mẫu giả định, chưa gắn AI thật**, và **chưa phân quyền**: một người bấm được mọi vai.

## 5. Vì sao có thể tin (1 phút)

| Cơ chế | Tác dụng |
|---|---|
| AI tạo nháp; **người chỉnh rồi mới hoàn tất** | Không ai bị thay quyết định |
| **Chẩn đoán có người xác nhận** trước khi tạo khung | Sai từ cách hiểu tài liệu thì sửa trước, không sửa sau |
| Mỗi năng lực có **nhãn nguồn**: văn hóa, chiến lược, JD, KPI, hoặc **AI bổ sung** | Biết chỗ nào có căn cứ, chỗ nào AI tự thêm |
| **Cờ kèm lý do**; bỏ hay giữ mục có cờ đều phải ghi lý do | Xem lại được vì sao |
| **Chặn năng lực Chuyên môn trùng Cốt lõi**; năng lực dùng chung giữa các phòng chỉ có một mã | Không đánh giá hai lần một thứ, so sánh được giữa các phòng |
| Tài liệu đổi thì khung liên quan bị nhắc rà soát | Khung không lỗi thời mà không ai biết |
| Bộ kiểm tra tự động (động từ đúng level, từ mơ hồ, chồng lấn, cột Phòng ban) | Bắt lỗi cấu trúc không cần AI |
| **Dữ liệu không rời công ty**: AI chạy nội bộ | Đúng chính sách |

## 6. Rủi ro, nói thẳng (1–2 phút)

| Rủi ro | Mức | Cách xử lý |
|---|---|---|
| **AI nội bộ chưa được kiểm chứng**, nhất là tiếng Việt chuyên ngành | **Cao nhất** | Chạy thử khả thi trước khi đầu tư (mục 7) |
| **Tạo tên năng lực từ JD khó** hơn viết level cho tên có sẵn; dễ ra tên chung chung hoặc gần trùng | Cao | Đo riêng tỷ lệ tên được giữ khi chạy thử |
| JD sơ sài hoặc lỗi thời thì khung mẫu cũng vậy | Cao | Chẩn đoán chỉ ra chỗ thiếu; phòng ban tự tải thêm JD vị trí |
| JD lẫn kỹ năng mềm làm Chuyên môn trùng Cốt lõi | Trung bình | Chẩn đoán tách ra; hệ thống chặn trùng tên |
| Chưa phân quyền: ai cũng sửa được khung Cốt lõi | Trung bình | Có nhật ký; làm phân quyền trước khi dùng thật |
| Chưa có người giữ tài liệu công ty và cập nhật theo kỳ | Trung bình | Cần sếp chỉ định (mục 8) |

## 7. Điều xin (1 phút): chạy thử khả thi

| Cần chứng minh | Thí nghiệm | Tiêu chí đạt (đề xuất, xin sếp chốt) |
|---|---|---|
| AI tạo được khung Chuyên môn dùng được | 2–3 phòng có JD, KPI thật; AI tạo khung mẫu; trưởng phòng tùy chỉnh | **[đề xuất]** ≥ 60% năng lực AI tạo được giữ lại; phòng ban thêm ngoài không quá 2 |
| Tên năng lực đặt hợp lý | Người soạn khung chấm từng tên | **[đề xuất]** ≥ 80% tên giữ nguyên hoặc chỉ sửa nhẹ |
| Không lẫn Cốt lõi vào Chuyên môn | Đếm năng lực chuyên môn trùng ý cốt lõi sau chẩn đoán | 0 |
| Đúng cấu trúc, level tăng dần | Chạy bộ kiểm tra tự động | ≥ 95% đúng cấu trúc |
| Không bịa nguồn | Trích dẫn phải có trong JD, KPI, chiến lược | 100% khớp nguyên văn |
| Chạy được nội bộ | Đo thời gian chẩn đoán và tạo khung trên máy dự kiến | **[đề xuất]** ≤ 5 phút mỗi phòng |

**Ràng buộc:** không gửi tài liệu công ty ra AI bên ngoài; chạy thử chỉ trên máy nội bộ.

**Nếu không đạt:** AI lùi về hỗ trợ từng phần (chẩn đoán, gợi ý, kiểm tra), người vẫn viết chính. Sếp có số liệu để quyết định, không đầu tư mù.

## 8. Cần sếp quyết hôm nay

| # | Câu hỏi | Vì sao |
|---|---|---|
| 1 | Đồng ý chạy thử khả thi theo mục 7? | Quyết định đi tiếp hay dừng |
| 2 | Có **model AI hoặc máy chủ nội bộ** để chạy thử không? Nếu không, ai quyết đầu tư? | Rủi ro kỹ thuật lớn nhất |
| 3 | Đồng ý **thêm cột Phòng ban** (file từ 6 thành 7 cột)? | Thay khuôn sếp đã đưa |
| 4 | **Phòng nào** chạy thử, ai cung cấp JD và KPI bản chính thức? | Không có tài liệu thật thì không đo được |
| 5 | Khi dùng thật có cần **bước phê duyệt** không, ai duyệt khung Cốt lõi và Chuyên môn? | Bản demo đang bỏ phê duyệt; quyết định vai trò trong tool |
| 6 | Ai **giữ tài liệu công ty** (văn hóa, chiến lược) và cập nhật theo kỳ? | Tài liệu sai hoặc cũ thì khung sai |
| 7 | Năng lực Chuyên môn **dùng chung** giữa các phòng: ai được sửa? | Sửa một nơi ảnh hưởng nhiều phòng |

## 9. Câu hỏi sếp có thể hỏi và cách trả lời

| Sếp hỏi | Trả lời gợi ý |
|---|---|
| "AI thật có làm được chưa?" | "Chưa chứng minh. Demo dùng dữ liệu mẫu cố định. Em xin chạy thử trên JD, KPI thật, có tiêu chí đạt rõ, trước khi đầu tư tiếp." |
| "Sao không để mỗi phòng tự có khung cốt lõi?" | "Cốt lõi là thước đo chung của công ty. Mỗi phòng một kiểu thì không so được giữa các phòng. Phần riêng của phòng nằm ở khung Chuyên môn." |
| "Phòng ban có bị AI áp đặt không?" | "Không. Phòng ban giữ, bỏ, thêm năng lực; bỏ phải ghi lý do; bước cuối tóm tắt rõ đã thêm, bỏ gì và vì sao." |
| "JD viết sơ sài thì sao?" | "Khung mẫu sẽ sơ sài theo. Chẩn đoán chỉ ra chỗ thiếu, ví dụ KPI đo một việc mà JD không có. Phòng ban có thể tải thêm JD theo vị trí." |
| "Chiến lược đổi thì sao?" | "Mọi khung đã tạo được nhắc rà soát. Khung đang dùng vẫn hiệu lực đến khi bản mới được hoàn tất." |
| "Có lộ dữ liệu công ty không?" | "Không. Thiết kế chạy AI nội bộ. Trong thử nghiệm, tài liệu công ty không gửi ra ngoài." |
| "Giảm được bao nhiêu thời gian?" | "Em đang đo hiện trạng **[điền]**. Con số tiết kiệm sẽ có sau chạy thử; em không đưa số ước đoán." |
| "Bao lâu có bản dùng được?" | **[điền]**. Chặng đầu là chạy thử; em không cam kết ngày cho bản dùng thật trước khi biết kết quả. |
| "Ai bảo trì?" | "Cần chỉ định người giữ tài liệu công ty (câu 6). Phòng ban tự giữ JD, KPI của mình. Quy tắc kiểm tra chỉnh trong file cấu hình, không cần sửa code." |

## 10. Trước buổi họp

- [ ] Lấy các số liệu **[điền]** ở mục 2 và câu trả lời ở mục 9.
- [ ] Mở `demo/index.html` trên máy sẽ trình bày, bấm **Khôi phục dữ liệu mẫu**, chạy thử **một lượt theo `docs/08`**.
- [ ] Tải **Bộ đầy đủ của phòng**, **mở bằng Excel**, kiểm tra tiếng Việt và 7 cột hiển thị đúng.
- [ ] Gõ thử tiếng Việt bằng bộ gõ thật ở ô lý do và ô tên năng lực.
- [ ] Bấm **Khôi phục dữ liệu mẫu** lần nữa ngay trước buổi họp.
- [ ] In hoặc mở sẵn `docs/13` (mô hình) và mục 7, 8 của file này.

## 11. Không nên nói

- "Tool đã xong." (Mới có demo.)
- "AI viết đúng." (Chưa kiểm chứng.)
- Bất kỳ con số tiết kiệm thời gian nào chưa đo.
- Hứa ngày giao bản dùng thật.
- "Đã phân quyền" hoặc "đã kết nối hệ thống nhân sự". (Chưa làm.)
