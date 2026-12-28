# Flow mới: người dùng tạo cả khung, hai loại tách riêng

> **Bản đang dùng (2026-11-27).** Thay `docs/13` (admin tạo khung, người dùng thêm từng năng lực) và kịch bản `docs/08`.
> Web: `demo/index.html`. Bản trước khi bỏ khung Lãnh đạo: `demo/ban-co-lanh-dao.html`; trước flow mới: `demo/ban-truoc-flow-moi.html`.
> Demo **chưa có AI thật**: soạn bằng kho năng lực mẫu và khuôn câu, chat chỉ hiểu một số câu lệnh.

## 1. Ai làm gì

```
QUẢN TRỊ VIÊN
   Nguồn  ──(1) Đề xuất từ nguồn──▶  Quy tắc AI
     ▲    ◀─(2) quy tắc lọc trùng, gắn cờ──┘
- - -│- - - - - - - - - - - - - - - - - - - - - -
     │ (3) lấy tài liệu
NGƯỜI DÙNG
     ├─▶ Khung Cốt lõi      ─┐ (4) lưu phiên bản
     ├─▶ Khung Chuyên môn   ─┤
     └─▶ Khung của tôi  ◀────┘ ngày tạo, lịch sử; (5) khung Chuyên môn dùng lại làm nguồn
```

**Đã có đăng nhập và phân quyền (2026-12-02), xem `docs/16`.** Quản trị viên: Nguồn, Tài khoản, Quy tắc AI. Người dùng: tạo và xem khung. Máy chủ chỉ chặn người dùng thường đổi Quy tắc AI; tải, sửa, xóa nguồn và khung của nhau thì chưa chặn.

## 2. Hai loại khung, tách bạch

| | Khung Cốt lõi | Khung Chuyên môn |
|---|---|---|
| Áp cho | Toàn công ty | Vị trí, phòng ban, thâm niên |
| Số khung | **Chỉ một** | Nhiều |
| Phải nhập | Không | Vị trí (phòng ban tự nhận), thâm niên không bắt buộc |
| Tài liệu nhận | Giá trị văn hóa, Chiến lược, Tài liệu khác (toàn công ty) | JD, KPI, Chiến lược, Tài liệu khác |
| Không nhận | JD, KPI | Giá trị văn hóa |
| Cách xem tài liệu | Danh sách | **Mạng phòng ban** |
| Nên có | 5–8 năng lực | 4–8 năng lực |
| Mã | `CL` | `CM` |

Hai loại không được trùng tên năng lực. Khi soạn khung Chuyên môn có bảng đối chiếu năng lực Cốt lõi.

## 3. Mạng phòng ban

```
                ┌── Chung cả phòng ........ KPI Kinh doanh
  [Kinh doanh] ─┼── Nhân viên kinh doanh .. JD
                └── Giám đốc kinh doanh ... JD
  Chung toàn công ty ...................... Chiến lược
```

- Gõ vị trí, hệ thống **tự nhận phòng ban** theo thứ tự: trùng chức danh của tài liệu đã có → chức danh chứa tên một mạng đã có → bỏ chữ chỉ cấp bậc ("Nhân viên", "Giám đốc", "Trưởng phòng"…) và địa bàn, phần còn lại là mạng mới.
- Gõ tay phòng ban thì giữ đúng chữ đã gõ. Xóa trống thì tự nhận lại.
- **Gợi ý khi gõ** (2026-11-27): dưới ô Phòng ban hiện các phòng đã có, dưới ô Vị trí hiện các vị trí đã có của phòng đó; gõ không dấu vẫn khớp. Bấm là điền, vẫn gõ tự do được.
- **Tải tài liệu lên tự nhận phòng ban:** ô Vị trí, Phòng ban đang trống thì đoán từ tên file hoặc dòng đầu (ví dụ "JD Giám đốc kinh doanh" → Giám đốc kinh doanh, phòng Kinh doanh; file KPI chỉ nhận phòng ban). Sửa được trước khi lưu.
- **Chọn sẵn:** tài liệu toàn công ty, tài liệu chung của phòng, tài liệu đúng vị trí. Tài liệu của vị trí khác không chọn sẵn.
- Vị trí hoặc phòng chưa có tài liệu được đánh dấu **Vị trí mới** / **Mạng mới**.
- Nhận diện theo chữ, chưa hiểu nghĩa. Chức danh lạ có thể xếp sai, người dùng sửa ô Phòng ban.

## 4. Tải tài liệu

- Người dùng tải được **cả bộ nhiều file** cùng lúc, hoặc dán nội dung.
- Đọc trên máy, không gửi đi đâu: `.docx`, `.xlsx` (mỗi hàng một ý), `.txt`, `.md`, `.csv`. `.pdf` đọc qua máy chủ (xem 2026-12-25). Word, Excel, PDF tối đa 10 MB, `.txt`, `.md`, `.csv` tối đa 2 MB, 20 file mỗi lần.
- Loại tài liệu đoán theo tên file, sửa được trước khi lưu.
- Ý trùng với tài liệu khác (giống từ 80% theo chữ) không lưu lại.
- Mỗi tài liệu giữ **lịch sử các lần tải lên** kèm nội dung từng bản.
- **Không có hạn dùng** (chốt 2026-11-27, cả hai loại khung): chỉ ghi **ngày tải lên**. Khung đã lưu ghi kèm ngày tải lên của từng nguồn đã dùng.
- Thiếu loại tài liệu nên có (Cốt lõi: Văn hóa, Chiến lược; Chuyên môn: JD, KPI) thì **nhắc một câu, không chặn**.
- Tài liệu có bản mới: khung đã dùng nó hiện **Cần rà soát**.

## 5. Tạo khung: một nút, ra bảng luôn (từ 2026-12-28)

| Màn | Làm gì |
|---|---|
| Nhập | Một dòng **Cấp bậc, Vị trí, Thâm niên** (Cốt lõi không có dòng này), tích hoặc tải tài liệu, bấm **Tạo bảng** |
| Bảng | AI đọc tài liệu rồi viết luôn bảng 6 cột. Sửa ngay trong ô, bôi đen chữ để hỏi AI, bấm **Lưu**, rồi **Tải Excel** |

Các mục cũ bên dưới có nhắc "Bước 1, 2, 3, 4" là cách làm trước ngày 2026-12-28.

### Phân biệt 3 level

| | Level 1: Thực hiện | Level 2: Quản trị | Level 3: Dẫn dắt |
|---|---|---|---|
| Làm gì | Làm theo quy trình | Phân tích, xử lý, cải tiến | Đặt ra cách làm chung |
| Phạm vi | Việc của mình | Nhóm, nhiều bên | Cả phòng, công ty |
| Gặp vấn đề | Báo lại, làm theo hướng dẫn | Tự tìm nguyên nhân và xử lý | Ngăn từ trước, dạy người khác |

Demo xếp level theo **động từ đứng sớm nhất**; câu có "cho cả phòng / toàn công ty" xếp Level 3. Mỗi việc ghi lý do, người dùng đổi được.

### AI hỏi lúc nào

- **Bước 2, trước khi soạn** (tối đa 3 câu): level chưa có việc nào (Chuyên môn); giá trị chưa được tả ở một level (Cốt lõi); ý mơ hồ hoặc quá ngắn. Câu trả lời từ 6 từ trở lên mới được dùng: đưa vào đúng level của năng lực soạn từ ý được hỏi; không có thì năng lực nói cùng việc (tên trùng ít nhất nửa số cụm từ, hoặc gần giống ý nguồn); vẫn không có thì **tạo năng lực mới**, không ghi đè năng lực khác. Ghi nguồn "Câu trả lời của bạn", dòng nhắn của AI trên khung báo đã đưa vào đâu. Bỏ trống thì AI tự suy ra.
- **Bước 3:** hai level liền kề gần giống thì AI tự hỏi; level nào cũng có nút **AI hỏi để viết đúng hơn**; câu chat chưa rõ (không biết năng lực nào) thì AI hỏi lại.

### Quản trị viên chỉnh luật hỏi (Quy tắc AI → Câu hỏi của AI)

| Chỉnh được | Mặc định |
|---|---|
| Lời từng câu hỏi (để trống thì dùng câu mặc định) | Mẫu sẵn cho 2 loại khung |
| Bật, tắt từng câu | Cốt lõi tắt Level 2, còn lại bật |
| Số câu tối đa trước khi soạn (0–6) | 3 |
| Ngưỡng ý quá ngắn; riêng KPI | dưới 4 từ; dưới 3 từ |
| Câu hỏi ý mơ hồ (`{ý}`) và hai level gần giống (`{trước}`, `{sau}`) | Bật |
| Cụm chỉ phạm vi rộng (xếp Level 3) | "cho cả phòng", "toàn công ty"… |

Chỉnh ở màn khác: từ mơ hồ, số từ tối thiểu của câu trả lời, ngưỡng gần giống (Chất lượng câu chữ); động từ theo level (Động từ theo Level). Thứ tự hỏi level cố định: Chuyên môn 3, 2, 1; Cốt lõi 3, 1, 2.

### Gen thêm

Nút **Gen thêm** (hoặc gõ "gen thêm") đưa tối đa 5 đề xuất: từ ý chưa có năng lực, từ kho mẫu theo tài liệu đã chọn, và đề xuất chung. **Chỉ thêm khi người dùng bấm.** Đề xuất không có nguồn bị gắn cờ. Khung ít hơn mức tối thiểu thì có lời nhắc.

Giới hạn: đây là mô phỏng theo luật chữ. AI thật cần hiểu nghĩa để xếp level, đặt câu hỏi và viết lại.

## 6. Khung đầu ra: 6 cột cố định

Nhóm · Tên Năng lực · Định nghĩa/Mô tả · Level · Dấu chỉ · Biểu hiện hành vi (mới)

**Không có cột Phòng ban** (chốt 2026-11-27). Mỗi năng lực 3 dòng (Level 1–3). Dấu chỉ do quản trị viên cài. File không ghi phòng ban, vị trí, thâm niên; vị trí hoặc phòng ban nằm trong tên khung và tên file. Khung Chuyên môn tải kèm được khung Cốt lõi, phân biệt bằng cột Nhóm.

## 7. Quy tắc kiểm tra khi lưu

**Chặn lưu**

- Khung chưa có năng lực, tên khung trống hoặc trùng, còn ô trống.
- Hai năng lực trùng tên trong một khung.
- Khung Chuyên môn trùng tên năng lực Cốt lõi, hoặc ngược lại.
- Cùng tên ở khung Chuyên môn khác nhưng khác nội dung. Cách gỡ: đổi tên, lấy nội dung bên kia, hoặc dùng cho cả hai.
- **Không trùng:** còn cặp trùng ý chưa quyết (mục MECE bên dưới).
- **Không sót:** ý cần phủ chưa có năng lực và chưa ghi lý do. Quản trị viên tắt được.
- Còn cờ chưa sửa hoặc chưa ghi lý do giữ.

**Gắn cờ:** không có nguồn; độ dài ngoài 6–60 từ; thiếu dấu chấm; Level 1 dùng động từ cấp cao; từ mơ hồ; hai level liền kề giống quá 60%; định nghĩa không bắt đầu bằng "Khả năng".

**Chỉ nhắc:** số năng lực ngoài khoảng; thiếu động từ của level; gần giống tên Cốt lõi; nguồn bị xóa.

### MECE: không trùng, không sót (chỉnh 2026-11-27)

**Không trùng.** Báo một cặp khi có một trong các dấu hiệu:

| So | Ngưỡng mặc định |
|---|---|
| Tên năng lực | giống từ 55% |
| Định nghĩa | giống từ 55% |
| Một biểu hiện hành vi bất kỳ (kể cả khác level) | giống từ 70% |
| Cả 3 biểu hiện hành vi gộp lại | giống từ 55% |

So trong khung, và **giữa Cốt lõi với Chuyên môn** (kể cả khi khác tên). Xử lý: bỏ một, hoặc giữ cả hai kèm lý do. Với cặp khác khung chỉ bỏ được phía khung đang sửa. **Nội dung đổi thì quyết định cũ hết hiệu lực.** Câu viết theo khuôn chỉ so phần tên công việc; chữ nối ("khả năng", "và", "của"…) không tính khi so hành vi.

**Không sót.** Mọi ý trong nguồn đã chọn rơi vào đúng một trong bốn nhóm, đều nhìn thấy được: đã phủ; còn sót; bỏ qua kèm lý do; **ngoài phạm vi** kèm lý do (thái độ chung thuộc Cốt lõi, câu chung chung hoặc quá ngắn, Chiến lược đối với khung Chuyên môn) và đưa vào kiểm tra được. **Bản đồ phủ** cho xem từng ý vào năng lực nào, và báo ý được nhiều năng lực cùng dùng.

**Giới hạn.** So theo chữ, nên hai năng lực cùng nghĩa viết bằng từ khác vẫn lọt. "Đã phủ" dựa trên liên kết giữa năng lực và ý nguồn, chưa kiểm nội dung có thật sự nói đúng ý đó. Chỉ kiểm sót trong phạm vi tài liệu đã chọn. Cần AI thật và người duyệt.

## 8. Quy tắc khác

- Cả công ty chỉ một khung Cốt lõi. Cùng vị trí, thâm niên: không hỏi nữa (bỏ 2026-12-25), cứ tạo khung mới, tên tự đánh số.
- Thâm niên quyết định bộ năng lực.
- Mã cấp khi lưu; cùng tên thì cùng mã.
- **Khung Lãnh đạo: tạm gỡ** (2026-11-27).

## 9. Kịch bản demo 5 phút

1. **Khung Cốt lõi** → **Dùng tài liệu mẫu** → **AI soạn** → giữ một trong hai năng lực đồng đội, ghi lý do cho năng lực AI tự thêm → lưu.
2. **Khung Chuyên môn** → gõ "Nhân viên kinh doanh": thấy mạng Kinh doanh → **Phân tích level**: Level 3 chưa có việc → trả lời câu AI hỏi → soạn → xem bảng 6 cột, thử **Gen thêm**.
3. Xử lý **Không trùng**, **Không sót**, ghi lý do cho "Đàm phán hợp đồng" → lưu.
4. Tạo tiếp với "Giám đốc kinh doanh": cùng mạng, bộ năng lực khác.
5. Gõ "Trưởng phòng Nhân sự" → **Mạng mới** → tải vài file Word, Excel → soạn.
6. **Khung của tôi**: ngày tạo, lịch sử phiên bản. **Nguồn → Khung Chuyên môn**: toàn bộ mạng.

## 10. Còn thiếu để dùng thật

AI thật (và quyết định tài liệu nào được gửi cho dịch vụ nào), đọc `.pdf`, máy chủ và cơ sở dữ liệu, đăng nhập và phân quyền, so trùng và nhận phòng ban theo nghĩa thay vì theo chữ. Đầu vào cho AI nên có thêm: ví dụ hành vi theo từng giá trị, việc ở mức phân tích và dẫn dắt trong JD, KPI có mức đạt, một khung mẫu đã duyệt.

## 11. Luồng đã đủ để soạn chưa (chạy thử 2026-11-27)

Cả sáu trường hợp đi từ nguồn đến file CSV đủ cột (nay là 6 cột), không ô bắt buộc nào trống: Cốt lõi; Chuyên môn cho nhân viên, giám đốc, kỹ sư; phòng mới tự tải tài liệu; vị trí mới chưa có JD.

Đủ **về luồng**, chưa đủ **về chất lượng nội dung**:

- Tài liệu người dùng tải lên được viết theo khuôn câu, cần AI thật.
- Khung Nhân viên kinh doanh mẫu: chỉ 3 trên 21 level có việc tương ứng trong JD, 18 level là suy ra.
- Vị trí chưa có JD vẫn soạn được từ KPI, toàn bộ level là suy ra.

## 12. Thay đổi 2026-11-27 (bản 4)

- **Bỏ ô Phòng ban.** Khung Chuyên môn chỉ nhập **Vị trí** (có gợi ý vị trí đã có). Hệ thống tự nhận nhóm từ chức danh để tìm tài liệu; tài liệu liên quan **tự hiện** và được chọn sẵn: đúng vị trí, dùng chung cùng nhóm, toàn công ty. Khung trùng xét theo vị trí và thâm niên.
- **Nguồn khung Chuyên môn dạng mạng theo từ khoá** (đưa lại ngày 2026-11-27 sau khi từng đổi sang một bảng): hệ thống bỏ chữ chỉ cấp bậc trong chức danh, phần còn lại là từ khoá (ví dụ “Giám đốc kinh doanh” → “Kinh doanh”). Mạng: **Từ khoá → Dùng chung / từng vị trí → tài liệu**, dùng ở màn Nguồn và bước 1 (nhánh đúng vị trí lên đầu; từ 2026-12-24 chỉ hiện từ khoá của vị trí đang gõ). Tài liệu toàn công ty đứng riêng. Không hiện chữ “Phòng ban”. Khung Cốt lõi vẫn là bảng. Ô tải lên chỉ còn "Dùng cho": gõ vị trí, hoặc gõ tên nhóm (ví dụ "Kinh doanh") nếu dùng chung.
- **Đầu ra chỉ là khung năng lực**: khi đọc tài liệu, tự bỏ tiêu đề mục; với JD và tài liệu khác còn bỏ thông tin chung, mục yêu cầu ứng viên, mục quyền lợi. Không có bước duyệt thêm: ô tải lên chỉ báo số dòng đã lọc; ở bước 3 các dòng đó (trừ tiêu đề) nằm trong danh sách ngoài phạm vi, đưa lại được. Demo nhận theo chữ.
- **Bỏ ý trùng chỉ trong phạm vi đi cùng nhau** (toàn công ty, dùng chung cùng từ khoá, đúng vị trí). Hai vị trí khác nhau có nhiệm vụ giống nhau thì giữ cả hai. Thay quy tắc cũ so với mọi tài liệu. Ý bị bỏ được báo sau khi lưu.
- **Tự nhận vị trí khi tải file**: chỉ tự điền khi tên file hoặc dòng đầu là một chức danh (nhân viên, trưởng phòng, kỹ sư…, hoặc kết thúc bằng “viên”, “trưởng”), hay chứa từ khoá đã có (khi đó coi là dùng chung của từ khoá). Không chắc thì để trống và nhắc người tải. Ưu tiên dòng “Vị trí: …” trong tài liệu; tên không dấu vẫn khớp với vị trí có dấu. Nhiều file chọn cùng lúc dùng chung một ô “Dùng cho”.
- **Tài liệu đã dùng cho khung nào** (màn Nguồn, cả hai loại): tên khung (bấm mở được), trạng thái (bản nháp, đã lưu vN, mới thêm chưa lưu), bản tài liệu đã dùng, cảnh báo “Tài liệu đã có bản mới”. Tính theo bản lưu mới nhất và bản đang soạn, không tính phiên bản cũ đã bỏ nguồn. Xóa tài liệu đang dùng thì nhắc số khung.
- **Câu hỏi động**: điền đúng vị trí (`{vị trí}`) hoặc từng giá trị văn hóa (`{giá trị}`) trong nguồn, kèm dòng "Vì sao hỏi". Câu trả lời của câu hỏi gắn giá trị được đưa vào năng lực của giá trị đó.
- **Chỉ hỏi level còn thiếu** ở cả hai khung. Chuyên môn: level mà JD chưa có việc nào. Cốt lõi: level (trong các level đang bật) mà còn giá trị chưa được nguồn tả. Nguồn được tính là đã tả khi có câu rõ dạng “Tên giá trị: việc làm…” chứa động từ hoặc cụm phạm vi của level đó; ý đó được gắn nhãn level ở bước 2. Mọi giá trị đã đủ thì không hỏi level đó. Demo nhận bằng chữ, chưa hiểu nghĩa.
- **Hỏi động trong giới hạn**: AI gom mọi chỗ còn thiếu rồi tự chọn, tối đa bằng số quản trị viên đặt (0–6, mặc định 3), thiếu ít thì hỏi ít, đủ rõ thì không hỏi, không hỏi trùng. Cốt lõi: mỗi câu một giá trị và một level, xen kẽ Level 3, Level 1, ý mơ hồ, trải đều các giá trị. Chuyên môn: level chưa có việc (3, 2, 1) rồi ý mơ hồ. Người dùng thấy số câu, giới hạn và số chỗ không được hỏi. Giới hạn chỉ áp cho bước 2; câu hỏi khi chỉnh ở bước 3 không tính.
- **Bỏ chat với AI.** Mỗi năng lực có **Gen lại**: chọn phần (cả năng lực, định nghĩa, Level 1–3) và **bắt buộc ghi yêu cầu**. Xem được lệnh sẽ gửi AI. Lời của AI hiện thành một dòng trên khung.
- **Từ mơ hồ không được có trong khung**: là lỗi chặn lưu, không giữ kèm lý do được; câu trả lời và yêu cầu gen lại có từ mơ hồ cũng không được dùng.
- **Lệnh gửi AI**: màn mới trong Quy tắc AI và file `config/ai-rules.json`. Chi tiết ở `docs/15-noi-gemini.md`.

## 13. Thay đổi 2026-12-02 (làm thật)

- Bỏ chữ demo và tài liệu mẫu; dữ liệu chung nằm ở máy chủ (Supabase), phần đang soạn dở nằm ở trình duyệt từng người.
- **Gen lại: yêu cầu không còn bắt buộc** (để trống thì AI tự viết lại tốt hơn; bấm gợi ý là chạy ngay). Đã bỏ nút "Xem lệnh sẽ gửi AI" ở từng năng lực và nút "AI hỏi để viết đúng hơn" ở từng level (xem lệnh ở Quy tắc AI → Lệnh gửi AI). Các mục 5 và "Từ mơ hồ" ở trên về Gen lại bắt buộc ghi yêu cầu nay không còn đúng.
- Thêm nút **AI soạn tất cả N ý còn thiếu** (mục Không sót và bước Lưu).
- AI lỗi hoặc chưa nối thì báo lỗi và cho thử lại, không tự sinh khung từ kho mẫu.
- **Khung của riêng từng người (2026-12-02):** mỗi khung Chuyên môn ghi người tạo, chỉ người đó và quản trị viên thấy. Khung Cốt lõi dùng chung, chỉ quản trị viên tạo và sửa; người dùng thường chỉ xem và tải. Bảng đối chiếu trùng chỉ so với khung của chính mình và Cốt lõi, nên hai người cùng đặt tên năng lực giống nhau ở hai khung riêng không bị chặn lẫn nhau.
- **Xuất file nhiều định dạng (2026-12-02):** sau khi lưu, tải về dạng **Excel (.xlsx)**, **Word (.docx)**, **CSV**, **JSON** hoặc **PDF (in)**, kèm hoặc không kèm khung Cốt lõi. Vẫn đúng 6 cột. Excel có thêm sheet Thông tin (khung, loại, phiên bản, nguồn đã dùng), gộp ô tên và định nghĩa theo từng năng lực, cố định dòng tiêu đề. Word in ngang khổ A4. File dựng ngay trong trình duyệt.
- **Tài liệu có người tải lên (2026-12-03):** người dùng tải tài liệu như bình thường ở bước 1 khung Chuyên môn. Mọi người đều thấy và dùng được mọi tài liệu; chỉ người tải lên (và quản trị viên) sửa hoặc xóa. Xóa tài liệu đang được khung của người khác dùng thì khung đó hiện "Nguồn đã bị xóa" ở phần Cần rà soát. Máy chủ giữ nguyên tài liệu của người khác dù máy khách gửi lên danh sách thiếu.
- **Cốt lõi mở cho mọi người (2026-12-03, thay mục trước):** người dùng thường tạo (khi công ty chưa có), sửa, lưu phiên bản và tải khung Cốt lõi. Vẫn chỉ một khung cho cả công ty: người tạo sau bị từ chối kèm báo rõ và nhận bản đã có. Chỉ người tạo hoặc quản trị viên xóa Cốt lõi. Hai người cùng sửa một khung cùng lúc thì bản lưu sau thắng.
- **Phiên bản đã lưu là bản chốt (2026-12-03):** không sửa đè, không xóa riêng một phiên bản, kể cả quản trị viên. Sửa tiếp rồi Lưu thì thêm phiên bản mới (v2, v3...). Máy chủ chặn mọi yêu cầu làm đổi hoặc bớt phiên bản cũ. Xóa cả khung (cùng lịch sử) vẫn được với người tạo và quản trị viên.
- **Bước Soạn & chỉnh dễ đọc hơn (2026-12-04):** khung (bảng 6 cột) nằm trên; phần **Kiểm tra trước khi lưu** nằm dưới và không có trong file xuất. Câu chưa dùng quá 5 thì thu gọn; có nút **Bỏ qua tất cả** (bấm hai lần, đưa lại được). Đã bỏ nút soạn năng lực cho tất cả câu còn thiếu vì sẽ sinh mỗi câu một năng lực.
- **Hướng dẫn tài liệu (2026-12-04):** bước Chọn nguồn và trang Nguồn có khung "Nên tải tài liệu gì?": mức cần thiết, đã có hay chưa, cách viết, ví dụ, file mẫu Word. Tên tài liệu như biên bản họp, hợp đồng, slide, email được gắn cảnh báo không hợp làm nguồn (không chặn).
- **Vị trí không dấu (2026-12-16):** vị trí và phòng/từ khoá được gom theo chữ **không dấu**: "Ho tro khach hang" và "Hỗ trợ khách hàng" là một nhóm, một vị trí. Hiển thị luôn dùng bản có dấu (nhiều dấu hơn). Khi lưu tài liệu, các tài liệu cùng vị trí mà đang viết không dấu được đổi về bản có dấu nếu người dùng được sửa tài liệu đó. Khung đã trùng vị trí (có/không dấu) cũng được nhận là trùng. Khung "Nên tải tài liệu gì?" gập bằng mũi tên, mặc định thu gọn.
- **Đề xuất thuật ngữ chặt hơn (2026-12-16):** chỉ nhận từ viết tắt in hoa 2–6 chữ cái **không dấu**; bỏ chữ có dấu viết hoa (GIỮ, KẾT, NỐI) và các dòng viết hoa toàn bộ. Mỗi đề xuất ghi số lần thấy, xếp nhiều nhất lên đầu. **Phải điền nghĩa (từ 2 từ) mới đưa vào được Thuật ngữ.** Thuật ngữ chưa có nghĩa hiện cảnh báo, có nút xóa hàng loạt; AI vốn đã bỏ qua các thuật ngữ này. Trang ghi rõ đề xuất do quy tắc cố định, không phải AI.
- **Gợi ý nghĩa thuật ngữ (2026-12-16):** mỗi thuật ngữ đề xuất có nút **Gợi ý nghĩa**. Trước hết tìm nghĩa ghi ngay trong tài liệu (`CBNV (cán bộ nhân viên)`, `Cán bộ nhân viên (CBNV)` khớp chữ cái đầu, `CBNV: cán bộ nhân viên`). Không có thì hỏi AI (tác vụ `term`, tối đa 35 giây), AI không chắc thì để trống. Nghĩa chỉ điền vào ô, có ghi nguồn (tài liệu hay AI đoán); người dùng kiểm tra rồi bấm Đưa vào quy tắc mới lưu.
- **Sửa 4 lỗi nặng từ góp ý của anh chị (2026-12-21, lượt P0):**
  - **Hết "dính tài liệu" giữa các tài khoản:** chỉ Văn hóa/Chiến lược toàn công ty do quản trị đặt được tích sẵn (Cốt lõi: cả hai loại; Chuyên môn: chỉ Chiến lược). Tài liệu người khác tải, dù cùng từ khoá, chỉ hiện để tham khảo, không bao giờ tự tích; ai cũng tích và bỏ tích được. Gõ lại vị trí không còn xóa các lựa chọn đã tích. Kiểm tra trùng khi tải lên chỉ so với tài liệu của chính bạn và của quản trị. Mọi người đều thấy tên người tải.
  - **Lỗi ngầm khi vị trí trùng vị trí đã có:** `splitScope` gán lại hằng số nên báo lỗi, có thể làm tải tài liệu lên không được. Đã sửa.
  - **AI đọc khung cũ:** thêm loại tài liệu **Khung năng lực cũ (tham khảo)** (kèm file mẫu). Khung cũ tải lên và khung đã lưu đều gửi qua `referenceFrameworks` ở cả bước phân tích, soạn và gen thêm, kèm lệnh bắt buộc tham khảo. Khung cũ không bị đòi phủ như ý nguồn. Sau khi soạn, khung ghi một dòng "Đã nạp vào lệnh gửi AI…" (tên nguồn, số ý, ký tự); máy chủ in `[AI] …` để đối chiếu. Tài liệu quá 250.000 ký tự thì báo lỗi rõ, không tự cắt bớt.
  - **Gen lại không còn giống hệt:** nhiệt độ lấy mẫu của gen lại 0,95 (soạn khung vẫn 0,3); lệnh bắt buộc viết khác rõ rệt và gửi kèm các bản trước; kết quả giống bản hiện tại thì tự thử lại, hết 3 lần vẫn giống thì báo và không ghi đè.
  - **Khung Cốt lõi:** tải JD/mô tả công việc vào Cốt lõi sẽ có nhắc "thuộc khung Chuyên môn". File test (biên bản kick-off coaching) trên bản thật cần quản trị bấm xóa ở trang Nguồn.
- **P1 lượt 2: dữ liệu và backend (2026-12-21):**
  - **Hai bộ Level:** khung Chuyên môn có **Nhóm cấp bậc** (Cán bộ quản lý / Nhân viên), tự đoán theo chức danh, đổi được. Nhân viên: Level 3 là chủ động dẫn dắt nghiệp vụ, khách hàng, tình huống phức tạp, không ban hành quy trình cho cả phòng. Mỗi nhóm có phạm vi, ví dụ, động từ và danh sách động từ cấp cao riêng (`S.cfg.rules.nv`). Quản trị có hai tab ở **Động từ theo Level** và **Chất lượng câu chữ**. Nhóm được gửi cho AI (`levelGroup`) ở phân tích, soạn, gen lại, gen thêm, sửa cả khung; khung cũ mặc định Cán bộ quản lý. Danh sách động từ vẫn chỉ là tham khảo.
  - **Lịch sử phiên bản từng năng lực:** mỗi lần gen lại, khôi phục, quay lại bản trước hay sửa cả khung đều thêm một bản (`it.hist`, tối đa 12, có người làm, giờ, yêu cầu đã nhập); phần sửa tay được ghi lại trước khi đổi. Nút **Lịch sử** mở danh sách Ver 1, Ver 2, … "Vừa gen", so sánh theo từ (chữ mới xanh, chữ bỏ gạch) và **Khôi phục** (tạo thêm bản mới, không mất bản nào).
  - **Gen lại theo ô:** thêm phần **Tên năng lực** (chỉ đổi tên, giữ định nghĩa và 3 level; kiểm tra không trùng tên, không mơ hồ), định nghĩa, từng Level. AI bị bắt buộc trả đúng trường của phần đó (trước đây có lúc trả thiếu rồi coi như không đổi). Xong có thông báo nhỏ và tô sáng chỗ vừa đổi 4 giây.
  - **Chỉnh sửa cả khung bằng AI:** nhập một yêu cầu cho cả khung, AI chỉ trả những năng lực thật sự sửa; hiện so sánh cũ/mới, tích chọn từng năng lực rồi mới **Áp dụng** (tác vụ `frameedit`).
  - **Tên tài liệu chuẩn:** tải lên phải có Loại, Vị trí/Bộ phận và **Năm/phiên bản**; tên tự ghép `[JD] - Nhân viên bán hàng - 2026`. Trùng thì thêm tên file gốc. Tên file gốc và ghi chú ngắn được lưu kèm, không dùng làm tên.
- **P1 lượt 3: giao diện (2026-12-21):**
  - **Nguồn:** mỗi tài liệu có **Xem nội dung** và **Tải bản đã đọc (.txt)** (hệ thống chỉ giữ phần chữ đã đọc, không giữ file gốc). File vừa chọn có **Xem trước**, báo "File có N dòng, đọc được M dòng" và cảnh báo khi bỏ hơn 40%. PDF có khung cảnh báo rõ ngay ở ô tải lên.
  - **Bỏ "Đổi nguồn":** thay bằng khung **Nguồn đã dùng để tạo khung**, chỉ xem (bấm tên nguồn để xem nội dung). Muốn nguồn khác thì tạo khung mới.
  - **Bước 2 đổi thứ tự:** trả lời câu AI hỏi thêm trước, bảng "AI xếp level thế nào" sau. Màn soát khung mở sẵn dạng từng năng lực gập mở, có dải **Tổng quan** bấm vào nhảy tới năng lực.
  - **Quay lại:** bấm các bước 1, 2 trên thanh bước (hoặc nút **Xem lại nguồn**) để xem lại lựa chọn và câu trả lời đã dùng, rồi **Quay lại khung đang soạn**. Không mất chỉnh sửa nào.
  - **Gen lại tại chỗ:** hộp gen lại và Lịch sử hiện ngay dưới năng lực đang sửa (cả dạng bảng), có nội dung hiện tại để đối chiếu, không nhảy trang, và không tự chuyển chế độ xem. Xong có thông báo và tô sáng.
  - **Lá cờ:** nút "Cần xem" hiện lý do và cách xử lý khi bấm hoặc rê chuột.
  - **Hướng dẫn ban đầu:** hộp hiện lần đầu, mở lại bằng dấu **?** ở đầu trang.
  - **Khung của tôi / Khung tham khảo chung:** hai tab; khung Cốt lõi và khung người khác nằm ở tab tham khảo.
- **Bước 2 mới và phần còn thiếu của P0/P1 (2026-12-21):**
  - **Bước 2 "Hỏi & dự kiến":** AI hỏi trước, rồi bấm **Xem năng lực dự kiến** để AI soạn danh sách ngay tại Bước 2. Danh sách gập mở, sửa được tên, định nghĩa, 3 level; thêm năng lực được. Bảng AI xếp việc vào level thu gọn lại.
  - **Mỗi năng lực có 3 lựa chọn:** *Đưa vào*; *Chưa rõ* (vẫn vào khung, gắn cờ, phải bấm **Đã rõ** hoặc xử lý cờ thì mới lưu được); *Bỏ* (không vào khung, không vào file xuất, lấy lại được ở mục Đã bỏ). Ý nguồn chỉ thuộc năng lực đã bỏ thì không bị báo sót.
  - **Đưa N năng lực vào khung** không gọi AI lần nữa. Soạn lại danh sách giữ tối đa 5 lần soạn, bấm "Lần 1, Lần 2" để đổi qua lại. Quay lại Bước 1 rồi sang Bước 2 mà không đổi nguồn thì dùng lại kết quả phân tích.
  - **Lệnh AI:** đọc hiểu công việc sau câu chữ, không đổi từng dòng JD thành một năng lực. Khung Chuyên môn phải có ít nhất 1 năng lực nền tảng mà vị trí cần dù JD không viết (ví dụ JD tư vấn bán hàng thì có giao tiếp). Thâm niên được gửi ở cả soạn, gen lại và sửa cả khung.
  - **Nhãn nguồn:** *Từ tài liệu nguồn*, *Đề xuất nền tảng theo vị trí* (kèm lý do), *Từ câu trả lời của bạn*, *Bạn tự thêm*, *AI tự thêm, chưa có nguồn*. Nhãn không vào file xuất. Trước đây khi chỉ có một tài liệu, ý không khớp dòng nào vẫn bị ghi là lấy từ tài liệu đó; đã bỏ.
  - **Lịch sử cả khung:** chụp lại cả khung khi soạn, sửa cả khung bằng AI, soạn lại, khôi phục (tối đa 8 bản). Xem khác bản trước, khôi phục được. Xem lại Bước 2 có nút **Soạn lại cả khung**.
  - **Bước 1:** khung Chuyên môn không bắt buộc JD/KPI, chỉ cần vị trí. Màn chọn nguồn ghi rõ "Tích tài liệu nào, AI đọc tài liệu đó". Tên người tải hiện ở mọi tài liệu, cho mọi người. Quản trị cũng có nút tải bản đã đọc.
  - **Sửa lỗi:** thêm gợi ý thứ hai trong Gen thêm bị lấy nhầm mục.
- **Xem và dùng khung Chuyên môn của người khác (2026-12-21):** khung Chuyên môn **đã lưu** (có phiên bản) hiện cho mọi người ở tab "Khung tham khảo chung": xem, tải về, và nút **Dùng khung này để tạo khung mới** (chọn sẵn làm nguồn ở Bước 1, tự điền vị trí). Bản nháp chưa lưu vẫn chỉ người tạo và quản trị viên thấy. Người khác không sửa, không xóa được: máy chủ bỏ qua mọi thay đổi gửi lên cho khung không phải của mình. Khung của người khác không tính vào kiểm tra trùng tên, trùng năng lực của bạn. Mọi người đều thấy tên người tạo. Thay `visible_frame` và `_merge_frames` ở `scripts/knl_auth.py` (đã cập nhật câu cũ "chỉ người tạo thấy" ở mục 13).
- **Nói rõ năng lực kế thừa từ khung cũ (2026-12-21):** AI có thêm nhãn `basis: reference`; web hiện nhãn "Kế thừa từ khung cũ" kèm tên khung cũ ở mục "Vì sao AI đề xuất". Nếu AI lỡ gắn "nền tảng", web đối chiếu tên với khung cũ đã chọn để sửa nhãn. Khung Chuyên môn có khung cũ mà AI không kế thừa năng lực nào, hoặc quá 3 năng lực nền tảng, thì bị yêu cầu soạn lại (tối đa 3 lượt).
- **Đọc đúng file khung cũ dạng bảng 6 cột (2026-12-21):** hàng Level 2, 3 để trống Nhóm/Tên/Định nghĩa (ô gộp) nên trước đây mất tên năng lực. Giờ .xlsx và .csv có đầu cột "Tên Năng lực" và "Level" được điền lại từ hàng trên, mỗi ý mang đủ tên năng lực. Chưa xử lý bảng trong .docx.
- **Nhiều khung Cốt lõi, mỗi người một bộ (2026-12-21):** bỏ quy tắc "cả công ty chỉ một khung Cốt lõi". Khung Cốt lõi giờ giống khung Chuyên môn: ai cũng tạo được nhiều khung, tên mặc định "Khung Cốt lõi · tên người tạo", chỉ người tạo (và quản trị viên) sửa/xóa. Khung đã lưu hiện cho mọi người ở tab "Khung tham khảo chung" để xem, tải, và dùng làm nguồn tạo khung Cốt lõi mới; bản nháp vẫn riêng tư. Khung Chuyên môn đối chiếu "không trùng Cốt lõi" với khung Cốt lõi của chính người đó; chưa có thì lấy các khung đã lưu của người khác. File xuất kèm Cốt lõi cũng theo thứ tự đó. Máy chủ: `_merge_frames` và `visible_frame` dùng một luật cho mọi loại khung.
- **Xem và tải khung "Từ lịch sử" ngay ở Bước 1 (2026-12-21):** mỗi khung đã lưu trong danh sách nguồn (của mình hay của người khác, Cốt lõi hay Chuyên môn) có thêm "Xem nội dung" (tên, định nghĩa, 3 level), "Tải Excel (.xlsx)" và "Mở trang khung" để tải Word, PDF, CSV, JSON.
- **Đọc tài liệu kỹ hơn, không mất ý (2026-12-21):** (1) bảng trong .docx: mỗi hàng thành một dòng, các ô nối bằng dấu gạch (trước đây mỗi ô một dòng, mất liên hệ giữa tên chỉ tiêu và con số); (2) .xlsx: đọc cả ô số (mục tiêu, tỷ lệ), trước đây bị bỏ; (3) dòng ngắn nhưng có số (ví dụ "95%") được giữ; (4) giới hạn 200 ý nâng lên 2000 và có cảnh báo khi vượt, không cắt âm thầm. Vẫn chưa đọc: PDF, ảnh, đầu/cuối trang, hộp văn bản.
- **Giao diện người dùng gọn hơn (2026-12-22):** bớt chữ giải thích ở cả 4 bước; bước đổi tên thành "Trả lời" và "Chỉnh sửa"; "Vì sao hỏi?" bấm mới mở; "Nguồn đã dùng" gói một dòng; bỏ dãy nút tổng quan trùng với danh sách; nút "Bỏ qua" không bắt gõ lý do (hệ thống tự ghi "Không đưa vào khung"). Dòng đầu chỉ là tên tài liệu ("KPI nhân viên …", "Mô tả công việc …") không còn bị tính là ý sót.
- **Hướng dẫn từng bước (2026-12-22):** nút "Hướng dẫn" ở thanh bước và trang Khung của tôi, mở đúng bước đang đứng; mỗi bước liệt kê nút phải bấm và mục "Nếu bị kẹt"; có riêng phần dùng khung có sẵn. Đổi tên nút trên màn hình thì sửa cả `GUIDE` trong `demo/index.html`.
- **Sửa lỗi khi nhiều người cùng dùng (2026-12-22):** hai người lưu cùng lúc không còn bị cấp trùng mã năng lực; mã đã cấp không ai ghi đè hoặc xóa được; người tạo và quản trị viên cùng lưu một khung thì giữ đủ các phiên bản, bản sau xếp tiếp số; hết phiên giữa chừng, đăng nhập lại (cùng tab) thì phần đang gõ vẫn còn; đổi mật khẩu thì các máy khác bị thoát.
- **Bỏ nút thừa (2026-12-22):** Bước 1 bỏ "Khung đã tạo" (trùng menu Khung của tôi), "Mở trang khung" (tải Word, PDF ở trang Khung tham khảo chung hoặc Khung của tôi), các nút "Tải tài liệu lên" lặp lại. Bước 3 mỗi năng lực chỉ còn một nút **Gen lại**, chọn phần cần viết trong hộp mở ra; bỏ "Bỏ hết" (dùng dấu X). Hướng dẫn bỏ "Trước / Sau" (dùng các thẻ bước). Quy tắc AI bỏ công tắc "Dùng AI thật" và ô chọn nhà cung cấp (chỉ có tác dụng với phiên của người bấm, tắt đi là Bước 2 không chạy), bỏ câu hỏi "Hai level gần giống" (màn soạn không còn dùng). "Khôi phục mặc định" ở Khuôn đầu ra phải bấm hai lần. "Xét lại tất cả" đưa lại mọi ý đã bỏ qua.
- **Quyền xóa tài liệu (2026-12-22):** ở Bước 1, khi tích chọn hay xem gợi ý, chỉ xóa được tài liệu của chính mình, kể cả quản trị viên. Tài liệu của người khác chỉ quản trị viên xóa được, và chỉ ở trang **Nguồn**. Người dùng có lách qua giao diện thì máy chủ vẫn giữ lại tài liệu đó.
- **Định nghĩa 3 level sửa được (2026-12-22):** ở **Quy tắc AI → Động từ theo Level**, mỗi level có ô **Định nghĩa** và **Ví dụ** sửa thẳng, riêng cho Cán bộ quản lý (dùng cả cho khung Cốt lõi) và Nhân viên. Bản mặc định viết lại theo cột Dấu chỉ của file mẫu, thêm phạm vi và cách xử lý khi gặp vấn đề. Chỉ định nghĩa được gửi cho AI; ví dụ chỉ cho người đọc (đã thử gửi kèm, AI chép lại câu ví dụ). Để trống thì dùng bản mặc định. Lưu ở `S.cfg.rules.scope/example` và `S.cfg.rules.nv.scope/example`.
- **Quy tắc AI không còn chỗ viết cứng (2026-12-22):** chỉ quản trị viên sửa, máy chủ chặn người dùng thường.
  - **Lệnh gửi AI:** sửa thẳng Luật chung, lệnh của từng việc và lệnh giải nghĩa từ viết tắt (`S.cfg.prompts`). Chữ trong `{ }` do web tự điền từ các trang khác; xóa mất thì có cảnh báo. Mỗi ô có "Khôi phục mặc định". Bản mặc định cho ra lệnh giống hệt trước đây.
  - **Khuôn đầu ra:** tên 6 cột (`S.cfg.cols`), chữ ở cột Nhóm (`S.cfg.groupNames`), số năng lực mỗi loại khung, số năng lực nền tảng, số đề xuất Gen thêm, độ dài tên (`S.cfg.rules.size`), bật tắt bắt buộc kế thừa khung cũ (`rules.inherit`). Phiên bản đã lưu giữ tên cột lúc lưu.
  - **Chất lượng câu chữ:** bật tắt chặn từ mơ hồ (`rules.vagueBlock`) và dấu chấm cuối câu (`rules.period`).
  - **Động từ theo Level:** danh sách chức danh tính là cán bộ quản lý (`rules.managers`). **Câu hỏi của AI:** tối đa 0–20 câu.
  - Vẫn giữ cố định vì là khung xương của web và file: đủ 6 cột, 3 level, 2 nhóm cấp bậc, khuôn JSON AI trả về, không lưu khi trùng tên hoặc còn ô trống.
- **Nơi đặt tài liệu (2026-12-22):** quản trị viên tải lên ở trang Nguồn thì web bắt buộc hỏi "Đặt tài liệu này ở đâu?" (`doc.place`). Trang Nguồn có bốn tab tương ứng, đổi nơi đặt lúc nào cũng được.
  - **Tải nhiều file một lần (tối đa 20):** mỗi file có Loại, Đặt ở đâu, Vị trí, Năm riêng, web điền sẵn theo tên và nội dung file (`fillFile`): JD, KPI vào Chuyên môn; Văn hóa vào Cốt lõi; loại khác để trống cho người tải chọn. Ô chưa đoán được hiện màu vàng. Thiếu nơi đặt hoặc năm thì không lưu và báo đúng tên file. Có hàng "Đặt tất cả vào cùng một nơi". Ở phía người dùng, vị trí mặc định là vị trí của khung đang tạo.

  | Nơi đặt | `place` | Ai thấy | AI dùng thế nào |
  |---|---|---|---|
  | Khung Cốt lõi | `core` | Mọi người | Khi người dùng chọn |
  | Khung Chuyên môn | `cm` | Mọi người | Khi người dùng chọn |
  | Mặc định (tài liệu nền) | `all` | Chỉ quản trị viên | Tự kèm cho mọi khung |
  | Để sau (tab Chưa phân loại) | `later` | Chỉ quản trị viên | Chưa dùng |

  - **Tài liệu cũ** chưa có `place` thì theo loại như trước. "Tài liệu khác" của quản trị viên chưa bật Mặc định, hoặc từng bật nhưng giới hạn phạm vi, thì vào Chưa phân loại. Từng bật cho mọi khung thì thành Mặc định.
  - **Tài liệu người dùng tải** theo loại như trước, không bị hỏi. Quản trị viên bấm "Thêm vào Mặc định" thì web chép một bản để AI dùng cho mọi khung, bản của họ giữ nguyên (`copyOf`, chỉ chép một lần).
  - **Ẩn ở máy chủ** (`filter_state`, `place_of` trong `scripts/knl_auth.py`): trình duyệt người dùng chỉ nhận mã tài liệu Mặc định và Chưa phân loại, không có tên hay nội dung. Khung của người khác từng trích các tài liệu này thì bị che câu trích. `placeOf` ở `demo/index.html` phải khớp với máy chủ.
  - **Tự kèm ở máy chủ** (`attach_background` trong `scripts/server.py`): thêm `companyContext` khi soạn khung, gen lại, gen thêm. Không kèm lúc AI đặt câu hỏi và khi sửa cả khung. Tên tài liệu không gửi cho AI.
  - Mặc định chỉ là định hướng: không tính ý bị sót. Từ 2026-12-25, tài liệu Mặc định **không** thay cho nguồn: khung Cốt lõi vẫn phải chọn tài liệu.
  - Mặc định dài hơn 150 ý (đổi được ở Khuôn đầu ra) thì AI tự rút gọn (`doc.brief`), quản trị viên sửa được. Chưa rút gọn xong thì AI chưa dùng, tab Mặc định hiện cảnh báo.
  - Năng lực rút từ đây mang nhãn **Theo định hướng công ty** (`origin: "comp"`, `item.comp` là mã tài liệu); quản trị viên thấy thêm tên tài liệu.
  - Giới hạn: câu lệnh do trình duyệt gửi lên, nên người rành kỹ thuật vẫn có thể gài lệnh để AI kể lại nội dung tài liệu Mặc định. Tài liệu tuyệt mật thì không đưa vào.
- **AI đọc tài liệu để gợi ý quy tắc (2026-12-22):** quản trị viên tải tài liệu lên ở trang Nguồn thì AI tự đọc (`AI_TASKS.scan`, `runScans`), rồi hiện ngay dưới tài liệu: đã đọc bao nhiêu ý và **mọi từ tìm thấy** (`docWords`): động từ từng level, từ mơ hồ, thuật ngữ. Từ đã có trong quy tắc cũng hiện (dấu tích), từ mới tô xanh, từ đã bỏ qua gạch ngang. Mục nào không có thì ghi "Không thấy".
  - Trang **Đề xuất từ nguồn** chia ba tab Động từ, Từ mơ hồ, Thuật ngữ. Phía trên ghi AI đã đọc bao nhiêu tài liệu, có nút đọc nốt phần còn lại và bảng từng tài liệu ra được từ gì.
  - Chỉ nhận từ thật sự có trong tài liệu và chưa có trong quy tắc. Quản trị viên bấm "Đưa vào quy tắc" thì mới có tác dụng.
  - Tài liệu có vị trí thì động từ vào đúng nhóm Quản lý hoặc Nhân viên; tài liệu chung thì vào cả hai.
  - Kết quả lưu ở `doc.scan` (kèm số bản). Đã đọc thì không đọc lại; tải bản mới thì AI chỉ đọc câu chưa từng đọc (`readBefore`), không có câu mới thì không gọi AI. Máy chủ không gửi phần này cho người dùng (`filter_state`) và không cho họ sửa (`_merge_docs`).
  - Tài liệu người dùng tải lên và tài liệu cũ thì không tự đọc: quản trị viên bấm "Nhờ AI đọc … tài liệu". Chưa đọc thì trang Đề xuất từ nguồn tạm dò theo danh sách có sẵn.
- **Không gọi AI lại khi đã có kết quả (2026-12-22):** xem, đóng mở, đổi trang không bao giờ gọi AI. Kết quả cất ở `S.aiLog` (theo người dùng, trên máy đó, 8 kết quả gần nhất mỗi việc).
  - **Phân tích ở Bước 2:** đổi nguồn hoặc vị trí rồi đổi lại thì dùng kết quả cũ. Quy tắc AI đổi thì phân tích lại.
  - **Danh sách dự kiến:** chưa đổi gì mà bấm "Soạn lại danh sách" thì phải bấm lần nữa mới gọi AI.
  - **Gen thêm:** mở lại thì hiện gợi ý cũ. Muốn gợi ý mới thì bấm "Gợi ý khác", AI không lặp tên đã gợi ý.
  - **Bản rút gọn:** đã có và đúng bản tài liệu thì không có nút rút gọn lại; xóa hết chữ trong ô thì nút hiện lại.
  - Tài liệu dài đọc nhiều phần, lỗi giữa chừng thì lần sau chỉ đọc phần còn thiếu (khi chưa tải lại trang).
- **Nhãn màu (2026-12-22):** chỉ dùng khi có việc cần để ý (chưa đọc, thiếu, lỗi, đang chạy). Thông tin bình thường viết chữ xám.
- **Bước 1 gọn hơn (2026-12-24):** khung Chuyên môn bỏ mục "Từ khoá khác" và dòng liệt kê mọi từ khoá. Tài liệu đang được tích ở vị trí khác vẫn hiện riêng ("Đang chọn từ vị trí khác") để người dùng biết mà bỏ. Có nút **Chọn tất cả / Bỏ chọn tất cả** cho cả danh sách, và cho từng vị trí khi từ khoá có nhiều vị trí. Khung Cốt lõi cũng có nút này.
- **Tên cấp sửa được ở Động từ theo Level (2026-12-24):** tên cấp là phần trước dấu ":" của `S.cfg.dauChi`, dùng chung cho hai nhóm, đổi là cột Dấu chỉ của file đổi theo. Đổi tên cấp hoặc định nghĩa thì web báo động từ chưa khớp (`fitOk`, bản đã khớp lưu ở `S.cfg.fit`); bấm **Nhờ AI đổi động từ** (`AI_TASKS.verbs`) để xem từ thêm, từ bỏ rồi mới Áp dụng, hoặc giữ động từ cũ.
- **Đọc tài liệu từ link (2026-12-24):** ô Thêm tài liệu có chỗ dán link, cho cả quản trị viên (Nguồn) và người dùng (bước 1 của hai khung).
  - Máy chủ mở link (`POST /api/link`, `scripts/knl_link.py`). Không vào được (404, cần đăng nhập, chặn máy đọc, trang không có chữ) thì báo rõ lý do, chưa tốn lượt AI.
  - Vào được thì gọi AI **một lần** (`AI_TASKS.link`): đánh giá có hợp làm nguồn không, chọn các dòng cần giữ (AI trả số dòng nên chữ giữ nguyên văn), đoán loại và năm. Ở trang Nguồn, lượt này tìm luôn động từ và từ mơ hồ nên không phải đọc lại. AI thấy không hợp thì vẫn có nút lấy nguyên nội dung.
  - Chỉ lưu phần chữ và tên nội dung, **không lưu link**. Đọc lại cùng link trong phiên thì dùng kết quả cũ.
  - Google Docs, Sheets, Slides mở công khai thì đọc bản xuất. An toàn: chặn địa chỉ mạng nội bộ kể cả khi chuyển hướng, trang web tối đa 2 MB, 20 giây (file Word, Excel, PDF tối đa 10 MB, 45 giây), 40 link mỗi người mỗi giờ.
- **Bỏ nút dư (2026-12-24):** "Bản trước" ở từng ô (dùng Lịch sử của năng lực rồi Khôi phục), "Bỏ qua tất cả" ở bước Lưu (còn ở bước Chỉnh sửa, bấm Xem là tới), "Đóng, làm luôn" trong Hướng dẫn, nút mờ "Đang xem". Chỉ hiện khi cần: Xem lịch sử (từ v2), Kiểm tra lại kết nối (khi AI lỗi), Nhờ AI đọc hàng loạt ở Nguồn (từ 2 tài liệu chưa đọc), Tạo khung mới với nguồn khác (chỉ khi xem lại bước Chọn nguồn).
- **Rào nguồn: không nhập gì thì AI không soạn (2026-12-25).** Trước đó khung Cốt lõi đi tiếp được khi chỉ có tài liệu Mặc định, khung Chuyên môn chỉ cần tên vị trí, và năng lực AI tự nghĩ ra vẫn được nhận.
  - **Ý thật** (hàm `evidence`): câu rõ ràng trong tài liệu đã chọn, năng lực trong khung cũ đã chọn, câu trả lời dùng được. Câu giống nhau tính một. Tên vị trí, thâm niên, tài liệu Mặc định, và Chiến lược ở khung Chuyên môn không tính.
  - Cần ít nhất **3 ý** (đổi được ở Khuôn đầu ra, `S.cfg.rules.size.real`). JD/KPI vẫn không bắt buộc: vị trí mới chưa có tài liệu thì trả lời đủ 3 câu. AI hỏi ít hơn số cần thì web thêm câu có sẵn.
  - **Câu trả lời** gõ bừa, lặp một từ, quá ngắn hoặc có từ mơ hồ thì không tính, và ghi lý do dưới ô (`answerProblem`).
  - **Kết quả AI** (`mapAICompetencies`): năng lực phải có câu trích khớp tài liệu hoặc câu trả lời, hoặc kế thừa thật từ khung cũ. Nền tảng (chỉ Chuyên môn) và theo định hướng công ty được nhận nhưng không nhiều hơn phần có nguồn. Còn lại bị bỏ, danh sách ghi rõ đã bỏ cái nào. Nguồn ít ý thì khung ít năng lực, không độn cho đủ số.
  - AI được quyền trả lời "chưa đủ" (`insufficient`) khi nguồn lạc đề; web hiện lý do, không ép soạn lại.
  - Cùng luật cho Soạn lại cả khung và Gen thêm. Gen lại và Chỉnh sửa cả khung không chạy trên năng lực còn trống.
  - **Máy chủ chặn lần nữa** (`guard_input` trong `scripts/server.py`), trả lỗi 422 và không gọi AI, kể cả khi trình duyệt còn mở bản cũ.
  - Danh sách soạn từ trước mà không có năng lực nào bám nguồn thì không đưa vào khung được. Khung đã tạo trước đó giữ nguyên.
- **Đọc PDF và kiểm tra mọi file tải lên (2026-12-25).**
  - **PDF** đọc được ở cả ô chọn file và ô dán link (kể cả link file Google Drive mở công khai), tối đa 10 MB. Máy chủ lấy lớp chữ trước (`POST /api/pdf`, `scripts/knl_pdf.py`, thư viện `pypdf`), không tốn lượt AI, và nối lại câu bị ngắt theo bề rộng trang.
  - Chỉ khi file là bản scan, lỗi font hoặc có bảng thì Gemini mới đọc cả file (`AI_TASKS.pdf`), tối đa 30 trang (đổi ở Khuôn đầu ra, trần 60). File giữ tạm trong bộ nhớ máy chủ 15 phút, không ghi xuống đĩa, chỉ người tải dùng được.
  - **AI kiểm tra từng file** ngay sau khi chọn (`AI_TASKS.check`): nhiều file gộp một lượt, mỗi file gửi 40 dòng (đổi ở Khuôn đầu ra). Kết quả: đọc được; đọc được một phần (cảnh báo vàng, vẫn lưu); không đọc được (cảnh báo đỏ, **không lưu** trừ khi bấm "Vẫn dùng file này"). File Gemini đã đọc cả thì không kiểm tra lại.
  - Font Việt cũ (.VnTime, VNI) web tự nhận ra (`garbled`), báo cách đổi font. File có mật khẩu, hỏng, chỉ có ảnh, `.doc`/`.xls` cũ đều có lý do riêng.
  - AI hết lượt hoặc đang tắt: vẫn lưu được file có chữ, ghi rõ là chưa kiểm tra, có nút Kiểm tra lại.
- **Luân chuyển model và báo lỗi AI (2026-12-25):**
  - Mỗi model Gemini nhận 3 lượt trong 60 giây rồi chuyển sang model kế (`rotate`, `scripts/server.py`). Model quá tải nghỉ 45 giây, hết lượt theo phút nghỉ 60 giây, trả lời quá chậm nghỉ 10 phút. Chỉ xoay trong cùng một nhà cung cấp; bên dự phòng chỉ dùng khi Gemini lỗi hết và đã có khóa.
  - Mọi model đều quá tải thì chờ khoảng 3 giây rồi 7 giây, thử lại những model đang bận. Hết lượt thì không thử lại.
  - Web báo đúng lý do: quá tải, hết lượt trong phút, hết lượt trong ngày, sai khóa, không trả lời kịp (`failure_text` và `aiErrText` phải khớp nhau).
- **AI đọc phần cài ở Động từ theo Level:** tên cấp, định nghĩa và động từ được gửi trong mọi lệnh phân tích, soạn, gen lại (`{3 level}`). Đã sửa định nghĩa mà mô tả Dấu chỉ còn là bản mặc định thì chỉ gửi tên cấp, để mô tả cũ không trái với định nghĩa mới (`dauChiForAI`). Ví dụ thì không gửi.
- **Báo việc cần xử lý trước khi lưu (2026-12-25):**
  - Khung đỏ “Chưa lưu được, còn N việc cần xử lý” (`fixPanel`) nằm ở đầu bước Lưu và ở mục Kiểm tra của bước Chỉnh sửa. Mỗi việc một dòng, có nút xử lý ngay; nhiều lỗi của cùng một năng lực gộp thành một việc (`fixRows`). Thanh dưới cùng luôn có nhãn đỏ “Còn N việc cần xử lý”.
  - Quy tắc nào chặn lưu thì giữ nguyên (`blockers`). Quản trị viên tắt được phần “Bắt buộc xử lý hết rồi mới lưu được” ở Không trùng, không sót.
  - Lỗi AI viết bằng lời thường (`AI_SAYS`), không hiện tên model hay mã lỗi. Chi tiết kỹ thuật chỉ còn ở trang Lệnh gửi AI của quản trị viên.
- **Làm lại giao diện người dùng (2026-12-28):**
  - Bỏ thanh bước, hộp Hướng dẫn, khung "Nên tải tài liệu gì?" và chip gợi ý ở trang người dùng. Giải thích nằm sau chữ **i** (`tip`), rê chuột mới hiện.
  - **Tạo bảng** (`makeFrame`): AI phân tích, soạn, mở thẳng bảng. Không còn màn duyệt danh sách dự kiến. AI chỉ hỏi khi tài liệu chưa đủ ý (`askBox`); luật "không tự nghĩ ra khung" giữ nguyên. Đổi trang giữa chừng vẫn tạo xong và báo.
  - **Bảng** (`boardTable`): mỗi ô là ô gõ. Rê chuột vào một năng lực mới hiện các nút: lấy từ đâu, AI viết lại, lịch sử, bỏ. Có lỗi thì hiện nhãn "Cần xem". Việc ít dùng nằm trong nút ba chấm.
  - **Lưu**: còn lỗi thì mở danh sách việc cần xử lý, không để nút mờ. Các luật chặn lưu giữ nguyên.
  - **Bôi đen để hỏi AI** (việc `ask` trong `demo/ai-shared.js`): hỏi thì AI trả lời; bảo sửa thì AI đưa đoạn thay, hiện chỗ khác, bấm **Thay vào bảng** mới đổi. Đoạn thay phải qua các luật của ô đó, và ghi vào Lịch sử.

## Ba cách lấy nguồn (2026-12-28)

1. **Không chọn gì**: AI soạn theo tài liệu Mặc định. Chưa có tài liệu Mặc định thì hỏi vài câu như trước.
2. **Chọn tài liệu có sẵn**: soạn từ tài liệu đó, tài liệu Mặc định vẫn được kèm thêm.
3. **Có sẵn + tự tải lên + Mặc định**: gộp cả ba.

Trên bảng, mỗi năng lực có chữ i luôn hiện cạnh tên để xem nguồn (người dùng thường chỉ thấy “tài liệu chung của công ty”). Nút **Thêm tài liệu** soạn lại cả bảng từ đầu, bản cũ nằm trong Lịch sử. Đã bỏ nút Thêm năng lực dưới bảng.

## Cấp bậc (2026-12-28)

- Có sẵn Lãnh đạo, Cán bộ quản lý, Nhân viên. Quản trị viên thêm, đổi tên, xóa ở Quy tắc AI → Động từ theo Level. Cán bộ quản lý không xóa được (khung Cốt lõi dùng). Cấp đang có khung dùng thì chưa xóa được.
- Mỗi cấp có tên cấp, định nghĩa, động từ, Dấu chỉ và chức danh riêng. Sửa cấp này không đổi cấp khác.
- Đổi tên cấp hoặc định nghĩa thì ngừng gõ 2,5 giây là AI cập nhật động từ, thanh trên báo đã thêm, bỏ gì.

## Các nguồn cộng hưởng (2026-12-28)

- Mọi tài liệu được chọn, tải thêm và tài liệu Mặc định đều được dùng. Không bỏ tài liệu hay ý nào chỉ vì trái nhau, kể cả Chiến lược ở khung Chuyên môn (trước đây chỉ để tham khảo, nay cũng phải phủ).
- Khi trái nhau: JD, KPI, tài liệu tải thêm và câu trả lời được ưu tiên trong cách viết; ý bên kia vẫn phải đọc thấy (level cao hơn hoặc năng lực riêng).
- Chỉ gộp khi trùng nghĩa (MECE).

## Thêm tài liệu vào khung đang làm (2026-12-28)

- Quay lại bước 1, bảng đang làm được tích sẵn làm nguồn (mã `fw:<id khung>~cu`), tài liệu cũ vẫn tích.
- Danh sách chọn chia hai nhóm: Khung năng lực và Tài liệu.
- AI giữ các năng lực của bảng đang làm, bổ sung ý từ tài liệu mới, chỉ gộp khi trùng nghĩa. Bản cũ nằm trong Lịch sử.

## Tên một ý, lỗi chỉ tại ô (2026-12-28)

- Tên năng lực không có chữ “và” hay “&”: hai ý thì tách hai năng lực. AI được yêu cầu làm lại nếu vi phạm; bảng cũ bị gắn cờ.
- Ô có lỗi được tô đỏ và ghi lý do ngay dưới chữ. “Cần xem” vẫn mở phần cách xử lý.

## Thêm năng lực khi tài liệu đã dùng hết (2026-12-28)

- Nguồn đã phủ hết: bấm “Thêm năng lực” hiện cảnh báo, chọn “Tiếp tục: thêm tài liệu” hoặc “Tự gõ”. Còn ý chưa phủ: thêm dòng trống như thường.
- “Tiếp tục” mở bước 1 với bảng đang làm tích sẵn và ô tải lên; lưu tài liệu xong AI tự soạn lại, giữ năng lực cũ và thêm năng lực mới.
