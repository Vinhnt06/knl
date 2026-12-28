"""Dựng lệnh gửi AI ở máy chủ. Trình duyệt chỉ gửi tên việc và dữ liệu, không gửi được luật hay khuôn JSON.

Lệnh mặc định, khuôn JSON và quy tắc mặc định nằm ở demo/ai-shared.js (web cũng đọc file này).
Phần quản trị viên đã sửa lấy từ dữ liệu chung (cfg). Cách ghép phải khớp systemText() và promptFor()
ở demo/index.html, nơi vẫn dựng lại lệnh để quản trị viên xem trước.
"""

from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path
from typing import Any

SHARED_FILE = Path(__file__).resolve().parent.parent / "demo" / "ai-shared.js"
SHARED: dict[str, Any] = json.loads(SHARED_FILE.read_text(encoding="utf-8").split("window.KNL_AI =", 1)[1].strip().rstrip(";"))

LEVELS = ("Level 1", "Level 2", "Level 3")
TASKS = {*SHARED["AI_TASKS"], "term"}
# Dòng chỉ để liệt kê một danh sách mà danh sách đang trống thì bỏ cả dòng
LIST_VARS = ("{từ mơ hồ}", "{động từ cấp cao}", "{thuật ngữ}")


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _config(data: Any) -> dict[str, Any]:
    cfg = _dict(_dict(data).get("cfg"))
    rules = {**SHARED["DEFAULT_RULES"], **_dict(cfg.get("rules"))}
    return {
        **cfg,
        "rules": rules,
        "ask": cfg.get("ask") or SHARED["DEFAULT_ASK"],
        "dauChi": cfg.get("dauChi") or SHARED["DAU_CHI"],
    }


def _range(cfg: dict[str, Any], key: str) -> list[Any]:
    return sorted(_dict(cfg["rules"].get("size")).get(key) or SHARED["DEFAULT_SIZE"][key])


def _range_text(cfg: dict[str, Any], key: str) -> str:
    return "–".join(dict.fromkeys(str(x) for x in _range(cfg, key)))


def _groups(cfg: dict[str, Any]) -> dict[str, str]:
    """Các cấp bậc quản trị viên đặt; chưa đặt thì dùng bản mặc định."""
    saved = cfg.get("groups")
    out = {str(g.get("id")): str(g.get("name") or g.get("id")) for g in saved or [] if isinstance(g, dict) and g.get("id")}
    return out or dict(SHARED["GROUPS"])


def _bag(cfg: dict[str, Any], group: str) -> dict[str, Any]:
    """Bộ Level riêng của một cấp bậc: định nghĩa, động từ, động từ cấp cao, Dấu chỉ."""
    rules = cfg["rules"]
    if group == "ql":
        return rules
    if group == "nv":
        return {**SHARED["DEFAULT_NV"], **_dict(rules.get("nv"))}
    own = _dict(_dict(rules.get("by")).get(group))
    return {**(SHARED["DEFAULT_LD"] if group == "ld" else rules), **own}


def _saved_levels(cfg: dict[str, Any], group: str) -> dict[str, Any]:
    """Định nghĩa level quản trị viên đã tự viết; bản mặc định cũ lưu sẵn thì coi như chưa sửa."""
    rules = cfg["rules"]
    raw = rules if group == "ql" else _dict(rules.get("nv")) if group == "nv" else _dict(_dict(rules.get("by")).get(group))
    saved = _dict(raw.get("scope"))
    if group == "nv" and saved and all(saved.get(l) == SHARED["OLD_SCOPE_NV"][l] for l in LEVELS):
        return {}
    return saved


def _desc(text: Any) -> str:
    return ":".join(str(text or "").split(":")[1:]).strip()


def _variables(cfg: dict[str, Any], group: str) -> dict[str, str]:
    rules, ask = cfg["rules"], cfg["ask"]
    own = _bag(cfg, group)
    base = {"nv": SHARED["SCOPE_NV"], "ld": SHARED["DEFAULT_LD"]["scope"]}.get(group, SHARED["SCOPE"])
    base_sign = SHARED["DEFAULT_LD"]["dauChi"] if group == "ld" else SHARED["DAU_CHI"]
    dau_chi = cfg["dauChi"] if group == "ql" else own.get("dauChi") or (base_sign if group == "ld" else cfg["dauChi"])
    saved = _saved_levels(cfg, group)

    levels = []
    for l in LEVELS:
        written = str(saved.get(l) or "").strip()
        scope = written or base[l]
        sign = dau_chi.get(l, "")
        # Định nghĩa đã viết riêng mà mô tả Dấu chỉ vẫn mặc định: chỉ gửi tên cấp, tránh hai mô tả trái nhau
        if written and scope != base[l] and _desc(sign) == _desc(base_sign[l]):
            sign = str(sign).split(":")[0].strip() or l
        levels.append(f"- {l} ({sign}): {scope} Động từ nên dùng: {', '.join(own['verbs'][l])}.")

    def question(kind: str, level: str) -> str:
        return ask["q"][kind][level]["text"].strip() or SHARED["DEFAULT_ASK"]["q"][kind][level]["text"]

    questions = [question(k, l) for k in ("cm", "core") for l in LEVELS if ask["q"][k][l]["on"]]
    line = ask["q"]["line"]
    if line["on"]:
        questions.append(line["text"].strip() or SHARED["DEFAULT_ASK"]["q"]["line"]["text"])

    cols = cfg.get("cols") or []
    head = [(str(cols[i] or "") if i < len(cols) else "").strip() or name for i, name in enumerate(SHARED["HEAD"])]
    terms = [g for g in cfg.get("glossary") or [] if str(g.get("meaning") or "").strip()]
    return {
        "{tên cột}": " | ".join(head),
        "{nhóm cấp bậc}": _groups(cfg)[group],
        "{3 level}": "\n".join(levels),
        "{từ mơ hồ}": ", ".join(rules["vague"]),
        "{động từ cấp cao}": ", ".join(own["high"]),
        "{mở đầu định nghĩa}": str(rules["defPrefix"]),
        "{số từ}": f"{rules['min']}–{rules['max']}",
        "{kết thúc bằng dấu chấm}": "" if rules.get("period") is False else ", kết thúc bằng dấu chấm",
        "{mức giống nhau}": f"{math.floor(rules['adj'] * 100 + 0.5)}%",
        "{thuật ngữ}": "; ".join(f"{g['term']} = {g['meaning']}" for g in terms),
        "{số câu hỏi}": str(ask["max"]),
        "{câu hỏi mẫu}": " ".join(f"“{q}”" for q in questions),
        "{số Cốt lõi}": _range_text(cfg, "core"),
        "{số Chuyên môn}": _range_text(cfg, "cm"),
        "{số nền tảng}": _range_text(cfg, "plat"),
        "{số từ tên}": _range_text(cfg, "name"),
        "{số gen thêm}": _range_text(cfg, "more"),
    }


def _text(cfg: dict[str, Any], key: str) -> str:
    """Bản quản trị viên đã sửa ở Lệnh gửi AI, không có thì bản mặc định."""
    saved = _dict(cfg.get("prompts")).get(key)
    if isinstance(saved, str) and saved.strip():
        return saved
    fixed = {"general": "GENERAL_TEXT", "term": "TERM_TEXT", "background": "BACKGROUND_TEXT"}
    return SHARED[fixed[key]] if key in fixed else SHARED["AI_TASKS"][key]["task"]


def _fill(text: str, variables: dict[str, str]) -> str:
    kept = [l for l in text.split("\n") if not any(v in l and not variables[v] for v in LIST_VARS)]
    return re.sub(r"\{[^{}\n]+\}", lambda m: variables.get(m.group(0), m.group(0)), "\n".join(kept))


def build(task: str, user_input: Any, data: Any = None) -> tuple[str, dict[str, Any]]:
    """Trả (lệnh hệ thống, khuôn JSON) cho một việc. `task` phải nằm trong TASKS."""
    cfg = _config(data)
    if task == "term":
        return _text(cfg, "term"), copy.deepcopy(SHARED["TERM_SCHEMA"])

    inp = _dict(user_input)
    wanted = str(inp.get("levelGroup") or "")
    variables = _variables(cfg, wanted if wanted in _groups(cfg) else "ql")
    system = _fill(_text(cfg, task), variables)
    if task not in SHARED["READ_TASKS"]:
        system = f"{_fill(_text(cfg, 'general'), variables)}\n\nVIỆC CẦN LÀM: {system}"
        if task in SHARED["BG_TASKS"]:
            system += f"\n\nTÀI LIỆU NỀN: {_fill(_text(cfg, 'background'), variables)}"

    raw = json.dumps(SHARED["AI_TASKS"][task]["schema"], ensure_ascii=False)
    raw = raw.replace('"{max}"', str(cfg["ask"]["max"])).replace('"{more}"', str(_range(cfg, "more")[0]))
    schema = json.loads(raw)
    part = inp.get("partKey")
    if task == "regen" and isinstance(part, str) and part in SHARED["REGEN_REQ"]:
        schema["required"] = SHARED["REGEN_REQ"][part]
    return system, schema
