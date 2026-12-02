# Khung Cốt lõi và khung Chuyên môn

> **Đã thay bằng `docs/14-flow-moi-tao-ca-khung.md` (2026-11-27).** Nội dung dưới đây giữ để tham khảo, web không còn theo bản này.
>
> **Bản chốt mô hình mới (2026-11-25).** Thay mô hình cũ "người soạn nhập tên một năng lực → AI viết 3 level" (`docs/03`, `08`, `10`, `11`).
> Web demo (`demo/index.html`) và script kiểm tra đã theo tài liệu này. Demo cũ: `demo/mo-hinh-cu.html`.

## 1. Thay đổi gì

| | Mô hình cũ | Mô hình mới |
|---|---|---|
| Ai khởi đầu | Người soạn nhập tên năng lực | Quản trị viên tải tài liệu lên |
| AI tạo gì | 3 level cho **một** năng lực | **Cả bộ khung**: tên năng lực + định nghĩa + 3 level |
| Người dùng làm gì | Trả lời câu hỏi, sửa từng câu | **Giữ, bỏ, thêm** năng lực trên khung đã tạo |
| Quy tắc (động từ, từ mơ hồ, thuật ngữ) | Quản trị viên tự gõ | AI **chẩn đoán** từ tài liệu, quản trị viên xác nhận |
| Loại khung | Cốt lõi và Vai trò chung một flow | **Cốt lõi** và **Chuyên môn**, hai flow riêng |
| File đầu ra | 6 cột | **7 cột**, thêm cột Phòng ban |
| Phân quyền | Người soạn, quản trị viên, sếp | **Chưa phân quyền**: ai cũng làm được mọi việc |

## 2. Hai loại khung

| | **Khung Cốt lõi** | **Khung Chuyên môn** |
|---|---|---|
| Nghĩa | Điều **mọi nhân viên FTEL** phải có, làm ở đâu cũng vậy | Điều cần để **làm tốt việc của một phòng ban** |
| Câu hỏi nó trả lời | "Người FTEL cư xử và làm việc thế nào?" | "Người làm ở phòng này cần giỏi gì?" |
| Lấy từ | Giá trị văn hóa, Chiến lược | JD, KPI của phòng ban, Chiến lược |
| Số bộ | **Một bộ** cho cả công ty | **Mỗi phòng ban một bộ** |
| Phòng ban được sửa không | **Không**, chỉ xem | Được giữ, bỏ, thêm |
| Ví dụ | Hướng tới khách hàng · Hợp tác · Học hỏi liên tục | Phân tích dữ liệu bán hàng · Vận hành hạ tầng mạng |
| Mã | `CL01`, `CL02`… | `CM01`, `CM02`… |

### Quy tắc nghiệp vụ

| # | Quy tắc | Vì sao |
|---|---|---|
| R1 | Khung cốt lõi chỉ có **một bộ**, áp cho **mọi nhân viên**. Phòng ban không được thêm, bớt hay viết lại | Cả công ty dùng chung một thước đo |
| R2 | Mỗi phòng ban có **một khung chuyên môn** | Mỗi phòng làm việc khác nhau |
| R3 | Năng lực chuyên môn **không được trùng** năng lực cốt lõi (trùng tên hoặc trùng ý) | Tránh đánh giá hai lần một thứ |
| R4 | Hai phòng cùng có một năng lực chuyên môn → **dùng chung một năng lực** (một mã, một nội dung). Muốn nội dung khác thì đặt tên cụ thể hơn, ví dụ "Phân tích dữ liệu bán hàng" | So sánh được giữa các phòng, không sinh ra nhiều bản gần giống nhau |
| R5 | Cả hai loại đều **3 level**, Dấu chỉ cố định: L1 Thực hiện · L2 Quản trị · L3 Dẫn dắt | Như cũ |

**R1 và người dùng** (chốt 2026-11-26): Người dùng **vẫn được thêm** năng lực Cốt lõi (mục 8b), áp cho toàn công ty ngay, vì hiện người dùng cũng chính là quản trị viên. Khi tách vai và làm phân quyền thì xét lại theo R1.

**Một tên chỉ là một năng lực** (chốt 2026-11-26): hai phòng không được có hai năng lực Chuyên môn cùng tên mà khác mã. Quản trị viên đổi tên trùng thì không hoàn tất được (xét cả bản đang sửa và bản đang hiệu lực của phòng kia). Cách xử lý: đổi tên, hoặc bỏ năng lực đó rồi thêm từ thư viện để dùng chung.

**Hệ quả của R4:** sửa nội dung một năng lực dùng chung sẽ ảnh hưởng mọi phòng đang dùng nó. Trước khi lưu, hệ thống báo "Năng lực này đang dùng ở N phòng ban" và đề xuất hai cách: sửa cho tất cả, hoặc tách thành năng lực mới với tên cụ thể hơn.

## 3. Tài liệu nguồn

| Tài liệu | Cấp | Trả lời câu | Hiệu lực | Nuôi khung |
|---|---|---|---|---|
| **Giá trị văn hóa** | Công ty | Ở FTEL, người ta **cư xử** thế nào? | Lâu dài (tài liệu tĩnh) | Cốt lõi |
| **Chiến lược** | Công ty | Công ty sắp **đi đâu**, cần gì cho **tương lai**? | Theo kỳ, ví dụ 2026–2028 | Cốt lõi + Chuyên môn |
| **JD** | Phòng ban (gộp các vị trí) | Phòng đang **làm việc gì**? | Đến khi có bản mới | Chuyên môn |
| **JD theo vị trí** *(tùy chọn, thêm sau)* | Vị trí trong phòng | Vị trí này làm gì? | Đến khi có bản mới | Chuyên môn (gộp vào khung của phòng) |
| **KPI** | Phòng ban | Kết quả nào được **đo**, việc gì **quan trọng nhất**? | Một năm | Chuyên môn |

### Mỗi nguồn góp phần gì

```
KHUNG CỐT LÕI
  Giá trị văn hóa → năng lực về cách cư xử          → cả 3 level
  Chiến lược      → năng lực công ty cần cho tương lai → nặng ở Level 3

KHUNG CHUYÊN MÔN
  JD          → năng lực cho việc ĐANG làm        → chất liệu chính cho Level 1, 2
  KPI         → năng lực nào QUAN TRỌNG nhất      → xếp ưu tiên, giữ lại
  Chiến lược  → năng lực SẮP cần mà JD chưa có    → gợi ý thêm, nặng ở Level 3
```

Khi nguồn mâu thuẫn, thứ tự ưu tiên giữ như cũ: **Chiến lược > Văn hóa > KPI > JD**.

## 4. Mô hình dữ liệu

```
Công ty
 ├─ Tài liệu cấp công ty: Giá trị văn hóa, Chiến lược
 ├─ KHUNG CỐT LÕI (1 bộ)
 ├─ THƯ VIỆN NĂNG LỰC CHUYÊN MÔN (mọi năng lực CM đã hoàn tất, dùng chung)
 └─ Phòng ban (nhiều)
     ├─ Vị trí công việc (nhiều)
     ├─ Tài liệu: JD, KPI, JD theo vị trí (tùy chọn)
     ├─ Kết quả chẩn đoán
     └─ KHUNG CHUYÊN MÔN của phòng = danh sách năng lực lấy từ thư viện
```

| Đối tượng | Thông tin chính |
|---|---|
| Phòng ban | Tên, mã, danh sách vị trí |
| Vị trí | Tên, thuộc phòng ban nào |
| Tài liệu | Loại, cấp (công ty / phòng ban / vị trí), phiên bản, ngày hết hiệu lực, người tải |
| Năng lực | Mã, tên, loại (Cốt lõi / Chuyên môn), định nghĩa, 3 biểu hiện hành vi, nguồn của từng mục, trạng thái |
| Khung | Loại, phòng ban (hoặc "Toàn công ty"), phiên bản, trạng thái, danh sách năng lực, năng lực bị bỏ kèm lý do |

## 5. Chẩn đoán tài liệu

**Chẩn đoán** = AI đọc tài liệu rồi đề xuất cách hiểu; mọi mục được **đồng ý sẵn**, người dùng chỉ bấm **Sửa** hoặc **Bỏ** ở mục sai rồi bấm **Xác nhận & tạo khung**. Hai nhóm dễ sai nhất ("chỗ không khớp", "cụm mơ hồ") đứng đầu. Kết quả đã xác nhận được dùng để tạo khung và để kiểm tra khung.

Chẩn đoán phân loại sẵn nên quản trị viên không phải gõ từng việc: mỗi việc trong JD có ô **đổi level** nếu AI xếp sai. Ngoài ra quản trị viên vẫn chỉnh được **bộ mặc định** ở màn **Quy tắc chất lượng** (động từ theo từng level, từ mơ hồ, ngưỡng); chẩn đoán bổ sung thêm cho từng khung.

### Khung cốt lõi

| AI tìm ra | Ví dụ |
|---|---|
| Giá trị → hành vi cụ thể | "Tận tâm với khách hàng" → "chủ động hỏi lại khi chưa rõ yêu cầu" |
| Định hướng chiến lược → năng lực cần có | "Chuyển đổi số toàn diện" → "Ứng dụng công nghệ trong công việc" |
| Cụm mơ hồ | "chuyên nghiệp", "tận tâm" → đề xuất cách viết thành hành vi quan sát được |
| Thuật ngữ nội bộ | "Cán bộ nguồn", "Địa bàn" |

### Khung chuyên môn

| AI tìm ra | Ví dụ | Xử lý |
|---|---|---|
| **Hành động, xếp theo level** | "theo dõi doanh số" → L1 · "phân tích nguyên nhân giảm" → L2 · "xây dựng quy trình cho cả phòng" → L3 | Chất liệu viết 3 level |
| **Cụm mơ hồ** | "đảm bảo chất lượng tốt", "xử lý linh hoạt" | Không đưa vào khung; đề xuất cách viết rõ |
| **Thuật ngữ chuyên môn** | "FTTH", "tỷ lệ rời mạng" | AI dùng đúng nghĩa; chưa có nghĩa thì hỏi |
| **Thực chất là cốt lõi** | "giao tiếp tốt", "tinh thần trách nhiệm" | **Chuyển sang cốt lõi**, không tạo năng lực chuyên môn (R3) |
| **Không khớp giữa các nguồn** | KPI đo "tỷ lệ giữ khách" mà JD không có việc này · chiến lược nhắc "chuyển đổi số" mà JD không nhắc | Cảnh báo, gợi ý thêm năng lực |

**Cách xếp hành động vào level:** dựa vào **động từ** và **phạm vi ảnh hưởng**.

| Level | Động từ thường gặp | Phạm vi |
|---|---|---|
| 1 Thực hiện | theo dõi, thực hiện, kiểm soát, sắp xếp | Việc của mình |
| 2 Quản trị | phân tích, xử lý, điều chỉnh, điều phối | Việc của nhóm, khi có vấn đề |
| 3 Dẫn dắt | xây dựng, thiết lập, định hướng, chuẩn hóa | Cách làm cho cả phòng hoặc công ty |

## 6. AI tạo khung

```
Tài liệu đã chẩn đoán
   ↓ 1. Gom các hành động cùng chủ đề
   ↓ 2. Mỗi nhóm → một năng lực, đặt tên (2–6 từ, cụm danh từ)
   ↓ 3. Đối chiếu: trùng cốt lõi → bỏ; trùng năng lực trong thư viện → dùng lại cái có sẵn
   ↓ 4. Viết Định nghĩa ("Khả năng…") và 3 biểu hiện hành vi
   ↓ 5. Gắn nguồn cho từng mục, tự kiểm tra theo quy tắc chất lượng
Khung mẫu
```

| Quy tắc | Cốt lõi | Chuyên môn |
|---|---|---|
| Số năng lực mỗi khung *(đề xuất)* | 5–8 | 4–8 mỗi phòng |
| Mỗi năng lực phải có nguồn | Văn hóa hoặc Chiến lược | JD, KPI hoặc Chiến lược |
| Không có nguồn nào | Nhãn **AI bổ sung**, gắn cờ | Nhãn **AI bổ sung**, gắn cờ |

Nhãn nguồn mới: **Từ văn hóa · Từ chiến lược · Từ JD · Từ KPI · AI bổ sung**. Năng lực chuyên môn chỉ đến từ chiến lược có thêm nhãn **"Năng lực cho tương lai, JD chưa có"**.

Quy tắc chất lượng cho từng câu giữ như cũ (`docs/04`): độ dài 6–60 từ, không từ mơ hồ, hai level liền kề không giống quá 60%. **Động từ đúng level chỉ là gợi ý** (chốt 2026-11-26): thiếu thì không gắn cờ, không chặn; Level 1 dùng động từ cấp cao vẫn bị gắn cờ.

**Thuật ngữ từ chẩn đoán:** bấm "Xác nhận & tạo khung" thì thuật ngữ được giữ lại tự vào bảng **Thuật ngữ nội bộ**, ghi nguồn khung nào. Đã có trong bảng thì không nhân đôi. Nghĩa quản trị viên đã sửa tay không bị ghi đè. Bỏ mục đó rồi tạo lại khung thì gỡ khỏi bảng, trừ khi khung khác còn dùng hoặc đã sửa tay.

## 7. Flow tạo khung (Quản trị viên)

**Chỉ Quản trị viên** tạo khung. Khung Cốt lõi và khung Chuyên môn đi 4 bước giống nhau, khác nghiệp vụ.
**Không có bước phê duyệt** (chốt 2026-11-25): người quản trị hiện cũng chính là người dùng.

```
1 TÀI LIỆU       xem nguồn, thiếu thì tải lên → "Cho AI đọc tài liệu"
      ↓
2 CHẨN ĐOÁN      AI đề xuất, đồng ý sẵn → sửa hoặc bỏ mục sai → "Xác nhận & tạo khung"
      ↓
3 CHỈNH KHUNG    giữ / bỏ / thêm / sửa
      ↓
4 HOÀN TẤT       xem tóm tắt → "Hoàn tất khung" → có hiệu lực ngay → tải file
```

| | Khung Cốt lõi | Khung Chuyên môn |
|---|---|---|
| Số bộ | Một bộ cho cả công ty | Mỗi phòng một bộ |
| Tài liệu | Giá trị văn hóa, Chiến lược | JD, KPI của phòng, Chiến lược |
| AI tạo | 5–8 năng lực | 4–8 năng lực |
| Chẩn đoán | Giá trị → hành vi, chiến lược → năng lực, cụm mơ hồ, thuật ngữ | Hành động theo level (3 cột), cụm mơ hồ, thuật ngữ, "thực chất là cốt lõi", chỗ không khớp |
| Thêm ở bước Chỉnh khung | Tạo mới | Thư viện, tạo mới, JD theo vị trí; xem khung Cốt lõi, chặn trùng |
| Sau khi hiệu lực | Áp cho mọi nhân viên | Hiệu lực cho phòng; 3 kiểu tải |

| Bước | Có thể bị chặn bởi |
|---|---|
| 1 → 2 | Thiếu tài liệu đang hiệu lực |
| 3 → 4 | Còn mục có cờ; tên trùng; trùng năng lực Cốt lõi; trùng tên một năng lực Chuyên môn khác của phòng khác; bỏ mà chưa ghi lý do |

Muốn đổi khung đã hiệu lực thì **Tạo bản sửa**; bản cũ vẫn dùng đến khi bản mới được hoàn tất.

## 8. Thao tác ở bước Chỉnh khung

| Thao tác | Kết quả |
|---|---|
| ✓ **Giữ** | Năng lực ở lại trong khung |
| ✗ **Bỏ** | Phải ghi lý do ngắn; năng lực vẫn còn trong thư viện |
| + **Thêm từ thư viện** (Chuyên môn) | Chọn năng lực chuyên môn đã hoàn tất của phòng khác |
| + **Tạo năng lực mới** | Chuyển sang flow tạo năng lực đúng loại (mục 8b) |
| ⬆ **Tải JD theo vị trí** (Chuyên môn) | AI đưa ra **gợi ý**, **không ghi đè** phần đã chỉnh |
| ✎ **Sửa câu chữ** | Được. Năng lực đang dùng ở phòng khác thì xử lý theo R4 |

**Vị trí** không bó trong danh sách có sẵn: khi tạo năng lực hoặc tải JD theo vị trí, gõ tên bất kỳ; vị trí mới được thêm vào phòng lúc năng lực vào khung (hoặc lúc tải JD). Vị trí mới chưa có JD nên AI dựa vào mô tả, câu trả lời và ghi chú.

**Vị trí** chỉ dùng để **lọc và hiển thị**. Việc quy định "vị trí nào cần năng lực nào, ở level nào" để sau.

## 8b. Hai vai trên thanh bên và flow tạo năng lực (chốt 2026-11-25)

| Việc | Quản trị viên | Người dùng |
|---|---|---|
| Tạo, chỉnh, hoàn tất khung Cốt lõi và Chuyên môn | Có | Không |
| Tạo năng lực Cốt lõi, năng lực Chuyên môn | Bấm "Tạo năng lực mới" trong khung thì chuyển sang flow này | Có |
| Nguồn hiện có, phòng ban, danh mục, cách AI soạn | Có | Không |

| Vùng | Mục trên thanh bên |
|---|---|
| Quản trị viên | Nguồn hiện có · Tạo khung Cốt lõi · Tạo khung Chuyên môn · ▸ Dữ liệu công ty · ▸ Cách AI soạn |
| Người dùng | Tạo năng lực Cốt lõi · Tạo năng lực Chuyên môn |

**Nguồn hiện có** liệt kê tài liệu cấp công ty và của từng phòng: đang có gì, thiếu gì, khung nào đã tạo. Không có màn Tổng quan.

**Động từ theo Level** là một màn riêng trong "Cách AI soạn". Bảng động từ cũng hiện khi chỉnh khung và khi soạn năng lực; dưới mỗi ô Level báo đã dùng đúng động từ chưa (thiếu thì chỉ gợi ý).

Flow tạo một năng lực (không tạo khung mới):

```
1 Nhập → 2 Làm rõ → 3 Xác nhận → (AI soạn) → 4 Xem & sửa → 5 Hoàn tất (thêm vào khung, tải file)
```

**Hai loại tách biệt**, mỗi loại một mục, một bản nháp:

| | Năng lực Cốt lõi | Năng lực Chuyên môn |
|---|---|---|
| Nhập | Tên, mô tả | Phòng ban, vị trí (**gõ tự do**, kể cả vị trí mới; để trống = cả phòng), tên, mô tả |
| Nguồn | Giá trị văn hóa, Chiến lược | Chiến lược, KPI, JD của phòng |
| Thêm vào | Khung Cốt lõi (áp mọi nhân viên) | Khung Chuyên môn của phòng |
| Mã | `CL…` | `CM…` |
| Điều kiện | Đã có khung Cốt lõi | Phòng đã có khung |
| Chặn tên | Trùng trong khung Cốt lõi, trùng **bất kỳ năng lực Chuyên môn**, trùng danh mục | Trùng **Cốt lõi**, trùng khung của phòng, trùng danh mục |
| Kiểm tra ở trang tạo khung | Đổi tên năng lực Cốt lõi trùng năng lực Chuyên môn đang dùng thì không hoàn tất được | Trùng Cốt lõi, hoặc trùng tên một năng lực Chuyên môn **khác mã** của phòng khác, thì không hoàn tất được |
| Xem trước khi đặt tên | Danh sách năng lực của khung Cốt lõi | Danh sách của khung phòng và của Cốt lõi |

| Quy tắc chung | Chi tiết |
|---|---|
| Câu bắt buộc | Mỗi level một câu |
| Thêm vào khung | Khung đang hiệu lực có phiên bản mới gồm năng lực này; khung đang sửa thì thêm vào cả bản nháp |
| Tạo lại khung | Không làm mất năng lực người dùng đã tạo và thêm vào khung |
| Bản nháp Chuyên môn | Mỗi lúc một bản. Bấm tạo năng lực từ khung phòng khác khi đang soạn dở thì hỏi: tiếp tục hay bỏ |

## 9. Vòng đời của một khung

```
Khung mẫu (AI tạo) → Đang chỉnh → Đang hiệu lực
                                                       │
                             tài liệu nguồn thay đổi   │
                                                       ▼
                                                  CẦN RÀ SOÁT → phiên bản mới
```

| Sự kiện | Khung bị gắn "Cần rà soát" |
|---|---|
| Khung Cốt lõi được công bố, thêm hoặc đổi tên năng lực | Mọi khung chuyên môn đã tạo (kiểm tra trùng ý) |
| Giá trị văn hóa có bản mới | Khung cốt lõi |
| Hết kỳ hoặc có bản chiến lược mới | Khung cốt lõi **và mọi** khung chuyên môn |
| JD hoặc KPI của phòng có bản mới | Khung chuyên môn của phòng đó |
| Năm mới, KPI hết hiệu lực | Khung chuyên môn của phòng đó |

Khung đang hiệu lực **vẫn dùng tiếp** khi bị gắn "Cần rà soát". Hệ thống chỉ ra tài liệu nào đã đổi và năng lực nào có thể bị ảnh hưởng.

## 10. Hoàn tất và phiên bản

- Bấm **Hoàn tất khung** → tạo phiên bản mới, có hiệu lực ngay; nội dung khóa để file tải về đúng bản đã chốt.
- Khung cốt lõi hoàn tất → áp dụng toàn công ty. Khung chuyên môn hoàn tất → hiệu lực cho phòng ban đó.
- Năng lực mới được cấp mã lúc khung chứa nó được hoàn tất (`CL…` hoặc `CM…`) và vào thư viện.
- Muốn đổi thì **Tạo bản sửa**; lịch sử phiên bản được giữ.
- **Chưa làm:** phê duyệt và phân quyền. Nếu sau này tách người soạn và người duyệt thì thêm lại vòng duyệt.

## 11. File đầu ra (7 cột)

| Phòng ban | Nhóm | Tên Năng lực | Định nghĩa/Mô tả | Level | Dấu chỉ | Biểu hiện hành vi (mới) |
|---|---|---|---|---|---|---|
| Toàn công ty | NL Cốt lõi (CL01) | Hướng tới khách hàng | Khả năng… | Level 1 | Thực hiện: … | … |
| | | | | Level 2 | Quản trị: … | … |
| | | | | Level 3 | Dẫn dắt: … | … |
| Phòng Kinh doanh | NL Chuyên môn (CM03) | Phân tích dữ liệu bán hàng | Khả năng… | Level 1 | Thực hiện: … | … |

- Mỗi năng lực 3 dòng; Phòng ban, Nhóm, Tên, Định nghĩa chỉ ghi ở dòng Level 1 (giống file mẫu).
- Ba kiểu tải:

| Kiểu | Gồm |
|---|---|
| Khung cốt lõi | Mọi năng lực cốt lõi, cột Phòng ban = "Toàn công ty" |
| Khung chuyên môn của phòng | Năng lực chuyên môn của phòng |
| **Bộ đầy đủ của phòng** | Cốt lõi trước, chuyên môn sau. Cột Phòng ban: dòng cốt lõi ghi "Toàn công ty", dòng chuyên môn ghi tên phòng |

- Khuôn 6 cột trước đây là sếp đưa; **cần báo sếp** việc thêm cột Phòng ban.

## 12. Dùng lại gì từ bản cũ

| Phần đã có | Dùng lại thế nào |
|---|---|
| Kiểm tra trùng tên (bỏ qua dấu câu, "hoá/hóa") | Kiểm tra trùng trong khung và giữa chuyên môn với cốt lõi |
| Quy tắc chất lượng, nhãn nguồn, cờ kèm lý do | Giữ, thêm nhãn nguồn mới |
| Xác nhận vẫn dùng (bắt buộc lý do) | Giữ |
| Phiên bản, bản sửa | Giữ, áp cho cả khung. Vòng duyệt (gửi, trả lại, rút lại) đã bỏ |
| Xuất CSV | Thêm cột Phòng ban, thêm 3 kiểu tải |
| 5 bước người soạn và bộ câu hỏi làm rõ (`docs/03`, `11`) | Thu gọn thành thao tác **Tạo mới** ở bước 3 |
| Kho nguồn chung, quy tắc gõ tay (`docs/10`) | Thay bằng kho tài liệu theo cấp và màn chẩn đoán |

## 13. Kế hoạch làm tiếp

| Giai đoạn | Việc | Xong khi |
|---|---|---|
| 1 | **Tài liệu** (file này, cập nhật `01`, `05`, `07`, README) | Đã xong |
| 2 | Demo phía quản trị: cơ cấu phòng ban và vị trí, kho tài liệu theo cấp, màn chẩn đoán, tạo khung cốt lõi và khung mẫu chuyên môn | Đã xong |
| 3 | Demo phía người dùng: chọn phòng ban và vị trí, xem cốt lõi, tùy chỉnh chuyên môn, kiểm tra, hoàn tất, tải 3 kiểu file | Đã xong |
| 4a | Script kiểm tra (7 cột, nhóm Chuyên môn, chặn chuyên môn trùng cốt lõi), `config/quy-tac.json`, file mẫu | Đã xong |
| 4b | Kịch bản demo (`docs/08`), bài trình sếp (`docs/12`) | Đã xong |
| 4c | Skill soạn khung, kế hoạch chạy thử (`docs/06`) | Chưa làm |

Demo vẫn dùng **dữ liệu mẫu giả**, chưa có AI thật.

## 14. Còn mở

| # | Câu hỏi | Tạm thời |
|---|---|---|
| 1 | Khi có phân quyền: ai tải tài liệu, ai tùy chỉnh; có cần thêm bước phê duyệt không? | Ai cũng làm được, không có phê duyệt |
| 2 | Ai được quyết định sửa một năng lực chuyên môn đang dùng ở nhiều phòng? | Hệ thống báo số phòng bị ảnh hưởng, người sửa tự chọn |
| 3 | Số năng lực mỗi khung (5–8 cốt lõi, 4–8 chuyên môn) có hợp không? | Đề xuất, chỉ cảnh báo |
| 4 | Có chiến lược riêng cấp khối hoặc phòng ban không? | Chỉ có chiến lược cấp công ty |
| 5 | JD và KPI hiện ở dạng file gì (Word, Excel, PDF scan)? | Ảnh hưởng cách đọc tài liệu |
| 6 | Level yêu cầu theo vị trí ("trưởng nhóm cần Level 2") | Để sau |
| 7 | Sếp đồng ý thêm cột Phòng ban vào khuôn file? | Đang làm theo 7 cột |

## 15. Rủi ro

| Rủi ro | Mức | Cách xử lý |
|---|---|---|
| Tạo **tên năng lực** từ JD khó hơn viết level cho tên có sẵn; dễ ra tên chung chung hoặc gần trùng nhau | Cao | Thử trên JD thật của 2–3 phòng; đối chiếu thư viện trước khi tạo tên mới |
| JD sơ sài hoặc lỗi thời thì khung mẫu cũng vậy | Cao | Chẩn đoán chỉ ra chỗ thiếu; phòng ban tùy chỉnh và tải thêm JD vị trí |
| JD lẫn kỹ năng mềm làm khung chuyên môn trùng cốt lõi | Trung bình | Mục "thực chất là cốt lõi" trong chẩn đoán + chặn ở bước kiểm tra |
| Chưa phân quyền nên ai cũng sửa được khung cốt lõi và năng lực dùng chung | Trung bình | Ghi nhật ký mọi thay đổi; làm phân quyền trước khi dùng thật |
| JD, KPI là tài liệu nội bộ | Cao | **Bắt buộc AI nội bộ**; không gửi lên AI bên ngoài |
