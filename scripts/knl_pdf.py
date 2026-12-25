"""Đọc file PDF cho web KNL.

Lấy lớp chữ có sẵn trước (không tốn lượt AI). File scan, chữ lỗi font hoặc có bảng thì giữ tạm file trong
bộ nhớ vài phút để Gemini đọc (việc "pdf" ở /api/ai). Không ghi file xuống đĩa.
Phần đọc chữ chạy ở tiến trình riêng, có giới hạn thời gian và bộ nhớ, để file hỏng không làm treo máy chủ.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from knl_auth import AuthError  # noqa: E402

MAX_BYTES = 10_000_000      # khớp PDF_MAX ở demo/index.html
MAX_PAGES = 300
AI_PAGES = 60               # trần của máy chủ; số quản trị viên đặt ở Khuôn đầu ra nằm trong trần này
READ_TIMEOUT = 40
KEEP_SECONDS = 900
KEEP_BYTES = 40_000_000

_held: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()
_slots = threading.Semaphore(2)

LOCKED = "File PDF này có mật khẩu nên không đọc được. Bỏ mật khẩu rồi tải lại."
BROKEN = "File PDF này bị hỏng hoặc không đúng định dạng nên không đọc được. Mở thử file, lưu lại rồi tải lên."

BULLET = re.compile(r"^\s*(?:[-–—•●○▪■◦*+➢✓\uf0b7\uf0a7\uf0d8]|\(?\d{1,2}(?:\.\d{1,2})*[.)]|\(?[a-zđA-Z][.)])\s+")
BARE = re.compile(r"^\s*(?:[-–—•●○▪■◦*+➢✓\uf0b7\uf0a7\uf0d8]|\d{1,2}[.)])\s*$")


def garbled(text: str) -> bool:
    """Chữ lấy ra bị lỗi font: ký tự lạ, hoặc font Việt cũ (TCVN3, VNI) ra kiểu "C«ng ty"."""
    letters = [c for c in text if not c.isspace()]
    if not letters:
        return False
    odd = sum(1 for c in letters if c == "\ufffd" or 0xE000 <= ord(c) <= 0xF8FF or ord(c) < 32) + 5 * text.count("(cid:")
    words = re.findall(r"\S+", text)
    old = sum(1 for w in words if re.search(r"[A-Za-z][«»¬­®¸µ¶·¹¨©ª¦§¤¢£¥¼½¾¿×÷]|[«»¬®¸µ¶·¹¨ª¦¤¢£¥¼½¾¿×÷][A-Za-z]", w))
    return odd / len(letters) > 0.05 or (len(words) >= 8 and old / len(words) > 0.12)


def join_lines(pages: list[str]) -> str:
    """PDF ngắt dòng theo bề rộng trang: nối lại thành từng ý, bỏ số trang và dòng đầu/cuối trang lặp lại."""
    split = [[re.sub(r"\s+", " ", x).strip() for x in p.splitlines()] for p in pages]
    split = [[x for x in p if x] for p in split]
    # Chỉ gộp số khi dòng có chữ "trang", để không bỏ nhầm tiêu đề kiểu "1. Mục một", "2. Mục hai"
    same = lambda x: re.sub(r"\d+", "#", x) if re.search(r"\b(?:trang|page)\b", x, re.I) else x
    edge = Counter(same(x) for p in split for x in set(p[:2] + p[-2:]) if not x.endswith("."))
    repeat = {k for k, n in edge.items() if len(split) >= 3 and n >= max(3, len(split) * 0.6)}
    out: list[str] = []
    for p in split:
        lines = [x for i, x in enumerate(p) if not ((i < 2 or i >= len(p) - 2) and (
            same(x) in repeat or re.fullmatch(r"(?:trang|page)?\s*\d+\s*(?:[/|]\s*\d+)?", x, re.I)))]
        width = max((len(x) for x in lines), default=0)
        prev, mark = "", False
        for x in lines:
            if BARE.match(x):
                mark, prev = True, ""
                continue
            fresh = mark or bool(BULLET.match(x))
            mark = False
            # Nối khi dòng trên chưa hết câu và dòng này viết tiếp (chữ thường, hoặc dòng trên đã chạm lề phải)
            goes = prev and not re.search(r"[.!?:;…]$", prev) and ((x[0].islower() and len(prev) >= width * 0.5) or x[0] in ",)(–-" or prev[-1] in ",(–-"
                   or (width >= 50 and len(prev) >= width * 0.82))
            if out and not fresh and goes:
                out[-1] = f"{out[-1]} {x}"
            else:
                out.append(x)
            prev = x
    return "\n".join(out)


def parse(raw: bytes) -> dict[str, Any]:
    import logging

    import pypdf

    logging.disable(logging.CRITICAL)
    doc = pypdf.PdfReader(io.BytesIO(raw))
    if doc.is_encrypted and not doc.decrypt(""):
        return {"error": LOCKED}
    n = len(doc.pages)
    texts, blank, tables = [], 0, 0
    for page in doc.pages[:MAX_PAGES]:
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        size = len(re.sub(r"\s", "", t))
        if size < 300:
            # Ít chữ mà có ảnh là trang scan; ít chữ không có ảnh là trang trắng hoặc trang ngắn
            try:
                has_image = "/XObject" in (page.get("/Resources") or {})
            except Exception:
                has_image = True
            blank += has_image
        if size >= 25 and len(texts) < 80:
            try:
                rows = page.extract_text(extraction_mode="layout").splitlines()
                tables += sum(1 for r in rows if re.search(r"\S {3,}\S", re.sub(r"^\s*\S{1,3}\s+", "", r))) >= 4
            except Exception:
                pass
        texts.append(t)
    return {"pages": n, "blank": blank, "tables": tables, "text": join_lines(texts), "garbled": garbled("\n".join(texts))}


def _limit() -> None:
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (600_000_000, 600_000_000))
        resource.setrlimit(resource.RLIMIT_CPU, (READ_TIMEOUT, READ_TIMEOUT))
    except (ImportError, ValueError, OSError):
        pass


def extract(raw: bytes) -> dict[str, Any]:
    if len(raw) > MAX_BYTES:
        raise AuthError(413, "File PDF này lớn hơn 10 MB. Tách nhỏ hoặc nén file rồi tải lại.")
    if b"%PDF-" not in raw[:1024]:
        raise AuthError(400, BROKEN)
    with _slots:
        try:
            run = subprocess.run([sys.executable, "-I", __file__], input=raw, capture_output=True, timeout=READ_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise AuthError(400, "File PDF này quá nặng nên đọc không xong. Tách nhỏ file rồi tải lại.")
    try:
        got = json.loads(run.stdout.decode("utf-8"))
    except ValueError:
        got = {"error": BROKEN}
    if got.get("error"):
        raise AuthError(400, got["error"])
    return got


def hold(username: str, raw: bytes, pages: int) -> str:
    key = hashlib.sha256(username.encode() + b"\0" + raw).hexdigest()[:32]
    now = time.time()
    with _lock:
        for k in [k for k, v in _held.items() if now - v["at"] > KEEP_SECONDS]:
            del _held[k]
        _held.pop(key, None)
        while _held and sum(len(v["raw"]) for v in _held.values()) + len(raw) > KEEP_BYTES:
            del _held[next(iter(_held))]
        _held[key] = {"raw": raw, "at": now, "user": username, "pages": pages}
    return key


def held(username: str, key: Any) -> bytes:
    with _lock:
        v = _held.get(key) if isinstance(key, str) else None
        if not v or v["user"] != username or time.time() - v["at"] > KEEP_SECONDS:
            raise AuthError(410, "File không còn trên máy chủ. Chọn lại file (hoặc đọc lại link) rồi thử lại.")
        if v["pages"] > AI_PAGES:
            raise AuthError(422, f"File có {v['pages']} trang, AI chỉ đọc được tối đa {AI_PAGES} trang. Tách nhỏ file.")
        v["at"] = time.time()
        return v["raw"]


def read_pdf(raw: bytes, username: str) -> dict[str, Any]:
    """Trả phần chữ và lý do cần AI đọc (need): scan, font, table hoặc rỗng khi chữ đã đủ dùng."""
    got = extract(raw)
    need = "scan" if got["blank"] else "font" if got["garbled"] else "table" if got["tables"] else ""
    return {"kind": "pdf", "pages": got["pages"], "blank": got["blank"], "text": "" if got["garbled"] else got["text"][:400_000],
            "need": need, "file": hold(username, raw, got["pages"])}


if __name__ == "__main__":
    _limit()
    try:
        result = parse(sys.stdin.buffer.read())
    except ModuleNotFoundError:
        result = {"error": "Máy chủ chưa cài phần đọc PDF. Chạy: pip install -r requirements.txt"}
    except Exception:
        result = {"error": BROKEN}
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8", "replace"))
