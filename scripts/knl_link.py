"""Mở một đường link và lấy phần chữ, để web KNL dùng làm tài liệu nguồn.

An toàn: chỉ http/https cổng 80/443, chỉ địa chỉ Internet công khai (chặn mạng nội bộ, kể cả khi
trang chuyển hướng), nối thẳng tới đúng IP đã kiểm tra, giới hạn dung lượng và thời gian.
Không lưu và không ghi log đường link. Chỉ dùng thư viện chuẩn.
"""

from __future__ import annotations

import base64
import http.client
import ipaddress
import re
import socket
import ssl
import threading
import time
import urllib.parse
import zlib
from html.parser import HTMLParser
from typing import Any

import knl_pdf
from knl_auth import AuthError

MAX_BYTES = 2_000_000       # khớp FILE_MAX ở demo/index.html
OFFICE_BYTES = 10_000_000   # Word, Excel hay kèm ảnh; khớp OFFICE_MAX ở demo/index.html
MAX_TEXT = 60_000           # số ký tự nhiều nhất gửi lại cho web
MAX_HOPS = 5
CONNECT_TIMEOUT = 8
TOTAL_TIMEOUT = 20
FILE_TIMEOUT = 45           # PDF, Word, Excel được phép lớn hơn trang web nên cho tải lâu hơn
PER_HOUR = 40               # số link mỗi người được đọc trong một giờ

_used: dict[str, list[float]] = {}
_lock = threading.Lock()

LOGIN_HOSTS = {"accounts.google.com", "login.microsoftonline.com", "login.live.com", "login.microsoft.com"}
LOGIN_MSG = "Link này cần đăng nhập nên không đọc được. Mở quyền cho mọi người có link, hoặc tải file lên."
FILE_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
    "text/csv": "csv",
}


def check_rate(username: str) -> None:
    now = time.time()
    with _lock:
        recent = [t for t in _used.get(username, []) if now - t < 3600]
        if len(recent) >= PER_HOUR:
            raise AuthError(429, f"Mỗi giờ đọc tối đa {PER_HOUR} link. Thử lại sau, hoặc dán nội dung vào ô bên dưới.")
        _used[username] = recent + [now]


def public_ip(text: str) -> bool:
    ip = ipaddress.ip_address(text)
    if isinstance(ip, ipaddress.IPv6Address):
        # IPv6 bọc địa chỉ IPv4: xét địa chỉ thật bên trong; dải chuyển đổi NAT64 thì chặn hẳn
        inner = ip.ipv4_mapped or ip.sixtofour
        if inner:
            return public_ip(str(inner))
        if ip in ipaddress.ip_network("64:ff9b::/96") or ip in ipaddress.ip_network("64:ff9b:1::/48"):
            return False
    return ip.is_global and not ip.is_multicast and not ip.is_reserved


def resolve(host: str, port: int) -> list[str]:
    try:
        found = [info[4][0] for info in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    except (OSError, UnicodeError):
        raise AuthError(400, "Không tìm thấy trang này. Kiểm tra lại đường link.")
    if not found or not all(public_ip(ip) for ip in found):
        raise AuthError(400, "Link này trỏ vào mạng nội bộ nên máy chủ không mở. Hãy tải file lên hoặc dán nội dung.")
    return sorted(set(found), key=lambda ip: ":" in ip)  # thử IPv4 trước


def parse_url(url: str) -> urllib.parse.SplitResult:
    bad = AuthError(400, "Đường link không hợp lệ. Link phải bắt đầu bằng http:// hoặc https://.")
    if len(url) > 2000 or re.search(r"[\x00-\x20\x7f]", url):
        raise bad
    try:
        u = urllib.parse.urlsplit(url)
        port = u.port
        host = (u.hostname or "").encode("idna").decode("ascii")
    except (ValueError, UnicodeError):
        raise bad
    if u.scheme not in ("http", "https") or not host or u.username is not None or u.password is not None:
        raise bad
    if port not in (None, 80, 443):
        raise AuthError(400, "Chỉ mở được link web thông thường (không có số cổng lạ).")
    return u._replace(netloc=(f"[{host}]" if ":" in host else host) + (f":{port}" if port else ""), fragment="")


def rewrite(url: str) -> str:
    """Google Docs, Sheets, Slides: dùng bản xuất chữ, vì trang soạn thảo không có sẵn nội dung. File trên Drive: tải thẳng."""
    m = re.match(r"^https?://drive\.google\.com/(?:file/(?:u/\d+/)?d/|(?:open|uc)\?(?:[^#]*&)?id=)([\w-]{20,})", url)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    if re.match(r"^https?://drive\.google\.com/drive/", url):
        raise AuthError(400, "Đây là link thư mục Drive. Mở thư mục, lấy link của từng file rồi dán.")
    m = re.match(r"^https?://docs\.google\.com/(document|spreadsheets|presentation)/(?:u/\d+/)?d/([\w-]{20,})(?:[/?#]|$)", url)
    if not m:
        return url
    kind, doc = m.groups()
    tail = {"document": "export?format=txt", "spreadsheets": "export?format=xlsx", "presentation": "export/txt"}[kind]
    return f"https://docs.google.com/{kind}/d/{doc}/{tail}"


class _Conn(http.client.HTTPConnection):
    """Nối tới đúng IP đã kiểm tra, nhưng vẫn xác thực chứng chỉ theo tên miền."""

    def __init__(self, host: str, port: int, ips: list[str], tls: bool) -> None:
        super().__init__(host, port, timeout=CONNECT_TIMEOUT)
        self._ips, self._tls = ips, tls

    def connect(self) -> None:
        last: OSError | None = None
        for ip in self._ips[:3]:
            try:
                sock = socket.create_connection((ip, self.port), CONNECT_TIMEOUT)
                try:
                    self.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=self.host) if self._tls else sock
                except BaseException:
                    sock.close()
                    raise
                return
            except ssl.SSLError:
                raise
            except OSError as exc:
                last = exc
        raise last or OSError("connect")


def _read(resp: http.client.HTTPResponse, deadline: float) -> bytes:
    out, limit = b"", MAX_BYTES
    too_big = AuthError(400, "Trang hoặc file này lớn hơn 2 MB. Hãy dán phần cần dùng vào ô bên dưới.")
    while True:
        if time.monotonic() > deadline:
            raise TimeoutError
        chunk = resp.read1(65536)
        if not chunk:
            break
        out += chunk
        if limit == MAX_BYTES and out[:5] == b"%PDF-":
            limit, deadline = knl_pdf.MAX_BYTES, deadline - TOTAL_TIMEOUT + FILE_TIMEOUT
            too_big = AuthError(400, "File PDF ở link này lớn hơn 10 MB nên không đọc được. Tách nhỏ file rồi tải lên.")
        elif limit == MAX_BYTES and out[:4] == b"PK\x03\x04":
            limit, deadline = OFFICE_BYTES, deadline - TOTAL_TIMEOUT + FILE_TIMEOUT
            too_big = AuthError(400, "File ở link này lớn hơn 10 MB nên không đọc được. Bỏ bớt ảnh hoặc tách nhỏ file rồi tải lên.")
        if len(out) > limit:
            raise too_big
    if resp.getheader("Content-Encoding", "").lower() in ("gzip", "deflate"):
        d = zlib.decompressobj(47)
        out = d.decompress(out, MAX_BYTES + 1)
        if len(out) > MAX_BYTES:
            raise too_big
    return out


def fetch(url: str) -> tuple[bytes, dict[str, str], str]:
    deadline = time.monotonic() + TOTAL_TIMEOUT
    for _ in range(MAX_HOPS + 1):
        u = parse_url(url)
        host, tls = u.hostname or "", u.scheme == "https"
        if host in LOGIN_HOSTS:
            raise AuthError(400, LOGIN_MSG)
        port = u.port or (443 if tls else 80)
        conn = _Conn(host, port, resolve(host, port), tls)
        try:
            target = urllib.parse.quote((u.path or "/") + (f"?{u.query}" if u.query else ""), safe="/%:=&?~#+!$,;'@()*[]")
            conn.request("GET", target, headers={
                "Host": u.netloc, "User-Agent": "Mozilla/5.0 (compatible; LinkReader/1.0)",
                "Accept": "text/html,application/xhtml+xml,text/plain,*/*;q=0.5",
                "Accept-Language": "vi,en;q=0.7", "Accept-Encoding": "identity", "Connection": "close",
            })
            resp = conn.getresponse()
            if resp.status in (301, 302, 303, 307, 308) and resp.getheader("Location"):
                url = urllib.parse.quote(urllib.parse.urljoin(u.geturl(), resp.getheader("Location", "")), safe="/%:=&?~#+!$,;'@()*[]")
                continue
            if resp.status in (401, 407):
                raise AuthError(400, LOGIN_MSG)
            if resp.status in (403, 429, 451):
                raise AuthError(400, "Trang này chặn không cho máy đọc, hoặc cần đăng nhập. Hãy mở trang, chép nội dung rồi dán vào ô bên dưới.")
            if resp.status in (404, 410):
                raise AuthError(400, "Trang này không còn (lỗi 404). Kiểm tra lại đường link.")
            if resp.status != 200:
                raise AuthError(400, f"Trang này đang lỗi (mã {resp.status}). Thử lại sau, hoặc dán nội dung vào ô bên dưới.")
            head = {"type": resp.getheader("Content-Type", ""), "disp": resp.getheader("Content-Disposition", "")}
            return _read(resp, deadline), head, u.path
        except TimeoutError:
            raise AuthError(400, "Trang này trả lời quá chậm. Thử lại sau, hoặc dán nội dung vào ô bên dưới.")
        except ssl.SSLError:
            raise AuthError(400, "Chứng chỉ bảo mật của trang này không hợp lệ nên máy chủ không mở.")
        except (OSError, http.client.HTTPException, zlib.error):
            raise AuthError(400, "Không mở được trang này. Kiểm tra lại đường link, hoặc dán nội dung vào ô bên dưới.")
        finally:
            conn.close()
    raise AuthError(400, "Link này chuyển hướng quá nhiều lần nên không mở được.")


SKIP = {"script", "style", "noscript", "template", "svg", "nav", "footer", "aside", "form", "button", "select", "iframe", "dialog"}
BLOCK = {"p", "div", "li", "ul", "ol", "br", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "section", "article", "main",
         "header", "blockquote", "pre", "dt", "dd", "figcaption", "hr"}


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.all: list[str] = []
        self.main: list[str] = []
        self.title = ""
        self._skip: list[str] = []
        self._main = 0
        self._title = False

    def _put(self, s: str) -> None:
        self.all.append(s)
        if self._main:
            self.main.append(s)

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in SKIP:
            self._skip.append(tag)
        elif tag == "title" and not self.title and not self._skip:
            self._title = True
        elif tag in ("main", "article"):
            self._main += 1
        if tag in BLOCK:
            self._put("\n")
        elif tag in ("td", "th"):
            self._put(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._skip:
            while self._skip and self._skip.pop() != tag:
                pass
        elif tag == "title":
            self._title = False
        elif tag in ("main", "article") and self._main:
            self._put("\n")
            self._main -= 1
        if tag in BLOCK:
            self._put("\n")

    def handle_data(self, data: str) -> None:
        if self._title:
            self.title += data
        elif not self._skip:
            self._put(re.sub(r"\s+", " ", data))


def tidy(text: str) -> str:
    seen: set[str] = set()
    out = []
    for line in text.replace("\ufeff", "").splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if line and line.lower() not in seen:
            seen.add(line.lower())
            out.append(line)
    return "\n".join(out)


def html_text(page: str) -> tuple[str, str]:
    p = _Text()
    p.feed(page)
    p.close()
    whole, main = tidy("".join(p.all)), tidy("".join(p.main))
    return re.sub(r"\s+", " ", p.title).strip(), main if len(main) >= 400 else whole


def decode(raw: bytes, ctype: str) -> str:
    m = re.search(r"charset=[\"']?([\w-]+)", ctype, re.I) or re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:4096], re.I)
    name = m.group(1) if m else "utf-8"
    name = name.decode("ascii", "ignore") if isinstance(name, bytes) else name
    try:
        return raw.decode(name, errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


def file_name(disp: str, path: str) -> str:
    m = re.search(r"filename\*=UTF-8''([^;]+)", disp, re.I)
    name = urllib.parse.unquote(m.group(1)) if m else ""
    if not name:
        m = re.search(r'filename="?([^";]+)', disp, re.I)
        name = m.group(1) if m else urllib.parse.unquote(path.rsplit("/", 1)[-1])
    return re.sub(r"[\x00-\x1f/\\]+", " ", name).strip()[:120]


def read_link(url: str, username: str = "") -> dict[str, Any]:
    """Trả {kind: "text", title, text, cut}, {kind: "file", name, data} (file Word, Excel, CSV do trình duyệt đọc)
    hoặc {kind: "pdf", name, text, pages, need, file} (xem knl_pdf)."""
    raw, head, path = fetch(rewrite(url.strip()))
    ctype = head["type"].split(";")[0].strip().lower()
    name = file_name(head["disp"], path)
    ext = (re.search(r"\.(docx|xlsx|csv|pdf|txt|md)$", name, re.I) or [None, ""])[1].lower()
    if raw[:5] == b"%PDF-" or ctype == "application/pdf":
        return {**knl_pdf.read_pdf(raw, username), "name": re.sub(r"\.pdf$", "", name, flags=re.I) or "PDF từ link"}
    office = FILE_TYPES.get(ctype) or (ext if ext in ("docx", "xlsx") and raw[:2] == b"PK" else "")
    if office:
        base = re.sub(r"\.[A-Za-z0-9]{2,5}$", "", name) or "Tài liệu từ link"
        return {"kind": "file", "name": f"{base}.{office}", "data": base64.b64encode(raw).decode("ascii")}
    if ctype in ("text/html", "application/xhtml+xml") or (not ctype and b"<html" in raw[:2000].lower()):
        title, text = html_text(decode(raw, head["type"]))
    elif ctype.startswith("text/") or ext in ("txt", "md"):
        title, text = re.sub(r"\.[A-Za-z0-9]{2,5}$", "", name), tidy(decode(raw, head["type"]))
    else:
        raise AuthError(400, "Link này không phải trang chữ (có thể là ảnh, video hoặc loại file chưa hỗ trợ).")
    if len(text) < 80:
        raise AuthError(400, "Vào được link nhưng không thấy chữ để đọc. Trang có thể cần đăng nhập hoặc chỉ hiện nội dung khi mở bằng trình duyệt. Hãy chép nội dung rồi dán vào ô bên dưới.")
    return {"kind": "text", "title": title[:160], "text": text[:MAX_TEXT], "cut": len(text) > MAX_TEXT}
