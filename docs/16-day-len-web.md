# Đẩy KNL lên web và quản lý tài khoản

> Viết 2026-12-02. Web có đăng nhập, hai vai (Quản trị viên, Người dùng), dữ liệu lưu chung trên máy chủ.

## 1. Đã có gì

| Việc | Cách làm |
|---|---|
| Đăng nhập | Tên đăng nhập + mật khẩu. Mật khẩu băm scrypt, không lưu mật khẩu gốc. Phiên 7 ngày, cookie HttpOnly. |
| Tạo tài khoản | Quản trị viên: web → **Quản trị viên → Tài khoản**. Hệ thống sinh mật khẩu tạm, hiện **một lần**; người dùng bị buộc đổi ở lần đăng nhập đầu. |
| Quên mật khẩu | Quản trị viên bấm **Đặt lại mật khẩu** (sinh mật khẩu tạm mới). Chưa có gửi email. |
| Chống đoán mật khẩu | Sai 5 lần trong 10 phút thì khóa 10 phút (theo tên + địa chỉ máy). |
| Phân quyền | Quản trị viên: Nguồn, Tài khoản, Quy tắc AI. Người dùng: tạo khung Cốt lõi, Chuyên môn, xem lịch sử. Máy chủ từ chối người dùng thường đổi Quy tắc AI. Tài liệu nguồn: ai cũng thấy, dùng và tải thêm được; chỉ người tải lên (và quản trị viên) sửa, xóa được tài liệu đó. |
| Khung của ai | Khung Chuyên môn chỉ người tạo thấy, sửa, xóa; quản trị viên thấy tất cả. Khung Cốt lõi dùng chung: ai cũng tạo (nếu chưa có), xem, sửa và tải; chỉ người tạo hoặc quản trị viên xóa. Cả công ty chỉ một khung Cốt lõi. Máy chủ lọc dữ liệu theo người, không chỉ ẩn ở giao diện. |
| Bản chốt | Mỗi phiên bản đã lưu không sửa đè, không xóa riêng lẻ được (kể cả quản trị viên); sửa tiếp rồi Lưu chỉ tạo phiên bản mới. Máy chủ từ chối mọi yêu cầu đổi phiên bản cũ. Xóa cả khung vẫn được (người tạo hoặc quản trị viên). |
| Dữ liệu chung | Nguồn, khung, quy tắc lưu ở máy chủ (Supabase, hoặc `data/state.json` khi không dùng Supabase), mọi người thấy cùng dữ liệu. Phần đang soạn dở của từng người lưu riêng ở trình duyệt. |
| Hai người cùng sửa | Web tự ghép theo từng tài liệu/khung. Cùng sửa **một** khung cùng lúc thì bản lưu sau thắng. |
| Khóa API AI | Chỉ nằm ở biến môi trường của máy chủ. Gọi AI bắt buộc đăng nhập. |
| File công khai | Chỉ trang web. `.env`, `docs/`, `scripts/`, `data/` không tải được. |

## 1b. Đăng nhập bằng Google

Chỉ người **có email được cấp** mới vào được (không phải ai có Gmail cũng vào). Hai cách cấp:
- Quản trị viên nhập **Email Google** ở trang Tài khoản (khi tạo, hoặc sửa ở từng dòng). Tick "Chỉ đăng nhập Google" nếu không muốn cấp mật khẩu.
- Hoặc đặt `GOOGLE_AUTO_DOMAIN=*`: **ai** đăng nhập Google cũng vào, tự có tài khoản Người dùng. Nên giữ app Google ở chế độ Testing để chỉ những email trong Test users qua được.
- Hoặc đặt `GOOGLE_AUTO_DOMAIN=congty.com.vn`: mọi email Google Workspace thuộc tên miền đó tự có tài khoản Người dùng ở lần đăng nhập đầu.

Lấy khóa (làm một lần, tài khoản Google bất kỳ):
1. Vào https://console.cloud.google.com → tạo Project (tên tùy ý).
2. **APIs & Services → OAuth consent screen**: chọn External (hoặc Internal nếu dùng Google Workspace của công ty), điền tên ứng dụng và email hỗ trợ. Ở chế độ Testing, thêm email của anh chị vào **Test users**.
3. **Credentials → Create credentials → OAuth client ID → Web application**.
4. **Authorized redirect URIs**: thêm `http://127.0.0.1:8000/api/google/callback` (chạy thử trên máy) và `https://<tên miền của bạn>/api/google/callback` (khi đã lên web).
5. Chép **Client ID** và **Client secret** vào `.env` (hoặc biến môi trường của máy chủ): `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`. Khởi động lại máy chủ; trang đăng nhập sẽ có nút Google.
6. Khi chạy sau proxy/HTTPS, đặt thêm `PUBLIC_URL=https://<tên miền>` để địa chỉ chuyển hướng đúng.

## 2. Tạo quản trị viên đầu tiên

**Có cửa sổ lệnh trên máy chủ:**
```
python3 scripts/tai_khoan.py them ten.dang.nhap --vai admin --ten-hien-thi "Họ Tên"
```
Lệnh in mật khẩu tạm một lần. Các lệnh khác: `ds`, `dat-lai`, `khoa`, `mo`, `xoa`.

**Không có cửa sổ lệnh (Render, Railway...):** đặt biến `KNL_ADMIN_USER` và `KNL_ADMIN_PASSWORD` (mật khẩu 10+ ký tự) trước lần chạy đầu. Chỉ có tác dụng khi chưa có tài khoản nào. Đăng nhập xong web bắt đổi mật khẩu; sau đó **xóa hai biến này**.

Từ đó quản trị viên tạo tài khoản cho anh chị ở web.

## 3. Biến môi trường

| Biến | Ý nghĩa |
|---|---|
| `GEMINI_API_KEY` (và khóa dự phòng khác) | Bắt buộc có ít nhất một khóa |
| `HOST=0.0.0.0` | Cho máy khác truy cập (mặc định chỉ máy mình) |
| `PORT` | Cổng (Render/Railway tự đặt) |
| `KNL_DATA_DIR` | Thư mục dữ liệu, **phải là ổ đĩa giữ lại sau khi khởi động lại** |
| `TRUST_PROXY=1` | Khi đứng sau proxy/HTTPS của nhà cung cấp, để khóa đăng nhập đếm đúng địa chỉ người dùng |
| `COOKIE_SECURE=1` | Cookie chỉ đi qua HTTPS. Bật khi có HTTPS |

## 4. Chọn nơi đặt

Điều kiện bắt buộc: **ổ đĩa lưu bền** cho `KNL_DATA_DIR`, và **HTTPS**.

| Cách | Hợp khi | Lưu ý |
|---|---|---|
| **VPS nhỏ (Ubuntu) + Caddy** (khuyên dùng) | Muốn rẻ, ổn định, tự chủ | Caddy tự cấp HTTPS. Cần biết dùng SSH cơ bản (mục 5). |
| Render / Railway / Fly.io (dùng `Dockerfile`) | Không muốn quản lý máy | Phải gắn **volume/disk** vào `/data`. Gói miễn phí thường **không giữ dữ liệu** khi khởi động lại hoặc ngủ đông, không dùng cho dữ liệu thật. |
| Server nội bộ FTEL (qua VPN) | Tài liệu nhạy cảm | Nhờ IT. Cách làm như VPS. |

Gemini gói miễn phí giới hạn lượt gọi theo khóa. Nhiều người dùng cùng lúc dễ chạm giới hạn; web tự chuyển sang khóa dự phòng nếu có điền.

## 5. Cài trên VPS Ubuntu

```
sudo apt update && sudo apt install -y python3 caddy git
sudo useradd -r -m -s /usr/sbin/nologin knl
sudo mkdir -p /opt/knl /var/lib/knl && sudo chown knl /var/lib/knl
# chép mã vào /opt/knl: thư mục scripts/ và demo/index.html
```

`/etc/knl.env` (chmod 600, chủ sở hữu root):
```
GEMINI_API_KEY=...
HOST=127.0.0.1
PORT=8000
KNL_DATA_DIR=/var/lib/knl
TRUST_PROXY=1
COOKIE_SECURE=1
```

`/etc/systemd/system/knl.service`:
```
[Unit]
Description=KNL
After=network.target
[Service]
User=knl
WorkingDirectory=/opt/knl
EnvironmentFile=/etc/knl.env
ExecStart=/usr/bin/python3 -I scripts/server.py
Restart=always
[Install]
WantedBy=multi-user.target
```
`/etc/caddy/Caddyfile` (đổi tên miền, trỏ DNS về IP máy chủ):
```
knl.ten-mien-cua-ban.vn {
    reverse_proxy 127.0.0.1:8000
}
```
Chạy: `sudo systemctl enable --now knl caddy`, rồi tạo quản trị viên (mục 2, chạy với `sudo -u knl env $(cat /etc/knl.env | xargs) python3 scripts/tai_khoan.py ...`).

## 6. Sao lưu và giữ an toàn

- Sao lưu thư mục dữ liệu mỗi ngày (`data/users.json`, `data/state.json`).
- Không đưa `.env` hay `data/` lên Git (đã nằm trong `.gitignore`).
- Khóa API từng bị dán vào chat thì tạo khóa mới.
- Đổi mật khẩu quản trị viên định kỳ; khóa tài khoản người nghỉ việc.

## 7. Render (free) + Supabase: dữ liệu không mất khi Render khởi động lại

Render free chạy web, **Supabase** (Postgres, gói free) giữ tài khoản, phiên đăng nhập, nguồn và khung. Máy chủ gọi Supabase qua API REST bằng khóa bí mật; không cần cài thêm thư viện.

**A. Tạo cơ sở dữ liệu (làm trên https://supabase.com)**
1. Đăng ký, **New project** (đặt tên, đặt mật khẩu database, chọn vùng gần Việt Nam như Singapore).
2. Vào **SQL Editor → New query**, dán toàn bộ nội dung file `supabase/schema.sql`, bấm **Run**. Bảng `knl_store` được tạo, đã bật khóa dòng nên khóa công khai không đọc được gì.
3. Vào **Project Settings → API**, chép hai thứ:
   - **Project URL** (dạng `https://xxxx.supabase.co`) → `SUPABASE_URL`
   - Khóa **service_role** (bấm Reveal) → `SUPABASE_SERVICE_KEY`. Đây là khóa bí mật: không dán vào chat, không đưa lên GitHub, không dùng khóa `anon`.

**B. Đưa code lên GitHub (repo Private)**, vì dự án có tài liệu nội bộ. `.env` và `data/` đã được chặn.

**C. Tạo web trên Render**
1. https://render.com → **New → Blueprint** → chọn repo vừa tạo (Render đọc file `render.yaml`).
2. Nhập các biến Render hỏi: `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `KNL_ADMIN_PASSWORD` (mật khẩu admin đầu tiên, 10+ ký tự, KHÔNG dùng `123456`).
3. Deploy xong, mở địa chỉ `https://knl-xxxx.onrender.com`, đăng nhập `admin`, web bắt đổi mật khẩu.
4. Dòng đầu log của Render phải có `Nơi lưu dữ liệu: Supabase`. Nếu không có thì kiểm tra lại hai biến Supabase.
5. (Tùy chọn) Bật đăng nhập Google: thêm `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `PUBLIC_URL=https://knl-xxxx.onrender.com` ở **Environment**, và thêm `https://knl-xxxx.onrender.com/api/google/callback` vào Redirect URIs bên Google.

**Lưu ý**
- Render free **ngủ đông sau ~15 phút không ai dùng**, lần mở sau chờ khoảng một phút. Dữ liệu và phiên đăng nhập vẫn còn vì nằm ở Supabase.
- Nên chỉ chạy **một** bản web. Bản trên máy và web thật cùng nối một Supabase thì nguồn và khung không ghi đè nhau (trước mỗi lần lưu đều hỏi lại phiên bản, xem thì thấy trễ tối đa khoảng 10 giây), nhưng danh sách tài khoản vẫn có thể lệch cho tới khi khởi động lại.
- Supabase free tạm dừng project sau khoảng 1 tuần không có truy cập; vào dashboard bấm Restore là chạy lại. Dữ liệu không bị xóa.
- Sao lưu: Supabase → Table Editor → `knl_store` → Export **cả bảng**. Chỉ chép dòng `state` là thiếu, vì dữ liệu mới nằm ở các dòng `state/...`.
- Mở rộng sau này: muốn chuyển sang VPS chỉ cần bỏ hai biến Supabase, hoặc giữ nguyên.

**Thư viện (2026-12-25):** máy chủ cần thêm `pypdf` để đọc PDF, khai báo ở `requirements.txt`; Dockerfile tự cài khi Render dựng bản mới. Chạy trên máy: `pip install -r requirements.txt`. Thiếu thư viện này thì web vẫn chạy, chỉ phần PDF báo lỗi.

**Cách lưu dữ liệu chung (2026-12-25, `scripts/knl_state.py`)**
- Mỗi tài liệu, mỗi khung là một dòng riêng trong `knl_store`: `state/doc/<mã>`, `state/frame/<mã>`, `state/part/<tên>` (quy tắc, mã năng lực...), và `state/meta` (phiên bản, thứ tự). Không cần chạy thêm SQL.
- Sửa gì thì chỉ gửi và ghi phần đó (`PUT /api/state` với `patch`). Mỗi 15 giây trình duyệt hỏi `GET /api/state?since=<phiên bản>`: không có gì mới thì máy chủ trả gói vài chục byte, có thì chỉ trả phần đã đổi.
- **Lần đầu chạy bản này** máy chủ tự tách dòng `state` cũ, đọc lại đối chiếu, khớp hết mới dùng. Dòng `state` cũ được giữ nguyên làm bản sao lưu tại thời điểm chuyển. Tách không được thì web tự chạy kiểu cũ và ghi lý do ở log.
- Muốn quay về đúng lúc trước khi chuyển: Export cả bảng, xóa các dòng `state/...`, khởi động lại. Mọi thay đổi sau lúc chuyển sẽ mất.
- **Giới hạn:** tổng 50 MB (trước là 20 MB), đổi bằng biến `KNL_MAX_MB`. Giới hạn này theo RAM của máy chủ, không theo Supabase: đo thử 50 MB dữ liệu thì máy chủ dùng khoảng 300 MB, gói free của Render có 512 MB. Tăng RAM rồi mới tăng số này. Mỗi lần gửi lên tối đa 20 MB.
