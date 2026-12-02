# Kịch bản demo

> **Kịch bản này đã cũ.** Dùng mục 7 trong `docs/14-flow-moi-tao-ca-khung.md` (2026-11-27).
>
> Đi theo mô hình **khung Cốt lõi và khung Chuyên môn** (`docs/13-khung-cot-loi-va-chuyen-mon.md`). Demo: `demo/index.html`.
> Nội dung là **dữ liệu mẫu giả định**, chưa có AI thật. Mục đích: cho sếp thấy tool chạy thế nào từ lúc tải tài liệu đến lúc có file.
> Demo cũ (soạn từng năng lực): `demo/mo-hinh-cu.html`.

## Chuẩn bị

1. Mở `demo/index.html` (hoặc web đang chạy ở máy).
2. Mục cuối thanh bên **Khôi phục dữ liệu mẫu** → bấm hai lần.
3. Dữ liệu mẫu lúc bắt đầu:

| Phòng ban | Tài liệu | Khung Chuyên môn |
|---|---|---|
| Phòng Kinh doanh | JD, KPI đủ | Chưa tạo · **dùng để trình diễn** |
| Phòng Kỹ thuật hạ tầng | JD, KPI đủ | Đã hoàn tất từ trước, mã CM01–CM05 |
| Phòng Chăm sóc khách hàng | Thiếu KPI | Chưa tạo được |

Tài liệu công ty (Giá trị văn hóa, Chiến lược) đã có. Khung Cốt lõi chưa tạo.

**Thanh bên** chia hai vùng:
- **Quản trị viên**: Nguồn hiện có, **Tạo khung Cốt lõi**, **Tạo khung Chuyên môn**, và hai nhóm đóng sẵn: *Dữ liệu công ty*, *Cách AI soạn*.
- **Người dùng**: **Tạo năng lực Cốt lõi**, **Tạo năng lực Chuyên môn**.

Tạo khung chỉ ở Quản trị viên; người dùng chỉ tạo từng năng lực. Cốt lõi và Chuyên môn là hai thứ tách biệt.
Demo chưa phân quyền nên một người đóng được cả hai vai.

**Flow tạo khung:** Tài liệu → Chẩn đoán → Chỉnh khung → **Hoàn tất**.
**Flow tạo năng lực:** Nhập → Làm rõ → Xác nhận → Xem & sửa → **Hoàn tất** (thêm vào khung).
Không có bước phê duyệt. Nút chính luôn nằm cuối màn hình.

---

## Phần 1 — Nguồn hiện có

Liệt kê tài liệu cấp công ty và của từng phòng: **đang có gì, thiếu gì, khung nào đã tạo**. Nút **Tạo khung / Mở khung** ở từng ô.

Điều cần nói: *"Mọi khung đều sinh ra từ các tài liệu này. Phòng Chăm sóc khách hàng còn thiếu KPI nên chưa tạo được."*

---

## Phần 2 — Tạo khung Cốt lõi

Thanh bên, vùng **Quản trị viên** → **Tạo khung Cốt lõi**.

| Bước | Bấm | Thấy gì |
|---|---|---|
| 1 Tài liệu | **Cho AI đọc tài liệu** | Giá trị văn hóa và Chiến lược đang hiệu lực |
| 2 Chẩn đoán | *(tự chạy)* | 9 mục: 4 giá trị thành hành vi, 2 định hướng chiến lược thành năng lực, 2 cụm mơ hồ ("chuyên nghiệp", "tận tâm"), 1 thuật ngữ ("cán bộ nguồn") |
| | **Xác nhận & tạo khung** | Mục đã đồng ý sẵn, chỉ bấm Sửa hoặc Bỏ ở mục sai |
| 3 Chỉnh khung | **Xem mục đầu tiên** → ghi lý do → **Xác nhận vẫn dùng** → **Tiếp: Hoàn tất** | 6 năng lực, mỗi cái có nhãn nguồn. "Quản lý cảm xúc và áp lực" có cờ vì không có trong tài liệu nào |
| 4 Hoàn tất | **Hoàn tất khung** | Tóm tắt có mục "Vẫn dùng dù có cờ" kèm lý do; sau khi hoàn tất có mã CL01–CL06 và nút tải file |

Thử thêm: ở bước Chẩn đoán, **Bỏ** mục *Chiến lược: "Chuyển đổi số và AI"* rồi mới tạo khung → không có năng lực "Ứng dụng công nghệ và dữ liệu".

---

## Phần 3 — Tạo khung Chuyên môn

Thanh bên, vùng **Quản trị viên** → **Tạo khung Chuyên môn** → chọn **Phòng Kinh doanh** → **Cho AI đọc tài liệu**.

| Bước | Bấm | Thấy gì |
|---|---|---|
| 2 Chẩn đoán | *(tự chạy)* | 10 mục, đã đồng ý sẵn |
| | | **Chỗ các nguồn không khớp** (nhãn "Nên xem kỹ"): KPI đo tỷ lệ gia hạn nhưng JD không có việc này |
| | | **Hành động theo level**: bảng **3 cột Level 1, 2, 3**; AI xếp sai thì chọn level khác ngay trên thẻ |
| | | **Thực chất là cốt lõi**: "Giao tiếp tốt, tinh thần trách nhiệm cao" → không tạo năng lực chuyên môn |
| | | **Thuật ngữ**: "KHDN" → Khách hàng doanh nghiệp. Tạo khung xong, mục này tự vào **Cách AI soạn → Thuật ngữ nội bộ** |
| | **Xác nhận & tạo khung** | Vào thẳng Chỉnh khung: 6 năng lực; "Đàm phán hợp đồng" có cờ |

---

## Phần 4 — Chỉnh khung Chuyên môn

Vẫn ở bước **Chỉnh khung**, chọn **Vị trí của bạn: Nhân viên kinh doanh**.

- **Trên cùng**: dải khung Cốt lõi, ghi "chỉ xem"; bấm **Xem để tránh trùng** để mở. Phòng ban không sửa được.
- **Bên dưới**: danh sách năng lực Chuyên môn của phòng. Mỗi năng lực có mã (hoặc "Mới"), nhãn nguồn, nhãn **Vị trí của bạn**.

Bảng **Động từ theo Level** nằm trên danh sách (bấm để mở). Mở một năng lực: dưới mỗi ô Level báo câu đã dùng đúng động từ chưa. Thiếu động từ chỉ là gợi ý, không bị gắn cờ.

| # | Làm | Thấy gì |
|---|---|---|
| 1 | Ở "Đàm phán hợp đồng" bấm **Bỏ**, ghi lý do *"Phòng pháp chế làm việc này"* | Năng lực chuyển xuống mục "Đã bỏ". Không ghi lý do thì chưa sang bước cuối được |
| 2 | **Tải JD theo vị trí** → chọn *Trưởng nhóm kinh doanh* → **Chọn file JD** (file bất kỳ) | Hiện gợi ý "Huấn luyện đội bán hàng". Phần đã chỉnh không bị đổi |
| 3 | Bấm **Thêm vào khung** ở gợi ý | Năng lực mới vào khung, nguồn "Từ JD vị trí" |
| 4 | Bật **Chỉ hiện năng lực của vị trí này** | Chỉ còn năng lực của Nhân viên kinh doanh, có dòng "Đang ẩn N năng lực" |

Xử lý mục có cờ ("Đàm phán hợp đồng" đã bỏ thì hết cờ). Khung **Kiểm tra trước khi sang bước cuối** hiện *"Không có lỗi chặn, không còn mục cần xem"*, nút **Tiếp: Hoàn tất** sáng lên.

Thử thêm: **Thêm từ thư viện** → thấy năng lực đã hoàn tất của Phòng Kỹ thuật hạ tầng, ghi "Đang dùng ở…". Thêm vào thì giữ nguyên mã cũ.

---

## Phần 5 — Hoàn tất và tải file

| # | Làm | Thấy gì |
|---|---|---|
| 1 | **Tiếp: Hoàn tất** | Tóm tắt năng lực có trong khung, đã thêm, đã bỏ kèm lý do |
| 2 | **Hoàn tất khung** | "Đã hoàn tất v1", năng lực mới được cấp mã từ CM06, nội dung bị khóa |
| 3 | **Xem trước** ở **Bộ đầy đủ của phòng** → **Tải file** | Bảng 7 cột: Cốt lõi ghi "Toàn công ty", Chuyên môn ghi "Phòng Kinh doanh" |
| 4 | *(thử thêm)* **Tạo bản sửa** | Sửa tiếp rồi hoàn tất thành v2; bản v1 vẫn dùng trong lúc sửa |

Ba kiểu tải: **Khung Chuyên môn của phòng**, **Khung Cốt lõi**, **Bộ đầy đủ của phòng** (Cốt lõi trước, Chuyên môn sau). Nếu khung Cốt lõi chưa hoàn tất, hai kiểu sau bị khóa.

Bảng trong file (rút gọn):

| Phòng ban | Nhóm | Tên Năng lực | Định nghĩa/Mô tả | Level | Dấu chỉ | Biểu hiện hành vi (mới) |
|---|---|---|---|---|---|---|
| Toàn công ty | NL Cốt lõi (CL01) | Hướng tới khách hàng | Khả năng hiểu đúng nhu cầu… | Level 1 | Thực hiện: … | Tiếp nhận yêu cầu, xác định đúng nhu cầu… |
| | | | | Level 2 | Quản trị: … | Chủ động phân tích phản hồi… |
| | | | | Level 3 | Dẫn dắt: … | Xây dựng tiêu chuẩn phục vụ… |
| Phòng Kinh doanh | NL Chuyên môn (CM06) | Khai thác khách hàng mới | Khả năng tìm kiếm, tiếp cận… | Level 1 | Thực hiện: … | Xác định danh sách khách hàng tiềm năng… |

---

## Phần 6 — Người dùng tạo năng lực

Điểm cần nói: *"Người dùng không tạo khung. Thiếu năng lực nào thì tạo đúng năng lực đó; cốt lõi và chuyên môn đi hai mục riêng, mỗi mục giữ bản nháp riêng."*

Ở bước **Nhập** có sẵn danh sách năng lực đang có trong khung (và của Cốt lõi khi tạo Chuyên môn), bấm tên để xem định nghĩa trước khi đặt tên mới. Thêm xong có nút **Xem khung** để quay lại khung.

Thử thêm: đang soạn dở cho Phòng Kinh doanh, vào khung Phòng Kỹ thuật bấm **Tạo năng lực mới** → tool **hỏi** tiếp tục bản dở hay bỏ để tạo cho phòng Kỹ thuật, không tự mở nhầm.

### 6a. Năng lực Chuyên môn

Vùng **Người dùng** → **Tạo năng lực Chuyên môn** → chọn **Phòng Kinh doanh**.

| Bước | Bấm | Thấy gì |
|---|---|---|
| (thử trước) | Gõ tên *"Hướng tới khách hàng"* | Báo đỏ: *là năng lực Cốt lõi*, không đi tiếp được |
| 1 Nhập | **Điền mẫu** → gõ ô **Vị trí** *"Chuyên viên phát triển đối tác"* → **Tiếp tục** | Báo **Vị trí mới**, sẽ thêm vào phòng khi hoàn tất; "Quản lý kênh đối tác"; tài liệu dùng: Chiến lược, KPI, JD |
| 2 Làm rõ | **Tiếp tục** | AI chỉ hỏi phần còn thiếu; 3 câu bắt buộc, mỗi level một câu |
| 3 Xác nhận | **Đúng, soạn đi** | AI nói lại điều đã hiểu, rồi soạn |
| 4 Xem & sửa | Bấm cờ 🚩 ở Level 3 → bấm gợi ý *"Bỏ phần công cụ, làm Level 3 cụ thể hơn."* → **Gửi lệnh** → **Tiếp: Thêm vào khung** | Bảng động từ 3 cột, dưới mỗi ô báo động từ đã dùng; sửa xong hết cờ |
| 5 Hoàn tất | **Thêm vào khung** → **Tải file** | Cấp mã CM, vào khung của phòng (phiên bản mới); thấy danh sách năng lực của khung, mục "Vừa thêm" |

Vị trí gõ tự do, không bó trong danh sách có sẵn. Để trống = cả phòng. Gõ trùng vị trí đã có (khác hoa thường) thì dùng vị trí cũ, không nhân đôi.

### 6b. Năng lực Cốt lõi

Vùng **Người dùng** → **Tạo năng lực Cốt lõi** (cần đã hoàn tất khung Cốt lõi ở Phần 2).

| Bước | Bấm | Thấy gì |
|---|---|---|
| (thử trước) | Gõ tên *"Xử lý sự cố kỹ thuật"* | Báo đỏ: *là năng lực Chuyên môn*, hai loại không được trùng tên |
| 1 Nhập | **Điền mẫu** → **Tiếp tục** | "Học hỏi liên tục"; không chọn phòng ban; tài liệu dùng: Chiến lược, Giá trị văn hóa |
| 2–4 | như 6a | |
| 5 Hoàn tất | **Thêm vào khung** → **Tải file** | Cấp mã CL07, vào khung Cốt lõi; cột Phòng ban ghi "Toàn công ty" |

---

## Phần 7 — Quản trị viên cài cách AI soạn

| Mục | Làm thử | Tác động |
|---|---|---|
| **Động từ theo Level** | Xem 3 cột, mỗi cột có ví dụ; bỏ hoặc thêm một động từ | Dòng báo động từ dưới ô chữ đổi theo |
| **Quy tắc chất lượng** | Thêm chữ *"tuân thủ"* vào "Từ mơ hồ cần tránh" | Năng lực đang soạn có câu chứa chữ đó bị gắn cờ |
| **Câu hỏi làm rõ** (xếp theo phần được viết, có khung "Người dùng sẽ thấy") | Sửa chữ một câu | Bước Làm rõ hiện câu mới |
| **Thuật ngữ nội bộ** | Thấy "KHDN" gắn nhãn **Từ chẩn đoán · Kinh doanh**; điền nghĩa cho "Liên đơn vị" | Hết cảnh báo ở báo cáo chất lượng; nghĩa đã sửa tay không bị chẩn đoán ghi đè |
| **Khuôn đầu ra** | Sửa Dấu chỉ Level 1 | Cột Dấu chỉ đổi ở bản soạn mới; bản đã hoàn tất giữ nguyên |

Mỗi mục có dòng **Ảnh hưởng tới người dùng** và nút **Xem thử**. Thử xong bấm **Khôi phục dữ liệu mẫu**.

---

## Phần 8 — Tài liệu đổi thì sao

**Nguồn hiện có** → ô **Phòng Kinh doanh** → ở dòng KPI bấm **Tải bản mới** (chọn file bất kỳ).

- KPI lên v2.0.
- **Nguồn hiện có**: khung của phòng ghi *"Cần rà soát"*.
- Mở khung của phòng, bước **Chỉnh khung** hoặc bước cuối: có dải vàng **Cần rà soát**; bản đang hiệu lực **vẫn dùng tiếp**. Có hai nút: **Đã rà soát, giữ nguyên** và **Tạo bản sửa**.

Điều cần nói: *"KPI đổi mỗi năm, chiến lược đổi theo kỳ. Tool không tự thay khung, chỉ nhắc đúng phòng cần xem lại."*

**Khung Cốt lõi đổi cũng vậy:** hoàn tất Cốt lõi lần đầu, hoặc thêm, đổi tên năng lực Cốt lõi, thì mọi khung phòng đã tạo được gắn **Cần rà soát** (ví dụ Phòng Kỹ thuật hạ tầng ngay sau Phần 2). Đổi tên năng lực Cốt lõi trùng với năng lực Chuyên môn đang dùng thì **không hoàn tất được**.

---

## Phần 9 — Năng lực dùng chung (thử thêm)

1. **Nguồn hiện có** → ô **Phòng Chăm sóc khách hàng** → KPI **Tải lên** (hoặc **Dùng file mẫu**).
2. Quản trị viên → **Tạo khung Chuyên môn** → chọn Chăm sóc khách hàng → chẩn đoán, tạo khung.
3. Ở bước **Chỉnh khung**, "Phân tích dữ liệu khách hàng" có nhãn **Dùng chung: Phòng Kinh doanh** và giữ nguyên mã của phòng kia.
4. Mở ra: ô chữ bị khóa, phải chọn **Sửa cho tất cả** (phòng kia được nhắc rà soát) hoặc **Tách thành năng lực riêng** (đổi tên cụ thể hơn).
5. (Thử chặn trùng) Đổi tên một năng lực của phòng này thành tên một năng lực chỉ phòng khác đang dùng: không hoàn tất được, báo rõ phòng và mã đang dùng.

---

## Khi bị hỏi "AI ở đâu?"

Nói rõ: **chẩn đoán và nội dung khung trong demo là mẫu cố định**, chưa gọi AI. Đổi tài liệu khác thì kết quả vẫn như cũ. Phòng ban mới thêm vào sẽ được tạo khung theo khuôn chung. Bản thật cần AI nội bộ đọc JD, KPI thật.
