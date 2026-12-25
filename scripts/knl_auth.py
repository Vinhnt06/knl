"""Tài khoản, phiên đăng nhập và kho dữ liệu chung cho KNL. Chỉ dùng thư viện chuẩn Python.

Dữ liệu nằm trong thư mục data/ (không commit):
  users.json     tài khoản (mật khẩu đã băm bằng scrypt, không lưu mật khẩu gốc)
  sessions.json  phiên đăng nhập đang còn hạn
  state.json     dữ liệu chung: nguồn, khung, quy tắc (mọi người cùng thấy)
Có Supabase thì tài khoản và phiên là hai dòng, còn dữ liệu chung tách nhiều dòng (xem knl_state.py).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sys
import threading
import time
from pathlib import Path
from typing import Any

import knl_state

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("KNL_DATA_DIR") or (ROOT_DIR / "data"))
USERS_FILE = DATA_DIR / "users.json"
SESSIONS_FILE = DATA_DIR / "sessions.json"
STATE_FILE = DATA_DIR / "state.json"

ROLES = ("admin", "user")
SESSION_TTL = 7 * 24 * 3600
MIN_PASSWORD = 10
USERNAME_RE = re.compile(r"^[a-z0-9._-]{3,40}$")
MAX_STATE_BYTES = 20 * 1024 * 1024      # mỗi lần gửi lên
# Tổng dữ liệu chung. Máy chủ giữ cả bộ trong bộ nhớ nên giới hạn theo RAM (gói free 512 MB), không theo ổ đĩa
MAX_TOTAL_MB = int(os.environ.get("KNL_MAX_MB") or 50)
STATE_RECHECK = 10                      # giây: hỏi lại cơ sở dữ liệu xem máy khác có vừa ghi không

# Sai mật khẩu 5 lần trong 10 phút thì khoá 10 phút (theo tên đăng nhập + địa chỉ máy)
MAX_FAILS = 5
FAIL_WINDOW = 600
LOCK_SECONDS = 600

_lock = threading.RLock()
_fails: dict[str, list[float]] = {}
_sessions: dict[str, dict[str, Any]] | None = None


class AuthError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


# ---------------------------------------------------------------- file helpers
def _ensure_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)
    except OSError:
        pass


def _supabase() -> tuple[str, str] | None:
    """Có SUPABASE_URL và SUPABASE_SERVICE_KEY thì lưu ở Supabase (Postgres) thay vì file."""
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()
    return (url, key) if url and key else None


_cache: dict[str, str] = {}  # bản nhớ tạm theo khóa (chỉ một máy chủ ghi), giảm số lần gọi ra ngoài


def _sb_request(method: str, query: str, body: Any = None, prefer: str = "", timeout: int = 15) -> Any:
    import gzip
    import urllib.error
    import urllib.request

    url, key = _supabase() or ("", "")
    headers = {"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json", "Accept-Encoding": "gzip"}
    if prefer:
        headers["Prefer"] = prefer
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(f"{url}/rest/v1/knl_store{query}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:200]
        raise AuthError(503, f"Cơ sở dữ liệu báo lỗi {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise AuthError(503, "Không kết nối được cơ sở dữ liệu.") from exc


def _read_json(path: Path, default: Any) -> Any:
    key = path.stem  # users | sessions | state
    if _supabase():
        if key not in _cache:
            rows = _sb_request("GET", f"?key=eq.{key}&select=value")
            if not rows:
                return default
            _cache[key] = json.dumps(rows[0]["value"], ensure_ascii=False)
        return json.loads(_cache[key])
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _write_json(path: Path, obj: Any) -> None:
    """File: ghi nguyên tử (file tạm rồi đổi tên). Supabase: upsert một dòng theo khóa."""
    key = path.stem
    if _supabase():
        _sb_request(
            "POST",
            "?on_conflict=key",
            {"key": key, "value": obj, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
            prefer="resolution=merge-duplicates,return=minimal",
        )
        _cache[key] = json.dumps(obj, ensure_ascii=False)
        return
    _ensure_dir()
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, path)


# ------------------------------------------------------------------ passwords
def hash_password(password: str, salt: bytes | None = None) -> dict[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return {"salt": salt.hex(), "hash": digest.hex()}


def check_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    if not salt_hex or not hash_hex:
        return False
    try:
        digest = hash_password(password, bytes.fromhex(salt_hex))["hash"]
    except ValueError:
        return False
    return hmac.compare_digest(digest, hash_hex)


def validate_password(password: str) -> None:
    if len(password) < MIN_PASSWORD:
        raise AuthError(400, f"Mật khẩu cần ít nhất {MIN_PASSWORD} ký tự.")
    if len(password) > 200:
        raise AuthError(400, "Mật khẩu quá dài.")
    if password.lower() == password and not any(c.isdigit() for c in password):
        raise AuthError(400, "Mật khẩu cần có chữ hoa hoặc chữ số.")


def random_password() -> str:
    alphabet = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789"
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(12))
        if any(c.isdigit() for c in pw) and any(c.isupper() for c in pw) and any(c.islower() for c in pw):
            return pw


# ---------------------------------------------------------------------- users
def _load_users() -> dict[str, dict[str, Any]]:
    return _read_json(USERS_FILE, {}).get("users", {})


def _save_users(users: dict[str, dict[str, Any]]) -> None:
    _write_json(USERS_FILE, {"users": users})


def public_user(username: str, rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "username": username,
        "name": rec.get("name", username),
        "role": rec.get("role", "user"),
        "email": rec.get("email", ""),
        "hasPassword": bool(rec.get("hash")),
        "disabled": bool(rec.get("disabled")),
        "mustChange": bool(rec.get("mustChange")),
        "created": rec.get("created", ""),
    }


def list_users() -> list[dict[str, Any]]:
    with _lock:
        return [public_user(u, r) for u, r in sorted(_load_users().items())]


def create_user(username: str, name: str, role: str, password: str | None = None, email: str = "", google_only: bool = False) -> tuple[dict[str, Any], str]:
    """Tạo tài khoản. Không đưa mật khẩu thì sinh ngẫu nhiên; trả về (tài khoản, mật khẩu tạm)."""
    username = (username or "").strip().lower()
    if not USERNAME_RE.match(username):
        raise AuthError(400, "Tên đăng nhập 3–40 ký tự: chữ thường, số, dấu . _ -")
    if role not in ROLES:
        raise AuthError(400, "Vai trò không hợp lệ.")
    email = _clean_email(email)
    pw = "" if google_only else (password or random_password())
    if pw:
        validate_password(pw)
    with _lock:
        users = _load_users()
        if username in users:
            raise AuthError(409, "Tên đăng nhập đã tồn tại.")
        if email and any(r.get("email") == email for r in users.values()):
            raise AuthError(409, "Email này đã gắn với tài khoản khác.")
        rec = {
            "name": (name or username).strip()[:80],
            "role": role,
            "email": email,
            "mustChange": bool(pw),
            "disabled": False,
            "created": time.strftime("%Y-%m-%d %H:%M"),
            **(hash_password(pw) if pw else {}),
        }
        users[username] = rec
        _save_users(users)
        return public_user(username, rec), pw


EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,}$")


def _clean_email(email: str) -> str:
    email = (email or "").strip().lower()
    if email and not EMAIL_RE.match(email):
        raise AuthError(400, "Email chưa đúng dạng.")
    return email


def find_by_email(email: str) -> tuple[str, dict[str, Any]] | None:
    email = (email or "").strip().lower()
    if not email:
        return None
    with _lock:
        for u, r in _load_users().items():
            if r.get("email") == email:
                return u, r
    return None


def _active_admins(users: dict[str, dict[str, Any]], excluding: str | None = None) -> int:
    return sum(
        1 for u, r in users.items() if r.get("role") == "admin" and not r.get("disabled") and u != excluding
    )


def update_user(username: str, *, role: str | None = None, disabled: bool | None = None, name: str | None = None, email: str | None = None) -> dict[str, Any]:
    with _lock:
        users = _load_users()
        rec = users.get(username)
        if not rec:
            raise AuthError(404, "Không có tài khoản này.")
        if role is not None:
            if role not in ROLES:
                raise AuthError(400, "Vai trò không hợp lệ.")
            if rec.get("role") == "admin" and role != "admin" and _active_admins(users, username) == 0:
                raise AuthError(400, "Phải còn ít nhất một quản trị viên đang hoạt động.")
            rec["role"] = role
        if disabled is not None:
            if disabled and rec.get("role") == "admin" and _active_admins(users, username) == 0:
                raise AuthError(400, "Phải còn ít nhất một quản trị viên đang hoạt động.")
            rec["disabled"] = bool(disabled)
        if name is not None:
            rec["name"] = name.strip()[:80] or username
        if email is not None:
            email = _clean_email(email)
            if email and any(r.get("email") == email for u, r in users.items() if u != username):
                raise AuthError(409, "Email này đã gắn với tài khoản khác.")
            rec["email"] = email
        _save_users(users)
        if rec.get("disabled"):
            drop_sessions(username)
        return public_user(username, rec)


def delete_user(username: str) -> None:
    with _lock:
        users = _load_users()
        rec = users.get(username)
        if not rec:
            raise AuthError(404, "Không có tài khoản này.")
        if rec.get("role") == "admin" and _active_admins(users, username) == 0:
            raise AuthError(400, "Phải còn ít nhất một quản trị viên đang hoạt động.")
        del users[username]
        _save_users(users)
        drop_sessions(username)


def reset_password(username: str) -> str:
    """Đặt lại mật khẩu tạm; người dùng phải đổi ở lần đăng nhập sau."""
    pw = random_password()
    with _lock:
        users = _load_users()
        rec = users.get(username)
        if not rec:
            raise AuthError(404, "Không có tài khoản này.")
        rec.update(hash_password(pw))
        rec["mustChange"] = True
        _save_users(users)
        drop_sessions(username)
    return pw


def change_password(username: str, old: str, new: str, keep_token: str | None = None) -> None:
    """Đổi mật khẩu; mọi phiên khác của tài khoản này bị thoát, chỉ giữ phiên đang dùng."""
    with _lock:
        users = _load_users()
        rec = users.get(username)
        if not rec or not check_password(old, rec.get("salt", ""), rec.get("hash", "")):
            raise AuthError(403, "Mật khẩu hiện tại chưa đúng.")
        validate_password(new)
        if new == old:
            raise AuthError(400, "Mật khẩu mới phải khác mật khẩu cũ.")
        rec.update(hash_password(new))
        rec["mustChange"] = False
        _save_users(users)
        drop_sessions(username, keep_token)


def bootstrap_admin() -> str | None:
    """Chưa có tài khoản nào mà có KNL_ADMIN_USER/KNL_ADMIN_PASSWORD thì tạo quản trị viên đầu tiên.

    Dùng cho máy chủ đám mây không có cửa sổ lệnh. Người đó bị buộc đổi mật khẩu khi đăng nhập.
    """
    user = os.environ.get("KNL_ADMIN_USER", "").strip().lower()
    pw = os.environ.get("KNL_ADMIN_PASSWORD", "")
    with _lock:
        if _load_users() or not user or not pw:
            return None
        create_user(user, os.environ.get("KNL_ADMIN_NAME", "Quản trị viên"), "admin", pw)
        return user


# ------------------------------------------------------------------- sessions
def _sessions_map() -> dict[str, dict[str, Any]]:
    global _sessions
    if _sessions is None:
        _sessions = _read_json(SESSIONS_FILE, {})
    return _sessions


def _persist_sessions() -> None:
    _write_json(SESSIONS_FILE, _sessions_map())


def _token_key(token: str) -> str:
    # Chỉ lưu băm của mã phiên: lộ file sessions.json cũng không dùng được để đăng nhập
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _client_key(username: str, ip: str) -> str:
    return f"{username}|{ip}"


def login(username: str, password: str, ip: str) -> tuple[str, dict[str, Any]]:
    username = (username or "").strip().lower()
    key = _client_key(username, ip)
    now = time.time()
    with _lock:
        recent = [t for t in _fails.get(key, []) if now - t < FAIL_WINDOW]
        _fails[key] = recent
        if len(recent) >= MAX_FAILS and now - recent[-1] < LOCK_SECONDS:
            raise AuthError(429, "Sai quá nhiều lần. Thử lại sau ít phút.")
        rec = _load_users().get(username)
        # Luôn băm một lần dù không có tài khoản, để thời gian trả lời không lộ tên đăng nhập có thật
        ok = check_password(password or "", rec.get("salt", ""), rec.get("hash", "")) if rec else check_password(password or "", "00" * 16, "00" * 32)
        if not rec or not ok or rec.get("disabled"):
            recent.append(now)
            _fails[key] = recent
            raise AuthError(401, "Sai tên đăng nhập hoặc mật khẩu.")
        _fails.pop(key, None)
        return create_session(username), public_user(username, rec)


def create_session(username: str) -> str:
    now = time.time()
    with _lock:
        token = secrets.token_urlsafe(32)
        sessions = _sessions_map()
        for k in [k for k, v in sessions.items() if v["exp"] < now]:
            del sessions[k]
        sessions[_token_key(token)] = {"user": username, "exp": now + SESSION_TTL}
        _persist_sessions()
        return token


def user_for_token(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    with _lock:
        sess = _sessions_map().get(_token_key(token))
        if not sess or sess["exp"] < time.time():
            return None
        rec = _load_users().get(sess["user"])
        if not rec or rec.get("disabled"):
            return None
        return public_user(sess["user"], rec)


def logout(token: str | None) -> None:
    if not token:
        return
    with _lock:
        if _sessions_map().pop(_token_key(token), None) is not None:
            _persist_sessions()


def drop_sessions(username: str, keep_token: str | None = None) -> None:
    with _lock:
        sessions = _sessions_map()
        keep = _token_key(keep_token) if keep_token else None
        gone = [k for k, v in sessions.items() if v["user"] == username and k != keep]
        for k in gone:
            del sessions[k]
        if gone:
            _persist_sessions()


# ----------------------------------------------------------------- shared state
_state: dict[str, Any] | None = None   # bản đang giữ trong bộ nhớ, không sửa tại chỗ
_state_at = 0.0                        # lần cuối đối chiếu với cơ sở dữ liệu
_state_stamp: Any = None               # dấu của file state.json lúc đọc
_one_row = False                       # tách dòng chưa được: tạm lưu một dòng như trước


def _hidden_ids(data: Any) -> set[Any]:
    return {d.get("id") for d in (data or {}).get("docs") or [] if is_background(d)}


def _file_stamp() -> Any:
    try:
        st = STATE_FILE.stat()
        return (st.st_mtime_ns, st.st_size, st.st_ino)
    except OSError:
        return None


def _load_split() -> dict[str, Any]:
    """Đọc dữ liệu đã tách dòng; lần đầu thì tách từ dòng "state" cũ. Tách không được thì vẫn chạy kiểu cũ."""
    global _one_row
    try:
        found = knl_state.load(_sb_request)
    except knl_state.BadState as exc:
        raise AuthError(503, str(exc)) from exc
    if found is not None:
        return found
    _cache.pop("state", None)
    old = _read_json(STATE_FILE, {"version": 0, "data": None})
    _cache.pop("state", None)
    if old.get("data") is None:
        return {"version": 0, "data": None, "rev": None}
    try:
        return knl_state.migrate(_sb_request, old, _hidden_ids)
    except (knl_state.BadState, AuthError) as exc:
        print(f"KNL: chưa tách được dữ liệu, tạm lưu kiểu cũ: {getattr(exc, 'message', exc)}", file=sys.stderr)
        try:
            split = knl_state.remote_version(_sb_request) is not None
        except AuthError:
            raise AuthError(503, "Không kết nối được cơ sở dữ liệu.") from exc
        if split:      # mục lục đã ghi rồi thì không được quay về dòng cũ
            raise AuthError(503, "Chưa đọc được dữ liệu. Thử lại sau ít phút.") from exc
        _one_row = True
        return knl_state.with_rev(old, _hidden_ids)


def read_state(strict: bool = False) -> dict[str, Any]:
    """`strict` (trước khi ghi): luôn hỏi cơ sở dữ liệu xem có máy khác vừa ghi không."""
    global _state, _state_at, _state_stamp
    with _lock:
        if not _supabase():
            stamp = _file_stamp()
            if _state is None or stamp != _state_stamp:
                _state = knl_state.with_rev(_read_json(STATE_FILE, {"version": 0, "data": None}), _hidden_ids)
                _state_stamp = stamp
            return _state
        if _state is None:
            _state = _load_split()
            _state_at = time.monotonic()
        elif not _one_row and (strict or time.monotonic() - _state_at > STATE_RECHECK):
            try:
                if (knl_state.remote_version(_sb_request) or 0) != _state["version"]:
                    _state = _load_split()
                _state_at = time.monotonic()
            except AuthError:
                if strict:
                    raise
        return _state


def _store_state(new: dict[str, Any], write: list[str], drop: list[str]) -> None:
    global _state, _state_at, _state_stamp
    if not _supabase():
        _write_json(STATE_FILE, new)
        _state_stamp = _file_stamp()
    elif _one_row:
        _write_json(STATE_FILE, {"version": new["version"], "data": new["data"]})
        _cache.pop("state", None)
    else:
        knl_state.save(_sb_request, new, write, drop)
        _state_at = time.monotonic()
    _state = new


def state_for(username: str, is_admin: bool, since: int = 0, state: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dữ liệu người này được xem. Có `since` thì chỉ gồm phần đổi sau phiên bản đó."""
    state = state or read_state()
    if since and since == state["version"]:
        return {"version": state["version"], "same": True}
    view = filter_state({"version": state["version"], "data": state["data"]}, username, is_admin)
    return knl_state.delta(state, view, since, is_admin) if since else view


def write_state(base_version: int, data: Any, is_admin: bool, username: str = "", patch: Any = None) -> dict[str, Any]:
    """Lưu dữ liệu chung nếu người gửi đang giữ bản mới nhất; sai phiên bản thì báo xung đột.
    `patch` là phần vừa đổi (trình duyệt mới); `data` là cả bộ (trang mở từ trước, hoặc lần lưu đầu tiên)."""
    if not isinstance(data if patch is None else patch, dict):
        raise AuthError(400, "Dữ liệu không hợp lệ.")
    with _lock:
        cur = read_state(strict=True)
        if base_version != cur["version"]:
            raise StateConflict(cur)
        if patch is not None:
            view = filter_state({"version": cur["version"], "data": cur["data"]}, username, is_admin)
            try:
                data = knl_state.apply_patch(cur, view, patch)
            except knl_state.BadState as exc:
                raise AuthError(400, str(exc)) from exc
        if not is_admin and cur.get("data") is not None:
            # Quy tắc AI do quản trị viên đặt; người dùng thường không được đổi
            if data.get("cfg") is not cur["data"].get("cfg") and json.dumps(data.get("cfg"), sort_keys=True) != json.dumps(cur["data"].get("cfg"), sort_keys=True):
                raise AuthError(403, "Chỉ quản trị viên được đổi quy tắc AI.")
        data = dict(
            data,
            frames=_merge_frames(cur.get("data"), data.get("frames"), is_admin, username),
            docs=_merge_docs(cur.get("data"), data.get("docs"), is_admin, username),
        )
        data = _merge_shared(cur.get("data"), data, is_admin)
        try:
            new, write, drop = knl_state.advance(cur, data, _hidden_ids)
        except knl_state.BadState as exc:
            raise AuthError(400, str(exc)) from exc
        size = knl_state.total_bytes(new)
        # Đã đầy thì vẫn cho xóa bớt
        if size > MAX_TOTAL_MB * 1024 * 1024 and size > knl_state.total_bytes(cur):
            raise AuthError(413, f"Kho dữ liệu chung đã đầy ({MAX_TOTAL_MB} MB). Báo quản trị viên xóa bớt tài liệu cũ.")
        _store_state(new, write, drop)
        return new


def _merge_shared(cur_data: Any, data: dict[str, Any], is_admin: bool) -> dict[str, Any]:
    """Mã năng lực đã cấp thì không đổi, không mất; số thứ tự không lùi; kho cất riêng chỉ được thêm."""
    cur = cur_data if isinstance(cur_data, dict) else {}
    sent_codes = data.get("codes") if isinstance(data.get("codes"), dict) else {}
    out = dict(data, codes={**sent_codes, **(cur.get("codes") or {})})
    seqs = [x for x in (cur.get("seq"), data.get("seq")) if isinstance(x, (int, float))]
    out["seq"] = max(seqs, default=0)
    if not is_admin and isinstance(cur.get("parked"), dict):
        sent = data.get("parked") if isinstance(data.get("parked"), dict) else {}
        merged = {}
        for k in ("frames", "docs"):
            have = [x for x in (cur["parked"].get(k) or []) if isinstance(x, dict)]
            ids = {x.get("id") for x in have}
            merged[k] = have + [x for x in (sent.get(k) or []) if isinstance(x, dict) and x.get("id") not in ids]
        out["parked"] = merged
    return out


def visible_frame(username: str, frame: dict[str, Any]) -> bool:
    """Khung đã lưu (có phiên bản), Cốt lõi hay Chuyên môn, ai cũng xem và dùng được;
    bản nháp chưa lưu chỉ người tạo (và quản trị viên) thấy."""
    return frame.get("owner") == username or bool(frame.get("versions"))


HIDDEN_NAME = "Tài liệu chung của công ty"
HIDDEN_LINE = "Theo định hướng công ty"
BG_LINES = 150          # tài liệu nền dài hơn số ý này thì phải có bản rút gọn (quản trị viên đổi được)
BG_CHARS = 40000        # chặn trên về độ dài mỗi tài liệu nền gửi nguyên văn


def place_of(doc: Any) -> str:
    """Quản trị viên đặt tài liệu ở đâu: core, cm, all (Mặc định: khung nào cũng kèm), later (Chưa phân loại).
    Rỗng là theo loại tài liệu như trước. Phải khớp placeOf() ở demo/index.html."""
    if not isinstance(doc, dict):
        return ""
    if doc.get("place") in ("core", "cm", "all", "later"):
        return doc["place"]
    # Dữ liệu cũ: công tắc Mặc định từng có phạm vi riêng. Có giới hạn thì không tự mở rộng ra mọi khung
    bg = doc.get("bg")
    if isinstance(bg, dict):
        wide = bg.get("on") and bg.get("core") is not False and bg.get("cm") is not False and not str(bg.get("only") or "").strip()
        return "all" if wide else "later"
    if bg is not False and doc.get("type") == "khac" and (doc.get("byAdmin") is True or doc.get("owner") in (None, "", "admin")):
        return "later"
    return ""


def is_background(doc: Any) -> bool:
    """Tài liệu người dùng thường không được thấy: Mặc định và Chưa phân loại."""
    return place_of(doc) in ("all", "later")


def _hide_refs(frame: dict[str, Any], hidden: set[Any]) -> dict[str, Any]:
    """Khung của người khác từng trích tài liệu nền: che tên và câu trích, giữ nguyên phần năng lực."""
    def items(lst: Any) -> Any:
        return [
            dict(i, **{"from": [dict(x, text=HIDDEN_LINE) if isinstance(x, dict) and x.get("doc") in hidden else x for x in i["from"]]})
            if isinstance(i, dict) and isinstance(i.get("from"), list) else i
            for i in lst or []
        ]

    out = dict(frame, items=items(frame.get("items")))
    if isinstance(frame.get("removed"), list):
        out["removed"] = items(frame["removed"])
    versions = []
    for v in frame.get("versions") or []:
        snap = v.get("snap") if isinstance(v, dict) else None
        if isinstance(snap, dict):
            sel, names = snap.get("sel") or [], snap.get("sources")
            snap = dict(snap, items=items(snap.get("items")))
            if isinstance(names, list):
                snap["sources"] = [HIDDEN_NAME if i < len(sel) and sel[i] in hidden else n for i, n in enumerate(names)]
            v = dict(v, snap=snap)
        versions.append(v)
    out["versions"] = versions
    return out


def filter_state(state: dict[str, Any], username: str, is_admin: bool) -> dict[str, Any]:
    if is_admin or not isinstance(state.get("data"), dict):
        return state
    data = dict(state["data"])
    docs = data.get("docs") or []
    back = [d for d in docs if is_background(d)]
    hidden = {d.get("id") for d in back}
    # Từ AI tìm được (scan) chỉ để quản trị viên sửa quy tắc, không gửi cho người dùng
    data["docs"] = [{k: v for k, v in d.items() if k != "scan"} for d in docs if not is_background(d)]
    frames = [f for f in (data.get("frames") or []) if visible_frame(username, f)]
    data["frames"] = [f if f.get("owner") == username or not hidden else _hide_refs(f, hidden) for f in frames]
    # Chỉ báo mã tài liệu (để khung cũ không báo "đã xóa") và khung Cốt lõi có sẵn định hướng hay chưa
    return {**state, "data": data, "background": {"ids": sorted(str(i) for i in hidden), "core": bool(background_for(state["data"]))}}


def background_for(data: Any) -> list[dict[str, Any]]:
    """Tài liệu Mặc định: khung nào cũng kèm. Không trả tên tài liệu."""
    data = data if isinstance(data, dict) else {}
    size = (((data.get("cfg") or {}).get("rules") or {}).get("size") or {}).get("bg")
    limit = size[0] if isinstance(size, list) and size and isinstance(size[0], (int, float)) else BG_LINES
    out: list[dict[str, Any]] = []
    for d in data.get("docs") or []:
        if place_of(d) != "all":
            continue
        brief = [x.strip() for x in str((d.get("brief") or {}).get("text") or "").split("\n") if x.strip()]
        lines = brief or [str(x.get("t") if isinstance(x, dict) else x) for x in d.get("lines") or []]
        if not lines or (not brief and (len(lines) > limit or sum(map(len, lines)) > BG_CHARS)):
            continue
        out.append({"id": str(d.get("id")), "lines": lines})
    return out


def _vkey(v: dict[str, Any]) -> str:
    return json.dumps({k: v.get(k) for k in ("v", "at", "snap")}, sort_keys=True, ensure_ascii=False)


def _check_versions(old: dict[str, Any] | None, new: dict[str, Any]) -> None:
    """Phiên bản đã lưu là bản chốt: chỉ được thêm bản mới, không sửa hay xóa bản cũ."""
    if not old or old is new:
        return
    new_by_v = {v.get("v"): v for v in (new.get("versions") or []) if isinstance(v, dict)}
    for ov in old.get("versions") or []:
        nv = new_by_v.get(ov.get("v"))
        if nv is None or _vkey(nv) != _vkey(ov):
            raise AuthError(403, "Phiên bản đã lưu là bản chốt, không sửa hoặc xóa được. Hãy lưu thành phiên bản mới.")


def _merge_frames(cur_data: Any, sent: Any, is_admin: bool, username: str) -> list[dict[str, Any]]:
    cur_frames = [f for f in ((cur_data or {}).get("frames") or []) if isinstance(f, dict)]
    cur_by_id = {f.get("id"): f for f in cur_frames}
    sent = [f for f in (sent or []) if isinstance(f, dict)]
    if is_admin:
        for f in sent:
            _check_versions(cur_by_id.get(f.get("id")), f)
        # Khung mới chưa có người tạo thì ghi tên người gửi
        return [f if (f.get("owner") or f.get("id") in cur_by_id) else dict(f, owner=username) for f in sent]
    out: list[dict[str, Any]] = []
    for f in sent:
        fid = f.get("id")
        old = cur_by_id.get(fid)
        if old is not None and old.get("owner") != username:
            # Khung của người khác chỉ để xem: bản gửi lên bị bỏ, giữ nguyên bản đang có ở máy chủ
            continue
        if f is old:
            out.append(f)
            continue
        _check_versions(old, f)
        out.append(dict(f, owner=username))
    # Khung của người khác (mọi loại) luôn giữ nguyên bản ở máy chủ
    others = [f for f in cur_frames if f.get("owner") != username]
    return out + others


def _doc_key(d: dict[str, Any]) -> str:
    keep = ("id", "name", "type", "pos", "dept", "ver", "at", "lines", "history")
    return json.dumps({k: d.get(k) for k in keep}, sort_keys=True, ensure_ascii=False)


def _merge_docs(cur_data: Any, sent: Any, is_admin: bool, username: str) -> list[dict[str, Any]]:
    """Ai cũng thấy và tải thêm được tài liệu; chỉ người tải lên (và quản trị viên) sửa hoặc xóa được tài liệu đó."""
    cur_docs = [d for d in ((cur_data or {}).get("docs") or []) if isinstance(d, dict)]
    cur_by_id = {d.get("id"): d for d in cur_docs}
    sent = [d for d in (sent or []) if isinstance(d, dict)]
    if is_admin or cur_data is None:
        return [d if (d.get("owner") or d.get("id") in cur_by_id) else dict(d, owner=username) for d in sent]
    out: list[dict[str, Any]] = []
    for d in sent:
        old = cur_by_id.get(d.get("id"))
        if is_background(old):
            continue  # tài liệu nền: người dùng thường không thấy, không sửa được; máy chủ giữ bản của mình
        if old is not None and old.get("owner") != username:
            if d is not old and _doc_key(old) != _doc_key(d):
                raise AuthError(403, "Bạn không sửa hoặc xóa được tài liệu của người khác.")
            continue  # không đổi: giữ bản của máy chủ
        if d is old:
            out.append(d)
            continue
        # Nơi đặt tài liệu, bản rút gọn và gợi ý quy tắc: chỉ quản trị viên đặt được
        mine = {k: v for k, v in d.items() if k not in ("place", "bg", "brief", "scan", "byAdmin")}
        keep = {k: old[k] for k in ("place", "bg", "brief", "scan", "byAdmin") if old is not None and k in old}
        out.append({**mine, "byAdmin": False, **keep, "owner": username})
    others = [d for d in cur_docs if d.get("owner") != username or is_background(d)]
    return out + others


class StateConflict(Exception):
    def __init__(self, current: dict[str, Any]) -> None:
        super().__init__("conflict")
        self.current = current
