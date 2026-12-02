# KNL – Tool tạo khung năng lực (MVP)

Tool đọc tài liệu của công ty và từng phòng ban để **tạo sẵn khung năng lực**: một **khung Cốt lõi** chung cho cả công ty (từ Giá trị văn hóa, Chiến lược) và **khung Chuyên môn** riêng từng phòng ban (từ JD, KPI, Chiến lược). Phòng ban giữ, bỏ, thêm năng lực rồi hoàn tất, xuất file (chưa có bước phê duyệt).

> Trạng thái: **thiết kế + bộ kiểm tra tự động**. Phần AI chưa gắn model nội bộ.
> Mô hình đổi ngày 2026-11-25: xem `docs/13-khung-cot-loi-va-chuyen-mon.md`. Web demo và script kiểm tra đã theo mô hình mới; một số tài liệu vẫn theo mô hình cũ (đánh dấu bên dưới).

## Đầu ra

File CSV **7 cột**, mỗi năng lực 3 dòng (Level 1, 2, 3):

| Phòng ban | Nhóm | Tên Năng lực | Định nghĩa/Mô tả | Level | Dấu chỉ | Biểu hiện hành vi (mới) |
|---|---|---|---|---|---|---|

- AI tạo: **Tên năng lực** + **Định nghĩa** + **Biểu hiện hành vi** của 3 level.
- Khung cốt lõi ghi Phòng ban = "Toàn công ty".
- Script kiểm tra đọc khuôn 7 cột; file 6 cột cũ vẫn kiểm tra được, kèm cảnh báo thiếu cột Phòng ban.
- Hệ thống điền sẵn: **Dấu chỉ** (Level 1 Thực hiện · Level 2 Quản trị · Level 3 Dẫn dắt).

## Cấu trúc thư mục

```
KNL/
├── README.md                     ← file này
├── docs/
│   ├── 01-flow-mvp.md            ← flow chính (bản để trình sếp), theo mô hình mới
│   ├── 02-phan-tich-file-mau.md  ← phân tích 4 file mẫu sếp gửi
│   ├── 03-cau-hoi-lam-ro.md      ← bộ câu hỏi bước 2 (mô hình cũ)
│   ├── 04-quy-tac-chat-luong.md  ← quy tắc kiểm tra, nhãn, cờ
│   ├── 05-diem-can-sep-chot.md   ← câu hỏi mở + tài liệu cần xin
│   ├── 06-ke-hoach-va-do-luong.md← lộ trình, chạy thử, chỉ tiêu
│   ├── 07-thuat-ngu.md           ← giải thích thuật ngữ + bảng thuật ngữ nội bộ
│   ├── 08-kich-ban-demo.md       ← kịch bản demo mô hình mới, 7 phần
│   ├── 09-ke-hoach-web-demo.md   ← kế hoạch làm web demo
│   ├── 10-vai-tro-quan-tri-vien.md ← vai trò quản trị viên (mô hình cũ)
│   ├── 11-flow-nguoi-dung.md      ← flow người soạn 5 bước (mô hình cũ)
│   ├── 12-pitch-voi-sep.md       ← nội dung pitch với sếp theo mô hình mới: demo, rủi ro, điều xin, hỏi đáp
│   └── 13-khung-cot-loi-va-chuyen-mon.md ← MÔ HÌNH MỚI, bản chốt: 2 loại khung, 2 flow, tài liệu, chẩn đoán
├── demo/
│   ├── index.html                ← WEB DEMO mô hình mới: thanh bên Quản trị viên (nguồn, tạo khung, cài đặt) / Người dùng (tạo năng lực Cốt lõi, tạo năng lực Chuyên môn)
│   └── mo-hinh-cu.html           ← demo cũ (soạn từng năng lực), để đối chiếu
├── config/
│   └── quy-tac.json              ← cột, Dấu chỉ, bộ động từ, từ mơ hồ, ngưỡng
├── templates/
│   ├── khung-nang-luc-mau.csv    ← mẫu đầu ra (ví dụ giả định)
│   └── danh-muc-nang-luc.csv     ← mẫu danh mục năng lực
├── scripts/
│   └── kiem_tra_khung.py         ← kiểm tra file khung (chạy cục bộ, không dùng AI)
├── output/                       ← nơi lưu khung đã soạn
└── .claude/skills/
    ├── soan-khung-nang-luc/      ← skill: soạn khung (mô hình cũ)
    └── kiem-tra-khung-nang-luc/  ← skill: chạy bộ kiểm tra
```

## Dùng nhanh

Mở web demo (nội dung mẫu, không cần mạng):

```bash
open demo/index.html
```

Kiểm tra một file khung:

```bash
python3 -I scripts/kiem_tra_khung.py templates/khung-nang-luc-mau.csv
```

Kiểm tra kèm so sánh với bộ mẫu (để phát hiện trùng tên, lặp khuôn):

```bash
python3 -I scripts/kiem_tra_khung.py output/khung-moi.csv --mau "duong/dan/file-mau.csv"
```

Trong Claude Code: gọi `/soan-khung-nang-luc` hoặc `/kiem-tra-khung-nang-luc`.

## Lưu ý dữ liệu

Chính sách hiện tại: **không gửi tài liệu nội bộ FTEL lên AI bên ngoài**. Skill soạn khung chỉ dùng với dữ liệu giả hoặc dữ liệu đã được phép. Script kiểm tra chạy hoàn toàn trên máy, không gửi dữ liệu đi đâu.
