"""Dữ liệu chung tách theo từng tài liệu, từng khung: chỉ ghi và chỉ gửi phần vừa đổi.

Trong bộ nhớ: {"version", "data", "rev"}. "data" giữ đúng dạng trình duyệt dùng; "rev" nhớ mỗi phần đổi
lần cuối ở phiên bản nào và nặng bao nhiêu byte. Dữ liệu trong bộ nhớ không được sửa tại chỗ.

Trong Supabase (bảng knl_store), mỗi phần là một dòng:
  state/doc/<id>, state/frame/<id>, state/part/<tên>   nội dung
  state/meta                                           phiên bản, thứ tự, rev
Các dòng đổi và state/meta được ghi trong cùng một lệnh nên hoặc vào hết, hoặc không vào gì.
Dòng "state" kiểu cũ (gộp một cục) được giữ nguyên làm bản sao lưu lúc chuyển đổi.
"""

from __future__ import annotations

import json
import re
import sys
import time
from typing import Any, Callable, Iterator
from urllib.parse import quote

KINDS = ("docs", "frames")
ROW = {"docs": "state/doc/", "frames": "state/frame/"}
PART = "state/part/"
META = "state/meta"
PAGE = 200               # số dòng mỗi lần đọc
BATCH_BYTES = 4_000_000  # cỡ mỗi lần ghi khi chuyển đổi
PART_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,39}$")

Request = Callable[..., Any]


class BadState(Exception):
    """Dữ liệu gửi lên hoặc đọc về không dùng được."""


def size_of(value: Any) -> int:
    return len(json.dumps(value, ensure_ascii=False).encode("utf-8", errors="replace"))


def _list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def by_id(records: Any) -> dict[str, Any]:
    return {r["id"]: r for r in _list(records) if isinstance(r, dict) and isinstance(r.get("id"), str)}


def total_bytes(state: dict[str, Any]) -> int:
    rev = state.get("rev") or {}
    return sum(x[1] for k in (*KINDS, "parts") for x in (rev.get(k) or {}).values())


def fix_ids(data: dict[str, Any]) -> dict[str, Any]:
    """Dữ liệu cũ thiếu mã hoặc trùng mã: cấp mã mới cho bản sau, không bỏ bản nào."""
    out = dict(data)
    for kind in KINDS:
        seen: set[str] = set()
        records = []
        for i, r in enumerate(r for r in data.get(kind) or [] if isinstance(r, dict)):
            rid = r.get("id")
            if not isinstance(rid, str) or not rid or len(rid) > 80 or rid in seen:
                base = str(rid or "cu")[:60]
                rid = f"{base}-{i}"
                while rid in seen:
                    rid += "x"
                r = dict(r, id=rid)
            seen.add(rid)
            records.append(r)
        out[kind] = records
    return out


def advance(cur: dict[str, Any], data: dict[str, Any], hidden: Callable[[Any], set[Any]]) -> tuple[dict[str, Any], list[str], list[str]]:
    """Bản mới từ bản đang có. Trả thêm khóa dòng cần ghi và khóa dòng cần xóa."""
    version = cur["version"] + 1
    old_data, old_rev = cur.get("data") or {}, cur.get("rev") or {}
    rev: dict[str, Any] = {"parts": {}}
    out: dict[str, Any] = {}
    write: list[str] = []
    drop: list[str] = []
    for kind in KINDS:
        had, had_rev = by_id(old_data.get(kind)), old_rev.get(kind) or {}
        records, revs = [], {}
        for r in data.get(kind) or []:
            rid = r.get("id") if isinstance(r, dict) else None
            if not isinstance(rid, str) or not 0 < len(rid) <= 80:
                raise BadState("Dữ liệu không hợp lệ.")
            if rid in revs:
                continue
            old = had.get(rid)
            if old is not None and rid in had_rev and (old is r or old == r):
                records.append(old)
                revs[rid] = had_rev[rid]
            else:
                records.append(r)
                revs[rid] = [version, size_of(r)]
                write.append(ROW[kind] + rid)
        drop += [ROW[kind] + rid for rid in had if rid not in revs]
        out[kind], rev[kind] = records, revs
    for name, value in data.items():
        if name in KINDS or not PART_RE.match(str(name)):
            continue
        had_part = (old_rev.get("parts") or {}).get(name)
        if had_part and name in old_data and (old_data[name] is value or old_data[name] == value):
            out[name], rev["parts"][name] = old_data[name], had_part
        else:
            out[name], rev["parts"][name] = value, [version, size_of(value)]
            write.append(PART + name)
    drop += [PART + n for n in (old_rev.get("parts") or {}) if n not in rev["parts"]]
    # Tài liệu ẩn thay đổi thì phần che tên trong khung của người khác cũng đổi: lần sau gửi lại cả
    same_hidden = bool(old_rev) and hidden(old_data) == hidden(out)
    rev["hide"] = old_rev.get("hide", version) if same_hidden else version
    return {"version": version, "data": out, "rev": rev}, write, drop


def with_rev(state: dict[str, Any], hidden: Callable[[Any], set[Any]]) -> dict[str, Any]:
    """Bản kiểu cũ chưa có rev: coi như mọi phần đổi ở đúng phiên bản hiện tại."""
    if not isinstance(state.get("data"), dict):
        return {"version": int(state.get("version") or 0), "data": None, "rev": None}
    if isinstance(state.get("rev"), dict):
        return state
    start = {"version": int(state.get("version") or 0) - 1, "data": None, "rev": None}
    return advance(start, fix_ids(state["data"]), hidden)[0]


# ------------------------------------------------------------- gửi phần đã đổi
def delta(state: dict[str, Any], view: dict[str, Any], since: int, is_admin: bool) -> dict[str, Any]:
    """`view` là bản đã lọc theo quyền của người xem; chỉ lấy ra phần đổi sau phiên bản `since`."""
    version, rev = state["version"], state.get("rev")
    if since == version:
        return {"version": version, "same": True}
    data = view.get("data")
    if not rev or not isinstance(data, dict) or not 0 < since < version or (not is_admin and since < rev["hide"]):
        return view
    out = {k: v for k, v in view.items() if k != "data"}
    out["since"] = since
    out["order"] = {k: [r["id"] for r in data.get(k) or []] for k in KINDS}
    out["changes"] = {k: [r for r in data.get(k) or [] if rev[k][r["id"]][0] > since] for k in KINDS}
    out["parts"] = {k: v for k, v in data.items() if k not in KINDS and rev["parts"][k][0] > since}
    return out


def encode(payload: dict[str, Any]) -> Iterator[bytes]:
    """JSON của gói gửi đi, cắt theo từng tài liệu, từng khung để không dựng cả bộ trong bộ nhớ."""
    def text(value: Any, depth: int) -> Iterator[str]:
        if depth and isinstance(value, dict):
            for i, (k, v) in enumerate(value.items()):
                yield ("," if i else "{") + json.dumps(str(k), ensure_ascii=False) + ":"
                yield from text(v, depth - 1)
            yield "}" if value else "{}"
        elif depth and isinstance(value, list):
            for i, v in enumerate(value):
                yield ("," if i else "[") + json.dumps(v, ensure_ascii=False)
            yield "]" if value else "[]"
        else:
            yield json.dumps(value, ensure_ascii=False)

    buf: list[str] = []
    n = 0
    for part in text(payload, 3):
        buf.append(part)
        n += len(part)
        if n > 200_000:
            yield "".join(buf).encode("utf-8")
            buf, n = [], 0
    yield "".join(buf).encode("utf-8")


def apply_patch(state: dict[str, Any], view: dict[str, Any], patch: Any) -> dict[str, Any]:
    """Dựng lại đúng bộ dữ liệu mà trình duyệt đang có, từ phần vừa đổi nó gửi lên.
    Kết quả vẫn phải qua các bước kiểm tra quyền như khi gửi cả bộ."""
    if not isinstance(patch, dict):
        raise BadState("Dữ liệu không hợp lệ.")
    raw, seen = state.get("data") or {}, view.get("data") or {}
    out = {k: v for k, v in raw.items() if k not in KINDS}
    parts = patch.get("parts")
    if isinstance(parts, dict):
        out.update({k: v for k, v in parts.items() if k not in KINDS})
    for kind in KINDS:
        p = patch.get(kind)
        p = p if isinstance(p, dict) else {}
        gone = {x for x in _list(p.get("del")) if isinstance(x, str)}
        have = by_id(raw.get(kind))
        records = {rid: have[rid] for rid in by_id(seen.get(kind)) if rid not in gone}
        for r in _list(p.get("set")):
            if not isinstance(r, dict) or not isinstance(r.get("id"), str):
                raise BadState("Dữ liệu không hợp lệ.")
            records[r["id"]] = r
        order = [x for x in _list(p.get("order")) if isinstance(x, str) and x in records]
        out[kind] = [records[x] for x in dict.fromkeys([*order, *records])]
    return out


def rewritten(sent: dict[str, Any], state: dict[str, Any], view: dict[str, Any]) -> bool:
    """Máy chủ có chỉnh lại phần vừa nhận không (ví dụ ghi tên người tạo). Có thì trình duyệt cần tải lại."""
    data = view.get("data") or {}
    for kind in KINDS:
        now = by_id(data.get(kind))
        p = sent.get(kind)
        p = p if isinstance(p, dict) else {}
        if any(now.get(rid) != r for rid, r in by_id(p.get("set")).items()):
            return True
        if any(x in now for x in _list(p.get("del")) if isinstance(x, str)):
            return True
    parts = sent.get("parts")
    return isinstance(parts, dict) and any(data.get(k) != v for k, v in parts.items())


# --------------------------------------------------------------------- Supabase
def _row(key: str, value: Any) -> dict[str, Any]:
    return {"key": key, "value": value, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def _meta(state: dict[str, Any]) -> dict[str, Any]:
    data = state["data"]
    return {"version": state["version"], "rev": state["rev"], "order": {k: [r["id"] for r in data[k]] for k in KINDS}}


def _value(state: dict[str, Any], key: str, index: dict[str, dict[str, Any]]) -> Any:
    for kind in KINDS:
        if key.startswith(ROW[kind]):
            return index[kind][key[len(ROW[kind]):]]
    return state["data"][key[len(PART):]]


def _upsert(req: Request, rows: list[dict[str, Any]]) -> None:
    req("POST", "?on_conflict=key", rows, prefer="resolution=merge-duplicates,return=minimal", timeout=60)


def remote_version(req: Request) -> int | None:
    rows = req("GET", f"?key=eq.{quote(META, safe='')}&select=version:value->version")
    return int(rows[0]["version"]) if rows else None


def _pages(req: Request) -> Iterator[list[dict[str, Any]]]:
    last = ""
    while True:
        after = f"&key=gt.{quote(last, safe='')}" if last else ""
        rows = req("GET", f"?key=like.{quote('state/*', safe='*')}{after}&select=key,value&order=key.asc&limit={PAGE}", timeout=60)
        if not rows:
            return
        last = rows[-1]["key"]
        yield rows


def _assemble(rows: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any] | None:
    """Ghép các dòng lại; thiếu dòng nào thì trả None (không âm thầm bỏ dữ liệu)."""
    try:
        data = {k: [rows[ROW[k] + rid] for rid in meta["order"][k]] for k in KINDS}
        data.update({n: rows[PART + n] for n in meta["rev"]["parts"]})
    except KeyError:
        return None
    return {"version": int(meta["version"]), "data": data, "rev": meta["rev"]}


def load(req: Request) -> dict[str, Any] | None:
    """Đọc cả bộ. Chưa chuyển sang kiểu tách dòng thì trả None."""
    for _ in range(4):
        rows = {r["key"]: r["value"] for page in _pages(req) for r in page}
        meta = rows.get(META)
        if not meta:
            if remote_version(req) is None:
                return None
            continue
        state = _assemble(rows, meta)
        # Có máy khác ghi xen vào lúc đang đọc thì đọc lại
        if state is not None and remote_version(req) == state["version"]:
            return state
        time.sleep(0.3)
    raise BadState("Chưa đọc đủ dữ liệu từ cơ sở dữ liệu. Thử lại sau ít phút.")


def save(req: Request, state: dict[str, Any], write: list[str], drop: list[str]) -> None:
    index = {k: by_id(state["data"][k]) for k in KINDS}
    _upsert(req, [*(_row(k, _value(state, k, index)) for k in write), _row(META, _meta(state))])
    # Xóa sau khi state/meta đã bỏ các mã này: lỡ xóa hỏng thì chỉ thừa dòng, không sai dữ liệu
    for i in range(0, len(drop), 50):
        names = ",".join('"' + k.replace("\\", "\\\\").replace('"', '\\"') + '"' for k in drop[i:i + 50])
        try:
            req("DELETE", f"?key=in.({quote(names, safe=',')})")
        except Exception as exc:  # noqa: BLE001
            print(f"KNL: chưa dọn được {len(drop)} dòng đã bỏ: {exc}", file=sys.stderr)
            return


def migrate(req: Request, old: dict[str, Any], hidden: Callable[[Any], set[Any]]) -> dict[str, Any]:
    """Tách dòng "state" kiểu cũ. Ghi từng phần, đọc lại đối chiếu, khớp hết mới ghi state/meta.
    Dòng "state" không bị động tới."""
    state = with_rev({"version": old.get("version"), "data": old.get("data")}, hidden)
    if state["data"] is None:
        return state
    index = {k: by_id(state["data"][k]) for k in KINDS}
    keys = [ROW[k] + rid for k in KINDS for rid in index[k]] + [PART + n for n in state["rev"]["parts"]]
    batch: list[dict[str, Any]] = []
    weight = 0
    for key in keys:
        value = _value(state, key, index)
        batch.append(_row(key, value))
        weight += size_of(value)
        if weight > BATCH_BYTES or len(batch) >= PAGE:
            _upsert(req, batch)
            batch, weight = [], 0
    if batch:
        _upsert(req, batch)
    # Đối chiếu từng trang để không giữ hai bản trong bộ nhớ
    left = set(keys)
    for page in _pages(req):
        for r in page:
            if r["key"] in left:
                if r["value"] != _value(state, r["key"], index):
                    raise BadState("Dữ liệu sau khi tách không khớp bản gốc.")
                left.discard(r["key"])
    if left:
        raise BadState("Dữ liệu sau khi tách bị thiếu dòng.")
    if remote_version(req) is not None:        # máy khác vừa tách xong trước
        done = load(req)
        if done is None:
            raise BadState("Chưa đọc được dữ liệu vừa tách.")
        return done
    _upsert(req, [_row(META, _meta(state))])
    if remote_version(req) != state["version"]:
        raise BadState("Chưa ghi được mục lục dữ liệu.")
    print(f"KNL: đã tách dữ liệu thành {len(keys)} dòng. Dòng \"state\" cũ giữ nguyên làm bản sao lưu.", file=sys.stderr)
    return state
