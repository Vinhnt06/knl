# Flow người dùng 5 bước

> ⚠️ **Theo mô hình cũ** (người soạn nhập tên một năng lực → AI viết 3 level). Từ 2026-11-25 đã đổi sang tách khung Cốt lõi / Chuyên môn: xem `docs/13-khung-cot-loi-va-chuyen-mon.md`. Tài liệu này sẽ được viết lại hoặc chỉ giữ cho thao tác "Tạo mới". Demo tương ứng: `demo/mo-hinh-cu.html`.

> Bản chốt của flow người soạn khung. Thay thế flow 8 bước trước đó (và flow 9 bước trước nữa).
> Web demo: `demo/index.html` (mục "Người soạn khung"). Flow của quản trị viên: `docs/10-vai-tro-quan-tri-vien.md`.

## 1. Vì sao gộp còn 5 bước

| Trước (8 bước) | Giờ | Vì sao |
|---|---|---|
| Kết quả, Sửa | **Xem & sửa** | Cùng một việc trên cùng một bảng; không phải chuyển màn |
| Duyệt, Xuất | **Duyệt & tải** | Xuất chỉ là một nút, hiện ngay khi sếp duyệt |
| Soạn | màn chờ, không tính là bước | Người soạn không làm gì ở đó |

Bước **Xác nhận** được giữ để chặn hiểu sai trước khi soạn. Nó chỉ đáng giữ khi AI thật **diễn đạt lại bằng lời của nó**; demo hiện chép lại câu trả lời.

Bước "Kiểm tra" của flow 9 bước đã gộp vào bước "Nhập".

Phần lớn năng lực người dùng nhập là **năng lực mới**, chưa có trong danh mục. Bước "Kiểm tra" cũ bắt người dùng dừng lại để chọn "Vẫn tạo mới" hay "Dùng năng lực cũ". Với đa số trường hợp, họ chỉ bấm "Vẫn tạo mới" cho có: thêm một lần bấm mà không thêm giá trị.

Việc kiểm tra trùng **vẫn cần**, nhưng chuyển thành **lời nhắc hiện ngay dưới ô tên khi gõ**, và chỉ chặn khi trùng hẳn:

| Tình huống | Hiển thị ngay dưới ô tên | Có chặn không |
|---|---|---|
| Chưa gõ | "Bắt buộc." | — |
| Tên không trùng, không gần giống | Dòng xanh: "Tên chưa trùng với N năng lực trong danh mục." | Không |
| **Gần giống** một năng lực | Khung vàng: "Gần giống *Quản trị thực thi* CL01 (33%). Vẫn tạo mới được." + liên kết xem năng lực đó | **Không**, đi tiếp được |
| **Trùng hẳn tên** | Khung đỏ: "Đã có trong danh mục (mã, nhóm, trạng thái). Không tạo trùng — hãy đổi tên." | **Có**, nút Tiếp tục bị khóa |
| **Chỉ khác dấu** (ví dụ "Tuyen dung") | Khung vàng: "Chỉ khác dấu với *Tuyển dụng* — kiểm tra xem có phải cùng một năng lực." | **Không** |
| Tên đang **Chờ soạn khung** | Khung xanh: tên, mã, nhóm đã giữ chỗ. Soạn xong và được duyệt sẽ dùng đúng tên, nhóm, mã đó | **Không** |

**Thế nào là trùng hẳn tên:** không phân biệt chữ hoa, khoảng trắng thừa, dấu câu ("Tuyển-dụng.") và hai kiểu đặt dấu ("hoá" và "hóa"). Ký hiệu `+ # &` vẫn được tính (C và C++ là hai tên).

Danh sách nguồn sẽ dùng cũng chuyển xuống ngay dưới ô "Nguồn" của bước 1, không chiếm một màn riêng.

## 2. Tổng quan

```
 1 Nhập → 2 Làm rõ → 3 Xác nhận → (AI soạn) → 4 Xem & sửa → 5 Duyệt & tải
 👤       👤🤖        👤             🤖           👤🤖            🏛 👤
                                                  ▲              │
                                                  └───Trả lại────┘
```

**Người dùng chỉ làm:** nhập → trả lời vài câu → xem và sửa mục có cờ → gửi sếp → (sửa nếu bị trả lại) → tải file.

| Bước | Ai làm chính | Người dùng thấy gì | Có thể bị chặn bởi |
|---|---|---|---|
| 1. Nhập | Người soạn | Form + cảnh báo trùng ngay khi gõ + nguồn sẽ dùng | Chưa nhập tên; trùng hẳn tên |
| 2. Làm rõ | AI hỏi, người soạn trả lời | Chỉ những câu còn thiếu | Thiếu câu bắt buộc hoặc bỏ trống ≥ 2 câu chính → tool từ chối soạn |
| 3. Xác nhận | Người soạn | AI nói lại điều đã hiểu | — |
| *(Đang soạn)* | AI | Màn tiến trình (5 dòng) | Không thể quay lại khi đang soạn |
| 4. Xem & sửa | Người soạn, AI sửa theo lệnh | Bảng 4 dòng, nhãn nguồn, cờ + lý do, ô lệnh sửa, báo cáo chất lượng | — |
| 5. Duyệt & tải | Sếp, người soạn | Gửi duyệt → sếp **Duyệt** hoặc **Trả lại** → tải CSV | Còn mục có cờ → không gửi được; đang chờ duyệt → khóa; chưa duyệt → chưa có file |

## 3. Chi tiết từng bước

### Bước 1. Nhập

**Mục đích:** cho tool biết cần soạn khung cho năng lực nào, và thu sớm những thông tin giúp AI hỏi ít.

| Ô | Nội dung | Ghi chú |
|---|---|---|
| Tên năng lực | Bắt buộc. 2–6 từ, cụm danh từ cụ thể (xem quy ước tên ở mục 6) | Tên là "đề bài" cho AI |
| Nhóm | **NL Cốt lõi** hoặc **NL Vai trò** | Người soạn tự chọn; tool không đoán |
| Ai cần năng lực này | Một dòng: chức danh, cấp quản lý, mảng | Không bắt buộc; giúp AI viết đúng tầm |
| Mô tả ngắn | 2–3 câu: dùng để làm gì, tạo giá trị gì | Không bắt buộc, nhưng nếu có thì AI bỏ qua câu "năng lực là gì, làm tốt thì được lợi gì" |
| Nguồn | Bật/tắt "Dùng kho nguồn chung" + ô dán nguồn riêng (JD, ghi chú) | Kho nguồn chung do quản trị viên quản lý |

**Hệ thống làm ngay khi gõ:**
- So tên với danh mục (độ giống tính theo từ trùng nhau) → hiện một trong các trạng thái ở mục 1.
- Liệt kê nguồn sẽ dùng, **theo thứ tự ưu tiên** (Chiến lược > Văn hóa > KPI/OKR > JD > Phỏng vấn > Khung cũ). Nguồn hết hạn hoặc đang tắt không được liệt kê; nguồn còn ≤ 60 ngày hiệu lực được gắn nhãn cảnh báo.
- Nếu tắt kho nguồn chung: cảnh báo "Khung sẽ dựa nhiều vào câu trả lời của bạn và phần AI bổ sung."

**Điều kiện sang bước 2:** có tên, và tên không trùng hẳn với năng lực nào trong danh mục.

### Bước 2. Làm rõ

**Mục đích:** lấy thông tin còn thiếu để AI không phải đoán.

- AI lấy các câu hỏi **đang bật** (do quản trị viên cài), bỏ những câu mà mô tả ở bước 1 đã trả lời, rồi hỏi. **Câu chính đang bật luôn được hỏi**; giới hạn số câu (5–7, mặc định 6) chỉ cắt bớt câu tùy chọn.
- Câu hỏi mặc định (chi tiết trong `docs/03-cau-hoi-lam-ro.md`):

| Câu | Dùng để viết |
|---|---|
| Năng lực này là gì, làm tốt thì được lợi gì? | Định nghĩa |
| Khác *{năng lực gần giống}* ở đâu? | Định nghĩa, tránh trùng |
| Người làm tốt thường làm gì hằng ngày? **(bắt buộc)** | Level 1 |
| Khi gặp trở ngại hoặc bị chậm, người giỏi xử lý thế nào? **(bắt buộc)** | Level 2 |
| Người dẫn dắt làm được gì mà người khác chưa làm được? **(bắt buộc)** | Level 3 |

- Ba câu bắt buộc (mỗi level một câu) **phải do người soạn trả lời**, để AI không tự nghĩ ra hành vi. Quản trị viên không tắt được ba câu này.
- Các câu còn lại có nút **"Để AI đề xuất"** → mục khung nào không có thông tin từ người soạn, hoặc có ý nhờ AI đề xuất, sẽ bị gắn nhãn *AI bổ sung* và gắn cờ ở bước 4.
- Tên năng lực gần giống (nếu có từ bước 1) được chèn vào câu hỏi thứ hai.

**Điều kiện sang bước 3:** đủ ba câu bắt buộc **và** không có ≥ 2 câu chính bị bỏ trống. Nếu không đạt, tool **từ chối soạn** và báo "Chưa đủ thông tin để soạn khung đáng tin", gợi ý hỏi chuyên gia mảng hoặc người đề xuất năng lực.

### Bước 3. Xác nhận hiểu

**Mục đích:** chặn sai từ gốc. Hiểu sai ở đây thì cả khung sai, nên sửa trước khi tốn công soạn.

AI nói lại các ý bằng lời của người soạn:
- Năng lực là…
- Ai cần…
- Khác *{năng lực gần giống}* ở chỗ…
- Việc hằng ngày…
- Người giỏi xử lý trở ngại…
- Người dẫn dắt làm được…

Mục nào do AI đề xuất hiện chữ "AI sẽ đề xuất". Nút **"Đúng, soạn đi"** hoặc **"Sửa lại"** (quay về bước 2).

### Màn chờ: đang soạn

AI soạn **Định nghĩa** và **Biểu hiện hành vi** của 3 level; **Dấu chỉ** do hệ thống điền sẵn theo khuôn của quản trị viên.

Màn tiến trình có 5 dòng:
1. Đọc N nguồn và M câu trả lời
2. Chọn ý theo thứ tự ưu tiên nguồn
3. Soạn Định nghĩa và 3 level, áp dụng K thuật ngữ nội bộ
4. Kiểm tra theo quy tắc chất lượng
5. Gắn nhãn nguồn và cờ

Không quay lại được khi đang soạn. Xong thì tự chuyển sang bước 4.

> Trong web demo, nội dung soạn là **mẫu cố định** (năng lực "Quản trị thời gian"), chưa có AI thật.

### Bước 4. Xem & sửa

Bảng 4 dòng: Định nghĩa, Level 1, Level 2, Level 3. Mỗi dòng có:

| Thành phần | Ý nghĩa |
|---|---|
| Ô chữ sửa trực tiếp | Sửa xong hệ thống **kiểm tra lại ngay** |
| Dấu chỉ | Thực hiện / Quản trị / Dẫn dắt (từ khuôn) |
| **Nhãn nguồn** | *Từ lời người soạn* · *Từ tài liệu* (kèm tên nguồn ưu tiên cao nhất) · *AI bổ sung* |
| ✅ hoặc 🚩 | Ổn hoặc cần xem; bấm cờ để xem lý do |

Một mục bị gắn cờ khi có **ít nhất một** điều sau (cờ luôn kèm lý do bằng chữ):

| Điều kiện | Ví dụ lý do hiển thị |
|---|---|
| Nhãn là *AI bổ sung* | "“công cụ quản lý thời gian chung” không có trong câu trả lời hay nguồn nào" |
| Câu hỏi tương ứng bị bỏ trống hoặc đang tắt | "Không có thông tin từ người soạn cho: “việc hằng ngày” (câu hỏi đang tắt)" |
| Vi phạm quy tắc chất lượng | Độ dài ngoài khoảng · thiếu dấu chấm · thiếu động từ đặc trưng của level · Level 1 dùng động từ cấp cao · có từ mơ hồ |
| Chồng lấn với level liền kề | "Giống Level 1 71% (ngưỡng 60%)" |

Khung **Báo cáo chất lượng** tóm tắt: đủ 3 level, quy tắc, thuật ngữ nội bộ phát hiện được (và cảnh báo nếu thuật ngữ chưa có nghĩa), số mục có cờ.

Nhãn *Từ tài liệu* bị bỏ khi câu đã được sửa (tay hoặc theo lệnh). Mục *AI bổ sung* sửa tay vẫn còn cờ cho đến khi được xác nhận.

Nếu người soạn đổi thông tin ở bước 1–2 sau khi đã soạn, bước 4–5 hiện lời nhắc khung chưa theo thông tin mới (không chặn).

Với mỗi mục có cờ, người soạn chọn: **Xác nhận vẫn dùng**, sửa tay, hoặc ra lệnh sửa ở ô ngay dưới bảng.

**Xác nhận vẫn dùng:**
- Phải ghi **lý do ngắn** (ví dụ "đã hỏi trưởng bộ phận, đúng thực tế").
- Cờ chuyển thành nhãn **"Người soạn xác nhận"**; lý do cờ ban đầu **không bị xóa**, sếp xem được ở bước 5.
- Nếu sau đó nội dung mục bị sửa, xác nhận mất hiệu lực và hệ thống kiểm tra lại.
- Xác nhận chỉ che những cờ đã đọc lúc đó; cờ mới phát sinh (ví dụ giống level liền kề) vẫn hiện.
- Mục đang **trống** không xác nhận được.

#### Sửa bằng lệnh ngắn (ô ngay dưới bảng)

Thay vì tự viết lại, người soạn gõ lệnh như "làm Level 3 cụ thể hơn" hoặc bấm câu gợi ý. Nút **"Ra lệnh sửa"** ở mục có cờ điền sẵn tên mục vào ô lệnh. Trong lúc AI sửa, các ô chữ tạm khóa. AI sửa đúng mục được nhắc (nhận biết "Level 1/2/3", "định nghĩa"; không nhắc thì sửa mục đang có cờ đầu tiên) rồi **kiểm tra lại**. Nếu mục sau khi sửa còn cảnh báo thì báo rõ, không âm thầm xóa cờ. Mục không có thông tin từ người soạn thì sửa theo lệnh xong **vẫn là *AI bổ sung***.

### Bước 5. Duyệt & tải

**Mục đích:** có người chịu trách nhiệm cuối, và bản được xuất **đúng là bản đã duyệt**.

#### Trạng thái của một khung

```
                    gửi duyệt                    Duyệt
   ┌──────┐  ───────────────────►  ┌───────────┐ ───────►  ┌──────────┐
   │ NHÁP │                        │ CHỜ DUYỆT │           │ ĐÃ DUYỆT │ → có file
   └──────┘  ◄───────────────────  └───────────┘           └──────────┘
      ▲            rút lại           │       ▲                  │
      │                      Trả lại │       │ gửi lại          │
      │                  (kèm lý do) ▼       │                  │
      │                            ┌───────────┐                │
      │                            │  TRẢ LẠI  │                │
      │                            └───────────┘                │
      └──────────────── "Tạo bản sửa" (phiên bản mới) ──────────┘
```

| Trạng thái | Người soạn làm được | Sếp làm được | Sửa nội dung |
|---|---|---|---|
| **Nháp** | Sửa, xác nhận cờ, gửi duyệt | — | Được |
| **Chờ duyệt** | Xem, **Rút lại** | **Duyệt** hoặc **Trả lại** | Khóa |
| **Trả lại** | Đọc góp ý, sửa, gửi lại | — | Được |
| **Đã duyệt** | Tải file, **Tạo bản sửa** | — | Khóa |

#### Gửi duyệt

- Nút **"Gửi sếp duyệt"** bị khóa khi còn mục có cờ, chưa có tên, hoặc tên trùng.
- **Rút lại** đưa khung về đúng trạng thái trước khi gửi: *Nháp*, hoặc *Trả lại* (giữ góp ý của sếp) nếu đang gửi lại.
- Mỗi lần gửi lưu thành một **phiên bản** (v1, v2…): nội dung, nhãn nguồn, các mục đã xác nhận, người gửi, thời điểm.

#### Màn hình của sếp (theo thứ tự từ trên xuống)

1. **Cần chú ý:** các mục "Người soạn xác nhận", gồm lý do cờ ban đầu và lý do người soạn ghi.
2. **Bảng khung** 4 dòng kèm nhãn nguồn.
3. **Từ lần gửi thứ hai:** mục nào đã đổi so với bản trước (cũ → mới) và phản hồi của người soạn.
4. Hai nút: **Duyệt** (ghi chú tùy chọn) · **Trả lại** (lý do bắt buộc).

Sếp **không sửa trực tiếp** nội dung: muốn đổi thì trả lại kèm góp ý, để luôn biết ai viết câu nào.

#### Khi bị trả lại

```
Sếp: Trả lại + lý do chung (có thể góp ý riêng từng mục)
        │
Khung → TRẢ LẠI, người soạn được báo, quay về bước 4
        │
Mục có góp ý bị gắn cờ "Sếp yêu cầu sửa"
        │
Người soạn: sửa (tay hoặc ra lệnh)  HOẶC  giữ nguyên + phản hồi lý do
        │
Kiểm tra lại → hết cờ, đã phản hồi góp ý chung → Gửi lại (phiên bản mới)
```

- Mục không có góp ý giữ nguyên, kể cả xác nhận cũ.
- Soạn lại từ đầu (quay về bước 1–3) phải xác nhận trước vì sẽ **thay bản nháp hiện tại**; các phiên bản đã gửi vẫn được lưu và **góp ý của sếp vẫn còn hiệu lực** trên bản mới.

#### Khi được duyệt

- Hệ thống **kiểm tra trùng tên lần cuối**. Nếu trong lúc chờ đã có năng lực cùng tên được đăng ký: không duyệt được, sếp trả lại để đổi tên.
- Khóa nội dung, **cấp mã và thêm năng lực vào danh mục** (trạng thái *Thử nghiệm*) ngay lúc duyệt, không chờ người soạn tải file.
- Tên đã được giữ chỗ (*Chờ soạn khung*, cùng nhóm) thì dùng đúng mục và mã đó, không tạo mục mới.

#### Sửa sau khi đã duyệt

- Bấm **"Tạo bản sửa"** → phiên bản mới ở trạng thái Nháp, giữ nguyên mã.
- Bản đã duyệt trước **vẫn có hiệu lực** đến khi bản mới được duyệt.
- Bản mới đi lại đúng đường: kiểm tra → gửi → sếp duyệt.

> Trong web demo, **người bấm thử đóng vai sếp**: sau khi gửi, màn hình của sếp hiện ngay trong bước 5. Trạng thái duyệt chỉ giữ trong lúc mở trang, tải lại là mất.

#### Tải file (hiện ngay trong bước 5 khi đã có bản được duyệt)

- Xem trước bảng **6 cột**, mỗi năng lực 3 dòng:

| Nhóm | Tên Năng lực | Định nghĩa/Mô tả | Level | Dấu chỉ | Biểu hiện hành vi (mới) |
|---|---|---|---|---|---|

  Nhóm, Tên, Định nghĩa chỉ ghi ở dòng Level 1; các dòng sau để trống, giống file mẫu của sếp. Cột Nhóm có mã đang dùng trong danh mục (ví dụ `NL Cốt lõi (CL09)`); quản trị viên cấp lại mã thì file mang mã mới.
- **Tải CSV** (UTF-8 có BOM để Excel đọc đúng tiếng Việt).
- Chỉ tải được **bản đã duyệt**.
- Năng lực đã được cấp mã và vào danh mục (*Thử nghiệm*) từ lúc duyệt; quản trị viên bấm "Công nhận" để chuyển *Chính thức*.
- Nút "Soạn năng lực khác" quay về bước 1. Nếu soạn lại đúng tên vừa tạo, bước 1 sẽ báo trùng.

## 4. Nối với quản trị viên

| Quản trị viên cài | Ảnh hưởng tới bước |
|---|---|
| Danh mục năng lực | 1 (báo trùng, gần giống) · 5 (kiểm tra trùng lần cuối, cấp mã, thêm danh mục) |
| Kho nguồn chung + thứ tự ưu tiên | 1 (nguồn sẽ dùng) · 4 (nhãn *Từ tài liệu*) |
| Câu hỏi làm rõ | 2 (hỏi những câu nào, tối đa bao nhiêu; ba câu bắt buộc không tắt được) · 4 (cờ nếu thiếu thông tin) |
| Quy tắc chất lượng | 4 (mục nào bị gắn cờ, lý do) |
| Thuật ngữ nội bộ | 4 (phát hiện thuật ngữ, cảnh báo chưa có nghĩa) |
| Khuôn đầu ra (Dấu chỉ) | 4 và 5 (cột Dấu chỉ) |

Trong web demo, mỗi mục quản trị có nút **Xem thử** để nhảy sang đúng bước tương ứng.

## 5. Các tình huống cần nhớ

| Tình huống | Hành vi |
|---|---|
| Trùng hẳn tên | Chặn ở bước 1, nút Tiếp tục khóa, gợi ý đổi tên |
| Gần giống hoặc chỉ khác dấu | Nhắc nhẹ, **không chặn** |
| Tên đang Chờ soạn khung | Cho soạn, dùng mã đã giữ chỗ |
| Đổi thông tin sau khi soạn | Nhắc ở bước 4–5, không chặn |
| Không có nguồn nào hiệu lực | Cảnh báo ở bước 1; mọi mục sẽ là *Từ lời người soạn* hoặc *AI bổ sung* |
| Thiếu câu bắt buộc, hoặc bỏ trống ≥ 2 câu chính | Từ chối soạn ở bước 2 |
| Mục không có thông tin từ người soạn | Gắn cờ ở bước 4 |
| Vẫn còn cờ | Không gửi sếp được (bước 5) |
| Muốn sửa khi đang chờ duyệt | Rút lại → về Nháp (hoặc Trả lại) → sửa → gửi lại |
| Sếp trả lại | Về bước 4, mục có góp ý bị gắn cờ, gửi lại thành phiên bản mới |
| Muốn sửa sau khi đã duyệt | Tạo bản sửa, phải duyệt lại; bản cũ vẫn hiệu lực trong lúc đó |
| Trùng tên phát sinh trong lúc chờ duyệt | Không duyệt được, trả lại để đổi tên |
| Soạn lại tên đã tạo | Bước 1 báo trùng |
| Nguồn ≤ 60 ngày hết hạn | Cảnh báo nhãn vàng ở bước 1 |

## 6. Quy ước tên năng lực

Tên là đầu vào ảnh hưởng nhiều đến chất lượng; nên thống nhất quy ước:

| Nên | Không nên | Vì sao |
|---|---|---|
| Cụm danh từ cụ thể: "Quản trị rủi ro vận hành" | Từ quá rộng: "Tư duy", "Chủ động" | Khó khoanh ranh giới |
| Một năng lực, một ý | Ghép hai ý: "Tuyển dụng và đào tạo" | Khung lẫn hai hành vi, khó chia level |
| Gắn với hành vi quan sát được | Phẩm chất: "Tận tâm", "Nhiệt huyết" | Không viết được biểu hiện hành vi 3 level |
| 2–6 từ | Cả câu | Dễ so trùng, dễ đọc |

Trong 17 năng lực mẫu: nhóm Vai trò đặt tên dạng **"Quản trị + mảng"**; nhóm Cốt lõi là **cụm danh từ mô tả hoạt động**.

**Giới hạn của bản demo:** độ giống chỉ tính theo từ trùng nhau, nên mọi tên bắt đầu bằng "Quản trị…" dễ bị báo gần giống. Bản thật cần so theo ý nghĩa. Vì vậy **mô tả ngắn ở bước 1 quan trọng hơn tên**.

## 7. Đã làm và chưa làm

| Đã làm (bản demo) | Chưa làm |
|---|---|
| Đủ 5 bước, cả nhánh chặn/từ chối | **AI soạn thật** (nội dung là mẫu cố định) |
| Báo trùng/gần giống ngay khi gõ | Độ giống theo ý nghĩa |
| Cờ theo quy tắc, nhãn nguồn, sửa lại ngay | Đọc nội dung file nguồn thật |
| Tải CSV qua được script kiểm tra | Mở thử CSV bằng Excel, gõ thử bằng bộ gõ tiếng Việt |
| Kết nối với 8 mục quản trị | Kiểm chứng chất lượng AI nội bộ (xem `docs/06`) |
| Nhánh Trả lại, Rút lại, Tạo bản sửa, lịch sử phiên bản | Tài khoản riêng cho sếp, thông báo, nhắc khi chờ lâu |
| Khóa nội dung khi chờ duyệt và sau khi duyệt | Lưu khung và lịch sử duyệt sau khi tải lại trang |
| Bắt buộc lý do khi "Xác nhận vẫn dùng", màn hình của sếp | |
| Cấp mã ngay lúc duyệt | |

## 8. Câu cần sếp chốt liên quan

1. Quy ước đặt tên năng lực có bắt buộc không, ai duyệt tên?
2. Ngưỡng "gần giống" bao nhiêu thì nhắc (demo đang dùng 30%)?
3. Mô tả ngắn ở bước 1 là tùy chọn hay bắt buộc?
4. Chỉ một sếp duyệt, hay có nhiều cấp duyệt? (flow đang giả định **một người**)
5. Sếp có được sửa trực tiếp nội dung không? (đang đề xuất **không**, chỉ trả lại kèm góp ý)
6. Có cần nút **"Từ chối hẳn"** (không làm năng lực này nữa) ngoài "Trả lại" không? (đang đề xuất **chưa cần**)
7. "Xác nhận vẫn dùng" có bắt buộc ghi lý do không? (đang đề xuất **có**)
8. Sếp chờ quá lâu thì nhắc sau bao nhiêu ngày?
