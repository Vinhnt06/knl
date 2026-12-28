#!/usr/bin/env python3
"""Local proxy server for KNL demo.

Serves the static workspace on http://127.0.0.1:PORT and proxies AI requests
from demo/index.html to Google Gemini (primary) with automatic fallback across
free text-generation providers (Groq, OpenRouter, Cerebras, optional Ollama).

Standard library only, except reading PDF files (scripts/knl_pdf.py needs pypdf, see requirements.txt).
"""

from __future__ import annotations

import base64
import json
import os
import random
import re
import socket
import sys
import threading
import time
import secrets
import urllib.error
import urllib.parse
import urllib.request
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knl_auth as auth  # noqa: E402
import knl_link  # noqa: E402
import knl_pdf  # noqa: E402
import knl_prompt  # noqa: E402
import knl_state  # noqa: E402
from knl_auth import AuthError  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
MAX_BODY_BYTES = 512 * 1024
# Việc được máy chủ tự kèm tài liệu nền (người dùng không thấy, không gửi lên)
BACKGROUND_TASKS = {"draft", "regen", "more"}
# Ít nhất bao nhiêu ý thật của người dùng thì AI mới được soạn (khi quản trị viên chưa đổi)
REAL_NEED = 3

DEFAULT_MODELS = {
    "gemini": [
        # Hai bản lite trả lời trong vài giây; hai bản sau chậm và hay quá tải (đo 2026-12-25)
        "gemini-3.5-flash-lite",
        "gemini-flash-lite-latest",
        "gemini-3.8-flash",
        "gemini-flash-latest",
    ],
    "groq": ["llama-3.3-70b-versatile", "qwen/qwen3-32b"],
    "openrouter": [
        "openrouter/free",
        "meta-llama/llama-3.3-70b-instruct:free",
        "google/gemma-3-27b-it:free",
    ],
    "cerebras": ["llama-3.3-70b"],
    "mistral": ["mistral-small-latest", "open-mistral-nemo"],
    "nvidia": ["meta/llama-3.3-70b-instruct"],
    "sambanova": ["Meta-Llama-3.3-70B-Instruct"],
    "ollama": [],
}

# Các nhà cung cấp dùng chuẩn OpenAI: id -> (địa chỉ, tên biến khóa API, tên biến danh sách model)
OPENAI_COMPAT = {
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "GROQ_MODELS"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY", "OPENROUTER_MODELS"),
    "cerebras": ("https://api.cerebras.ai/v1/chat/completions", "CEREBRAS_API_KEY", "CEREBRAS_MODELS"),
    "mistral": ("https://api.mistral.ai/v1/chat/completions", "MISTRAL_API_KEY", "MISTRAL_MODELS"),
    "nvidia": ("https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "NVIDIA_MODELS"),
    "sambanova": ("https://api.sambanova.ai/v1/chat/completions", "SAMBANOVA_API_KEY", "SAMBANOVA_MODELS"),
}

# Model/nhà cung cấp vừa lỗi (hết lượt, sai khóa...) được bỏ qua một lúc để khỏi chờ lại
_COOLDOWN: dict[tuple[str, str | None], float] = {}

PROVIDER_LABELS = {
    "gemini": "Google Gemini",
    "groq": "Groq",
    "openrouter": "OpenRouter",
    "cerebras": "Cerebras",
    "mistral": "Mistral",
    "nvidia": "NVIDIA NIM",
    "sambanova": "SambaNova",
    "ollama": "Ollama (Local)",
}

DEFAULT_ORDER = ["gemini", "groq", "openrouter", "cerebras", "mistral", "nvidia", "sambanova", "ollama"]

GEMINI_SCHEMA_KEYS = {
    "type",
    "properties",
    "required",
    "items",
    "enum",
    "minItems",
    "maxItems",
    "description",
    "nullable",
}


DAY_QUOTA = "Hết lượt trong ngày"


class ProviderError(Exception):
    """Represents a recoverable failure from an upstream AI provider."""

    def __init__(self, status: int, reason: str) -> None:
        super().__init__(reason)
        self.status = status
        self.reason = reason


def load_dotenv(env_path: Path | None = None) -> None:
    """Load key=value pairs from .env without overriding existing environment vars."""
    path = env_path or (ROOT_DIR / ".env")
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


def _split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def provider_models(provider_id: str) -> list[str]:
    """Return configured model list for a provider, if its credentials/config exist."""
    if provider_id == "gemini":
        if not os.environ.get("GEMINI_API_KEY", "").strip():
            return []
        return _split_csv(os.environ.get("GEMINI_MODELS")) or list(DEFAULT_MODELS["gemini"])

    if provider_id in OPENAI_COMPAT:
        _, key_env, models_env = OPENAI_COMPAT[provider_id]
        if not os.environ.get(key_env, "").strip():
            return []
        return _split_csv(os.environ.get(models_env)) or list(DEFAULT_MODELS[provider_id])

    if provider_id == "ollama":
        return _split_csv(os.environ.get("OLLAMA_MODEL"))

    return []


def provider_order() -> list[str]:
    """Return configured provider fallback order."""
    configured = _split_csv(os.environ.get("AI_PROVIDER_ORDER"))
    valid = [p.lower() for p in configured if p.lower() in PROVIDER_LABELS]
    if not valid:
        return list(DEFAULT_ORDER)
    # Nhà cung cấp mới thêm mà .env chưa nhắc tới thì xếp cuối
    return valid + [p for p in DEFAULT_ORDER if p not in valid]


def configured_providers() -> list[dict[str, Any]]:
    """Return metadata for all configured providers (never includes secrets)."""
    out = []
    for pid in provider_order():
        models = provider_models(pid)
        if models:
            out.append(
                {
                    "id": pid,
                    "label": PROVIDER_LABELS[pid],
                    "models": models,
                }
            )
    return out


def build_chain(
    preferred_provider: str = "auto", strict: bool = False
) -> list[tuple[str, str]]:
    """Build ordered (provider_id, model) fallback chain."""
    order = provider_order()
    pref = (preferred_provider or "auto").strip().lower()

    if pref and pref != "auto" and pref in PROVIDER_LABELS:
        ordered_providers = [pref] if strict else [pref] + [p for p in order if p != pref]
    else:
        ordered_providers = order

    chain: list[tuple[str, str]] = []
    for pid in ordered_providers:
        for model in provider_models(pid):
            chain.append((pid, model))
    return chain


def sanitize_gemini_schema(schema: Any) -> Any:
    """Keep only JSON Schema fields supported by Gemini responseSchema."""
    if not isinstance(schema, dict):
        return schema

    cleaned: dict[str, Any] = {}
    for key, val in schema.items():
        if key not in GEMINI_SCHEMA_KEYS:
            continue
        if key == "properties" and isinstance(val, dict):
            cleaned[key] = {k: sanitize_gemini_schema(v) for k, v in val.items()}
        elif key == "items" and isinstance(val, dict):
            cleaned[key] = sanitize_gemini_schema(val)
        elif key in {"minItems", "maxItems"}:
            try:
                cleaned[key] = int(val)
            except (TypeError, ValueError):
                continue
        else:
            cleaned[key] = val
    return cleaned


def extract_json(text: str) -> dict[str, Any]:
    """Extract and parse a JSON object from model text output."""
    if not isinstance(text, str):
        raise ValueError("Model response is not text")

    cleaned = text.strip()
    fence = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```$", cleaned, flags=re.IGNORECASE)
    if fence:
        cleaned = fence.group(1).strip()

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    if start != -1:
        decoder = json.JSONDecoder()
        try:
            parsed, _ = decoder.raw_decode(cleaned[start:])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    raise ValueError("Response does not contain a valid JSON object")


def post_process_result(
    task: str, data: dict[str, Any], schema: dict[str, Any] | None
) -> dict[str, Any]:
    """Apply lightweight server-side guardrails (question deduplication & max cap)."""
    if task == "analyze" and isinstance(data.get("questions"), list):
        max_items = None
        if isinstance(schema, dict):
            q_schema = (schema.get("properties") or {}).get("questions") or {}
            raw_max = q_schema.get("maxItems")
            if raw_max is not None:
                try:
                    max_items = int(raw_max)
                except (TypeError, ValueError):
                    max_items = None

        seen: set[str] = set()
        deduped = []
        for item in data["questions"]:
            if not isinstance(item, dict):
                continue
            q_text = str(item.get("question", "")).strip()
            norm = re.sub(r"\s+", " ", q_text.lower())
            if not norm or norm in seen:
                continue
            seen.add(norm)
            deduped.append(item)
        if max_items is not None and max_items >= 0:
            deduped = deduped[:max_items]
        data["questions"] = deduped
    return data


def _http_post_json(
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int = 45,
) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        detail = err_body[:240].replace("\n", " ").strip()
        try:
            parsed = json.loads(err_body)
            msg = (parsed.get("error") or {}).get("message")
            if msg:
                detail = str(msg)[:240]
            if exc.code == 429 and "PerDay" in err_body:
                detail = f"{DAY_QUOTA}: {detail}"
        except Exception:
            pass
        raise ProviderError(exc.code, detail or f"HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise ProviderError(503, f"Connection error: {exc.reason}") from exc
    except (TimeoutError, socket.timeout) as exc:
        raise ProviderError(504, "Request timed out") from exc
    except json.JSONDecodeError as exc:
        raise ProviderError(502, "Upstream returned invalid JSON envelope") from exc


def _schema_instruction(system_text: str, schema: dict[str, Any] | None) -> str:
    if not schema:
        return system_text
    schema_json = json.dumps(schema, ensure_ascii=False, indent=2)
    return (
        f"{system_text}\n\n"
        "TRẢ VỀ DUY NHẤT MỘT OBJECT JSON HỢP LỆ (không markdown, không giải thích) "
        f"theo đúng JSON Schema sau:\n{schema_json}"
    )


# Nhiệt độ lấy mẫu theo việc: soạn khung giữ thấp để ổn định, gen lại phải đủ cao để ra bản khác
_TASK_TEMP = {"regen": 0.95, "frameedit": 0.6, "more": 0.7, "term": 0.2, "brief": 0.2, "scan": 0.2, "link": 0.1, "verbs": 0.2, "check": 0.1, "pdf": 0.0}
_CTX = threading.local()


def current_temperature() -> float:
    return getattr(_CTX, "temperature", 0.3)


def _call_gemini(
    model: str,
    system_text: str,
    user_payload: str,
    schema: dict[str, Any] | None,
    timeout: int,
) -> dict[str, Any]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    gen_cfg: dict[str, Any] = {
        "temperature": current_temperature(),
        "responseMimeType": "application/json",
    }
    if schema:
        gen_cfg["responseSchema"] = sanitize_gemini_schema(schema)

    pdf = getattr(_CTX, "pdf", None)
    pdf_part = [{"inlineData": {"mimeType": "application/pdf", "data": base64.b64encode(pdf).decode("ascii")}}] if pdf else []
    if pdf:
        timeout = max(timeout, 150)  # đọc cả file lâu hơn một câu hỏi thường
    payload = {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": [{"role": "user", "parts": [*pdf_part, {"text": user_payload}]}],
        "generationConfig": gen_cfg,
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    res = _http_post_json(url, headers, payload, timeout=timeout)
    candidates = res.get("candidates") or []
    if not candidates:
        raise ProviderError(502, "Gemini returned no candidates")
    parts = ((candidates[0].get("content") or {}).get("parts")) or []
    text = "".join(str(p.get("text", "")) for p in parts)
    try:
        return extract_json(text)
    except ValueError as exc:
        raise ProviderError(502, str(exc)) from exc


def _call_openai_compat(
    url: str,
    api_key: str,
    model: str,
    system_text: str,
    user_payload: str,
    schema: dict[str, Any] | None,
    timeout: int,
    extra_headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    if extra_headers:
        headers.update(extra_headers)

    sys_prompt = _schema_instruction(system_text, schema)
    payload: dict[str, Any] = {
        "model": model,
        "temperature": current_temperature(),
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_payload},
        ],
    }

    try:
        res = _http_post_json(url, headers, payload, timeout=timeout)
    except ProviderError as exc:
        # Some free OpenRouter endpoints reject response_format; retry once without it.
        if exc.status == 400 and "response_format" in exc.reason.lower():
            payload.pop("response_format", None)
            res = _http_post_json(url, headers, payload, timeout=timeout)
        else:
            raise

    choices = res.get("choices") or []
    if not choices:
        raise ProviderError(502, "Provider returned no choices")
    content = (choices[0].get("message") or {}).get("content") or ""
    try:
        return extract_json(content)
    except ValueError as exc:
        raise ProviderError(502, str(exc)) from exc


def _call_ollama(
    model: str,
    system_text: str,
    user_payload: str,
    schema: dict[str, Any] | None,
    timeout: int,
) -> dict[str, Any]:
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    url = f"{base_url}/api/chat"
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system", "content": _schema_instruction(system_text, schema)},
            {"role": "user", "content": user_payload},
        ],
        "options": {"temperature": current_temperature()},
    }
    res = _http_post_json(url, {"Content-Type": "application/json"}, payload, timeout=timeout)
    content = (res.get("message") or {}).get("content") or ""
    try:
        return extract_json(content)
    except ValueError as exc:
        raise ProviderError(502, str(exc)) from exc


def call_provider(
    provider_id: str,
    model: str,
    system_text: str,
    user_payload: str,
    schema: dict[str, Any] | None,
    timeout: int = 45,
) -> dict[str, Any]:
    """Dispatch a single model invocation to the matching upstream API."""
    if provider_id == "gemini":
        return _call_gemini(model, system_text, user_payload, schema, timeout)
    if provider_id in OPENAI_COMPAT:
        url, key_env, _ = OPENAI_COMPAT[provider_id]
        extra = {"HTTP-Referer": "http://localhost", "X-Title": "KNL"} if provider_id == "openrouter" else None
        return _call_openai_compat(
            url,
            os.environ.get(key_env, "").strip(),
            model,
            system_text,
            user_payload,
            schema,
            timeout,
            extra_headers=extra,
        )
    if provider_id == "ollama":
        return _call_ollama(model, system_text, user_payload, schema, timeout)
    raise ProviderError(400, f"Unknown provider: {provider_id}")


def log_ai_sources(task: str, user_input: Any, username: str) -> None:
    """In ra nguồn nào thật sự được gửi cho AI (tên, số ý, số ký tự) để đối chiếu khi kết quả lạ."""
    try:
        if not isinstance(user_input, dict):
            return
        parts = []
        for src in user_input.get("companyContext") or []:
            parts.append(f"nền:{src.get('id')}({len(src.get('lines') or [])} ý)")
        for key in ("sources", "referenceFrameworks"):
            for src in user_input.get(key) or []:
                items = src.get("lines") or src.get("competencies") or []
                chars = len(json.dumps(items, ensure_ascii=False))
                parts.append(f"{key[:3]}:{str(src.get('name', '?'))[:40]}({len(items)} mục, {chars} ký tự)")
        print(f"[AI] {task} bởi {username}: " + ("; ".join(parts) or "không có nguồn"), flush=True)
    except Exception:  # noqa: BLE001 - log không được làm hỏng việc gọi AI
        pass


def attach_background(task: str, user_input: Any, data: Any) -> tuple[Any, list[str]]:
    """Kèm tài liệu Mặc định vào dữ liệu gửi AI. Phần companyContext do trình duyệt gửi lên (nếu có) luôn bị bỏ."""
    if not isinstance(user_input, dict):
        return user_input, []
    out = {k: v for k, v in user_input.items() if k != "companyContext"}
    if task not in BACKGROUND_TASKS:
        return out, []
    out.pop("fromCompanyContext", None)
    found = auth.background_for(data)
    if found:
        out["companyContext"] = found
        if task in ("draft", "more") and nothing_chosen(out):
            out["fromCompanyContext"] = True
    return out, [x["id"] for x in found]


FROM_COMPANY_TEXT = (
    "TRƯỜNG HỢP NÀY (thay cho các câu ở trên nói companyContext không phải là nguồn hoặc chỉ bổ sung): "
    "người dùng không chọn tài liệu nào, companyContext là nguồn. Soạn cho đúng vị trí và loại khung, đủ số năng lực yêu cầu, "
    "không trả rỗng, không giới hạn số năng lực rút từ companyContext. Năng lực rút từ định hướng công ty ghi basis “company” "
    "và companyRef là id tài liệu; năng lực vị trí bắt buộc phải có mà định hướng không nói thì ghi basis “platform”. "
    "from để rỗng, why nói ngắn gọn vì sao cần. Không nhắc tên tài liệu, tên người, số liệu trong companyContext."
)


def nothing_chosen(inp: dict[str, Any]) -> bool:
    """Người dùng không chọn tài liệu, không trả lời câu nào: khi đó tài liệu Mặc định là nguồn."""
    return not any(inp.get(k) for k in ("sources", "referenceFrameworks", "answers"))


def _texts(items: Any, *keys: str) -> set[str]:
    """Các câu khác nhau, bỏ hoa thường và dấu câu. Câu không có chữ nào thì không tính."""
    out: set[str] = set()
    for x in items if isinstance(items, list) else []:
        if isinstance(x, dict):
            x = " ".join(str(x.get(k) or "") for k in keys)
        t = re.sub(r"[\W_]+", " ", str(x or "").casefold()).strip()
        if re.search(r"[^\W\d_]{2}", t):
            out.add(t)
    return out


def real_need(data: Any) -> int:
    """Số ý thật tối thiểu, quản trị viên đặt ở Khuôn đầu ra."""
    size = (((data if isinstance(data, dict) else {}).get("cfg") or {}).get("rules") or {}).get("size") or {}
    v = size.get("real") if isinstance(size, dict) else None
    return max(1, int(v[0])) if isinstance(v, list) and v and isinstance(v[0], (int, float)) else REAL_NEED


def guard_input(task: str, user_input: Any, data: Any = None) -> None:
    """Chặn gọi AI khi người dùng chưa đưa vào gì, để AI không tự nghĩ ra nội dung.

    Web đã chặn trước (hàm evidence); đây là lớp thứ hai, dùng cả khi trình duyệt còn mở bản cũ.
    Tên vị trí, thâm niên và tài liệu Mặc định không được tính là nguồn.
    """
    inp = user_input if isinstance(user_input, dict) else {}
    real: set[str] = set()
    for src in inp.get("sources") or []:
        # Chiến lược chỉ để tham khảo ở khung Chuyên môn
        if isinstance(src, dict) and not (src.get("type") == "chienluoc" and inp.get("frameType") == "Chuyên môn"):
            real |= _texts(src.get("lines"))
    for ref in inp.get("referenceFrameworks") or []:
        if isinstance(ref, dict):
            real |= _texts(ref.get("lines")) | _texts(ref.get("competencies"), "name")
    if task in ("draft", "more"):
        real |= _texts(inp.get("answers"), "answer")
        need = real_need(data)
        if len(real) < need and not (nothing_chosen(inp) and auth.background_for(data)):
            raise AuthError(422, f"Chưa đủ nguồn để AI soạn: có {len(real)}/{need} ý. Chọn tài liệu hoặc trả lời câu hỏi trước.")
    elif task == "analyze":
        if not real and not _texts([inp.get("position")]):
            raise AuthError(422, "Chưa đủ nguồn để AI phân tích: chọn tài liệu hoặc nhập vị trí trước.")
    elif task == "regen":
        comp = inp.get("competency") if isinstance(inp.get("competency"), dict) else {}
        body = _texts([comp.get("definition")]) | _texts(comp.get("levels"))
        if not (body if inp.get("partKey") == "name" else _texts([comp.get("name")])):
            raise AuthError(422, "Chưa đủ nguồn để AI viết lại: năng lực này còn trống.")
    elif task == "ask":
        if not _texts([inp.get("selected")]) or not _texts([inp.get("request")]):
            raise AuthError(422, "Chưa có gì để hỏi AI: bôi đen một đoạn rồi gõ câu hỏi.")
    elif task == "frameedit":
        if not _texts(inp.get("competencies"), "name") or not _texts([inp.get("instruction")]):
            raise AuthError(422, "Chưa đủ nguồn để AI sửa: khung còn trống hoặc chưa ghi yêu cầu.")
    elif task in ("brief", "scan", "link"):
        if not _texts(inp.get("lines")):
            raise AuthError(422, "Chưa đủ nguồn để AI đọc: tài liệu không có chữ nào.")
    elif task == "check":
        if not any(isinstance(f, dict) and _texts(f.get("lines")) for f in inp.get("files") or []):
            raise AuthError(422, "Chưa đủ nguồn để AI kiểm tra: file không có chữ nào.")
    elif task == "term":
        if not _texts([inp.get("term")]):
            raise AuthError(422, "Chưa đủ nguồn để AI giải nghĩa: chưa có từ nào.")


def check_company_refs(data: dict[str, Any], ids: list[str]) -> None:
    """AI chỉ được dẫn tài liệu nền đã thật sự gửi kèm; dẫn sai mã thì ghi "?", không có tài liệu nào thì bỏ nhãn."""
    for item in (data.get("competencies") or []) + (data.get("candidates") or []):
        if not isinstance(item, dict):
            continue
        ref = str(item.get("companyRef") or "").strip()
        if item.get("basis") != "company" and not ref:
            continue
        item["companyRef"] = (ref if ref in ids else "?") if ids else ""


# Quá tải thì chờ bấy nhiêu giây rồi thử lại; không bắt đầu lượt gọi mới sau AI_START_LIMIT giây (web bị ngắt ở khoảng 100 giây)
BUSY_WAITS = (3, 7)
AI_START_LIMIT = 50
# Model vừa lỗi thì nghỉ bấy nhiêu giây, lượt sau dùng model khác trước
COOL_SECONDS = {"busy": 45, "quota": 60, "quota_day": 1800, "slow": 600}
TURN = 3  # mỗi model nhận bấy nhiêu lượt trong 60 giây rồi mới chuyển sang model kế
_USES: dict[tuple[str, str], list[float]] = {}
_USES_LOCK = threading.Lock()


def failure_kind(exc: ProviderError) -> str:
    """busy: bên AI quá tải; quota, quota_day: hết lượt theo phút, theo ngày; key: sai khóa; slow: chờ quá lâu; net: không nối được."""
    reason = exc.reason.lower()
    if reason.startswith("connection error"):
        return "net"
    if exc.status in (401, 402, 403) or "api key not valid" in reason or "api_key_invalid" in reason:
        return "key"
    if exc.status == 429:
        return "quota_day" if DAY_QUOTA.lower() in reason else "quota"
    if exc.status in (500, 503, 529) or "high demand" in reason or "overloaded" in reason:
        return "busy"
    return "slow" if exc.status == 504 else "other"


def failure_text(tried: list[dict[str, Any]]) -> str:
    """Câu mở đầu cho biết loại lỗi, phải khớp aiErrText() ở demo/index.html. Lấy lần thử cuối của từng model."""
    last = {(t["provider"], t["model"]): t for t in tried}
    kinds = {t["kind"] for t in last.values()}
    quota = kinds & {"quota", "quota_day"}
    if "busy" in kinds:
        head = "AI quá tải và hết lượt" if quota else "AI quá tải"
    elif quota:
        head = "Hết lượt hôm nay" if kinds == {"quota_day"} else "Hết lượt"
    elif "key" in kinds:
        head = "Sai khóa AI"
    elif kinds & {"net", "slow"}:
        head = "AI không trả lời kịp"
    else:
        head = "AI trả kết quả hỏng"
    return f"{head}. " + "; ".join(f"{m}: {t['status']} {t['reason'][:160]}" for (_, m), t in last.items())


def _note_use(pid: str, model: str) -> None:
    now = time.time()
    with _USES_LOCK:
        _USES[(pid, model)] = [t for t in _USES.get((pid, model), []) if now - t < 60] + [now]


def rotate(chain: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Chia lượt giữa các model của cùng một nhà cung cấp: model ít được gọi nhất trong 60 giây qua đi trước,
    bằng nhau thì theo thứ tự đã cài. Model đang nghỉ xếp sau cùng. Không đổi thứ tự giữa các nhà cung cấp."""
    now = time.time()
    with _USES_LOCK:
        used = {c: sum(now - t < 60 for t in _USES.get(c, [])) // TURN for c in chain}
    rank = {pid: i for i, pid in enumerate(dict.fromkeys(p for p, _ in chain))}
    ready = [c for c in chain if _COOLDOWN.get(c, 0) <= now and _COOLDOWN.get((c[0], None), 0) <= now]
    resting = sorted((c for c in chain if c not in ready), key=lambda c: max(_COOLDOWN.get(c, 0), _COOLDOWN.get((c[0], None), 0)))
    return sorted(ready, key=lambda c: (rank[c[0]], used[c])) + resting


def run_ai_task(
    task: str,
    system_text: str,
    user_input: Any,
    schema: dict[str, Any] | None = None,
    preferred_provider: str = "auto",
    strict: bool = False,
    caller: Callable[..., dict[str, Any]] | None = None,
    pdf: bytes | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run an AI task across the fallback chain until one model succeeds."""
    chain = build_chain(preferred_provider=preferred_provider, strict=strict)
    if pdf:
        # Chỉ Gemini đọc được thẳng file PDF
        chain = [c for c in build_chain() if c[0] == "gemini"]
    if not chain:
        raise ProviderError(
            503,
            "Chưa cấu hình khóa API nào trong file .env (ví dụ GEMINI_API_KEY).",
        )

    user_payload = (
        user_input
        if isinstance(user_input, str)
        else json.dumps(user_input, ensure_ascii=False, indent=2)
    )
    invoke = caller or call_provider
    _CTX.temperature = _TASK_TEMP.get(task, 0.3)
    _CTX.pdf = pdf
    tried: list[dict[str, Any]] = []

    start = time.monotonic()
    todo = rotate(chain)
    for round_no in range(len(BUSY_WAITS) + 1):
        for pid, model in todo:
            if tried and _COOLDOWN.get((pid, None), 0) > time.time():
                continue  # nhà cung cấp này vừa báo sai khóa ở model trước
            if tried and time.monotonic() - start > AI_START_LIMIT:
                break  # thử thêm nữa thì trình duyệt đã bị ngắt trước khi có kết quả
            _note_use(pid, model)
            try:
                data = invoke(pid, model, system_text, user_payload, schema)
                data = post_process_result(task, data, schema)
                _COOLDOWN.pop((pid, model), None)
                meta = {
                    "provider": pid,
                    "providerLabel": PROVIDER_LABELS.get(pid, pid),
                    "model": model,
                    "fallbackUsed": bool(tried),
                    "tried": tried,
                }
                return data, meta
            except ProviderError as exc:
                kind = failure_kind(exc)
                if kind == "key":
                    _COOLDOWN[(pid, None)] = time.time() + 600  # sai/hết hạn khóa: bỏ cả nhà cung cấp 10 phút
                elif kind in COOL_SECONDS:
                    _COOLDOWN[(pid, model)] = time.time() + COOL_SECONDS[kind]
                tried.append({"provider": pid, "model": model, "status": exc.status, "reason": exc.reason, "kind": kind})
        # Quá tải thường chỉ vài giây: chờ một chút rồi thử lại đúng những model đang bận
        busy = {(t["provider"], t["model"]) for t in tried if t["kind"] == "busy"}
        todo = [c for c in chain if c in busy]
        if not todo or round_no >= len(BUSY_WAITS) or time.monotonic() - start > AI_START_LIMIT - BUSY_WAITS[round_no]:
            break
        time.sleep(BUSY_WAITS[round_no] + random.random())
    raise ProviderError(502, failure_text(tried))


# ------------------------------------------------------------ đăng nhập Google
def google_enabled() -> bool:
    return bool(os.environ.get("GOOGLE_CLIENT_ID", "").strip() and os.environ.get("GOOGLE_CLIENT_SECRET", "").strip())


def google_exchange(code: str, redirect_uri: str) -> dict[str, Any]:
    """Đổi mã Google trả về lấy thông tin người dùng. Google tự kiểm chữ ký của id_token."""
    body = urllib.parse.urlencode(
        {
            "code": code,
            "client_id": os.environ["GOOGLE_CLIENT_ID"].strip(),
            "client_secret": os.environ["GOOGLE_CLIENT_SECRET"].strip(),
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }
    ).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=body, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        tok = json.loads(resp.read().decode())
    id_token = tok.get("id_token", "")
    chk = urllib.request.Request(
        "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode({"id_token": id_token})
    )
    with urllib.request.urlopen(chk, timeout=15) as resp:
        return json.loads(resp.read().decode())


def google_user_for(info: dict[str, Any]) -> str:
    """Chọn tài khoản cho người vừa đăng nhập Google. Chỉ nhận email đã được cấp, hoặc cùng tên miền được cho phép."""
    if info.get("aud") != os.environ.get("GOOGLE_CLIENT_ID", "").strip():
        raise AuthError(403, "Mã Google không dành cho web này.")
    if info.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        raise AuthError(403, "Mã Google không hợp lệ.")
    if str(info.get("email_verified")).lower() != "true":
        raise AuthError(403, "Email Google chưa được xác minh.")
    email = str(info.get("email", "")).strip().lower()
    found = auth.find_by_email(email)
    if found:
        username, rec = found
        if rec.get("disabled"):
            raise AuthError(403, "Tài khoản đã bị khóa.")
        return username
    domain = os.environ.get("GOOGLE_AUTO_DOMAIN", "").strip().lower().lstrip("@")
    # GOOGLE_AUTO_DOMAIN=* : mọi tài khoản Google đã xác minh email đều vào được, mặc định là Người dùng
    allowed = domain == "*" or (domain and email.endswith("@" + domain) and info.get("hd", "").lower() == domain)
    if allowed:
        base = re.sub(r"[^a-z0-9._-]", "", email.split("@")[0])[:30] or "user"
        username, n = base if len(base) >= 3 else base + "usr", 1
        while True:
            try:
                auth.create_user(username, str(info.get("name") or base), "user", email=email, google_only=True)
                return username
            except AuthError as exc:
                if exc.status != 409 or "Email" in exc.message:
                    raise
                n += 1
                username = f"{base}{n}"
    raise AuthError(403, "Email này chưa được cấp quyền. Nhờ quản trị viên thêm email của bạn.")

COOKIE = "knl_sid"
OAUTH_COOKIE = "knl_oauth"
PUBLIC_FILES = {"/demo/index.html", "/demo/ai-shared.js", "/demo/privacy.html", "/favicon.ico"}  # chỉ trang web được phát công khai, không phát file nào khác


class KNLHandler(SimpleHTTPRequestHandler):
    """Phát trang web, đăng nhập, dữ liệu chung và cổng gọi AI."""

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write(f"[KNL] {self.address_string()} - {format % args}\n")

    # ------------------------------------------------------------ tiện ích
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; form-action 'self'",
        )
        super().end_headers()

    def _send_json(self, status: int, payload: dict[str, Any], cookie: str | None = None) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def _send_state(self, payload: dict[str, Any]) -> None:
        """Như _send_json nhưng gửi từng đoạn: dữ liệu chung có thể rất nặng, nhiều người vào cùng lúc."""
        size = sum(map(len, knl_state.encode(payload)))
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(size))
        self.end_headers()
        for chunk in knl_state.encode(payload):
            self.wfile.write(chunk)

    def _client_ip(self) -> str:
        if os.environ.get("TRUST_PROXY") == "1":
            fwd = self.headers.get("X-Forwarded-For", "")
            if fwd:
                return fwd.split(",")[-1].strip()
        return self.client_address[0]

    def _https(self) -> bool:
        return os.environ.get("COOKIE_SECURE") == "1" or self.headers.get("X-Forwarded-Proto", "") == "https"

    def _token(self) -> str | None:
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE:
                return v
        return None

    def _cookie(self, token: str, max_age: int) -> str:
        flags = f"{COOKIE}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}"
        return flags + ("; Secure" if self._https() else "")

    def _user(self) -> dict[str, Any] | None:
        return auth.user_for_token(self._token())

    def _same_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        host = self.headers.get("Host", "")
        return re.sub(r"^https?://", "", origin) == host

    def _read_body(self) -> Any:
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            raise AuthError(415, "Cần gửi JSON.")
        if not self._same_origin():
            raise AuthError(403, "Nguồn gửi không hợp lệ.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise AuthError(400, "Invalid Content-Length")
        limit = auth.MAX_STATE_BYTES if self.path.split("?", 1)[0] == "/api/state" else MAX_BODY_BYTES
        if length <= 0 or length > limit:
            raise AuthError(413 if length > limit else 400, "Payload size out of bounds")
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise AuthError(400, "Invalid JSON body")

    def _read_pdf_body(self) -> bytes:
        # Kiểu nội dung này buộc trình duyệt hỏi trước khi gửi từ trang khác; vẫn kiểm tra nơi gửi
        if (self.headers.get("Content-Type") or "").split(";")[0].strip() != "application/pdf":
            raise AuthError(415, "Cần gửi file PDF.")
        if not self._same_origin():
            raise AuthError(403, "Nguồn gửi không hợp lệ.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise AuthError(400, "Invalid Content-Length")
        if length > knl_pdf.MAX_BYTES:
            raise AuthError(413, "File PDF này lớn hơn 10 MB. Tách nhỏ hoặc nén file rồi tải lại.")
        if length <= 0:
            raise AuthError(400, "File trống.")
        return self.rfile.read(length)

    def _need_user(self, admin: bool = False) -> dict[str, Any]:
        user = self._user()
        if not user:
            raise AuthError(401, "Cần đăng nhập.")
        if admin and user["role"] != "admin":
            raise AuthError(403, "Chỉ quản trị viên được làm việc này.")
        return user

    # ----------------------------------------------------------------- GET
    def do_GET(self) -> None:
        path_only = self.path.split("?", 1)[0]
        try:
            if path_only == "/":
                self.send_response(HTTPStatus.FOUND)
                self.send_header("Location", "/demo/index.html")
                self.end_headers()
                return
            if path_only == "/api/auth-config":
                self._send_json(HTTPStatus.OK, {"ok": True, "google": google_enabled()})
                return
            if path_only == "/api/google/start":
                self._google_start()
                return
            if path_only == "/api/google/callback":
                self._google_callback()
                return
            if path_only == "/api/me":
                user = self._user()
                self._send_json(HTTPStatus.OK, {"ok": True, "user": user})
                return
            if path_only == "/api/health":
                self._need_user()
                cfg = configured_providers()
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "configured": cfg, "order": provider_order(), "hasAnyKey": len(cfg) > 0},
                )
                return
            if path_only == "/api/state":
                user = self._need_user()
                since = urllib.parse.parse_qs(self.path.partition("?")[2]).get("since", ["0"])[0]
                since = int(since) if re.fullmatch(r"[0-9]{1,12}", since) else 0
                self._send_state({"ok": True, **auth.state_for(user["username"], user["role"] == "admin", since)})
                return
            if path_only == "/api/users":
                self._need_user(admin=True)
                self._send_json(HTTPStatus.OK, {"ok": True, "users": auth.list_users()})
                return
        except AuthError as exc:
            self._send_json(exc.status, {"ok": False, "error": exc.message})
            return
        if path_only in PUBLIC_FILES:
            super().do_GET()
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def _public_origin(self) -> str:
        base = os.environ.get("PUBLIC_URL", "").strip().rstrip("/")
        if base:
            return base
        proto = "https" if self._https() else "http"
        return f"{proto}://{self.headers.get('Host', '')}"

    def _redirect(self, location: str, cookie: str | None = None) -> None:
        self.send_response(HTTPStatus.FOUND)
        self.send_header("Location", location)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()

    def _google_start(self) -> None:
        if not google_enabled():
            self._redirect("/demo/index.html?login_error=google_off")
            return
        state = secrets.token_urlsafe(24)
        params = urllib.parse.urlencode(
            {
                "client_id": os.environ["GOOGLE_CLIENT_ID"].strip(),
                "redirect_uri": self._public_origin() + "/api/google/callback",
                "response_type": "code",
                "scope": "openid email profile",
                "state": state,
                "prompt": "select_account",
            }
        )
        flags = f"{OAUTH_COOKIE}={state}; Path=/api/google; HttpOnly; SameSite=Lax; Max-Age=600" + ("; Secure" if self._https() else "")
        self._redirect("https://accounts.google.com/o/oauth2/v2/auth?" + params, flags)

    def _google_callback(self) -> None:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        cookie_state = ""
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == OAUTH_COOKIE:
                cookie_state = v
        clear = f"{OAUTH_COOKIE}=; Path=/api/google; HttpOnly; SameSite=Lax; Max-Age=0"
        state = (q.get("state") or [""])[0]
        code = (q.get("code") or [""])[0]
        if not cookie_state or not state or not secrets.compare_digest(cookie_state, state) or not code:
            self._redirect("/demo/index.html?login_error=google_state", clear)
            return
        try:
            info = google_exchange(code, self._public_origin() + "/api/google/callback")
            username = google_user_for(info)
        except AuthError as exc:
            self._redirect("/demo/index.html?login_error=" + urllib.parse.quote(exc.message), clear)
            return
        except Exception:  # lỗi mạng hoặc Google từ chối mã
            self._redirect("/demo/index.html?login_error=google_fail", clear)
            return
        token = auth.create_session(username)
        self.send_response(HTTPStatus.FOUND)
        self.send_header("Location", "/demo/index.html")
        self.send_header("Set-Cookie", clear)
        self.send_header("Set-Cookie", self._cookie(token, auth.SESSION_TTL))
        self.end_headers()

    def do_HEAD(self) -> None:
        if self.path.split("?", 1)[0] in PUBLIC_FILES:
            super().do_HEAD()
        else:
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    # ---------------------------------------------------------------- POST…
    def do_POST(self) -> None:
        self._mutate("POST")

    def do_PUT(self) -> None:
        self._mutate("PUT")

    def do_PATCH(self) -> None:
        self._mutate("PATCH")

    def do_DELETE(self) -> None:
        self._mutate("DELETE")

    def _mutate(self, method: str) -> None:
        path = self.path.split("?", 1)[0]
        try:
            self._route(method, path)
        except AuthError as exc:
            self._send_json(exc.status, {"ok": False, "error": exc.message})
        except auth.StateConflict as exc:
            self._send_json(HTTPStatus.CONFLICT, {"ok": False, "error": "conflict", **exc.current})
        except ProviderError as exc:
            status = HTTPStatus.SERVICE_UNAVAILABLE if exc.status == 503 else HTTPStatus.BAD_GATEWAY
            self._send_json(status, {"ok": False, "error": exc.reason})

    def _route(self, method: str, path: str) -> None:
        if method == "POST" and path == "/api/login":
            body = self._read_body()
            token, user = auth.login(str(body.get("username", "")), str(body.get("password", "")), self._client_ip())
            self._send_json(HTTPStatus.OK, {"ok": True, "user": user}, self._cookie(token, auth.SESSION_TTL))
            return
        if method == "POST" and path == "/api/logout":
            self._read_body()
            auth.logout(self._token())
            self._send_json(HTTPStatus.OK, {"ok": True}, self._cookie("", 0))
            return
        if method == "POST" and path == "/api/password":
            user = self._need_user()
            body = self._read_body()
            auth.change_password(user["username"], str(body.get("old", "")), str(body.get("new", "")), self._token())
            self._send_json(HTTPStatus.OK, {"ok": True})
            return
        if method == "PUT" and path == "/api/state":
            user = self._need_user()
            if user["mustChange"]:
                raise AuthError(403, "Cần đổi mật khẩu trước.")
            body = self._read_body()
            admin = user["role"] == "admin"
            base = body.get("baseVersion", -1) if isinstance(body, dict) else -1
            if not isinstance(base, int):
                raise AuthError(400, "Dữ liệu không hợp lệ.")
            patch = body.get("patch") if isinstance(body, dict) else None
            try:
                new = auth.write_state(base, body.get("data") if isinstance(body, dict) else None, admin, user["username"], patch)
            except auth.StateConflict as exc:
                # Trang mở từ trước bản này gửi cả bộ thì cũng phải nhận lại cả bộ
                raise auth.StateConflict(auth.state_for(user["username"], admin, base if patch is not None and base > 0 else 0, exc.current))
            out = {"ok": True, "version": new["version"]}
            if patch is not None and knl_state.rewritten(patch, new, auth.state_for(user["username"], admin, 0, new)):
                out["reload"] = True
            self._send_json(HTTPStatus.OK, out)
            return
        if path == "/api/users" and method == "POST":
            self._need_user(admin=True)
            body = self._read_body()
            user, pw = auth.create_user(str(body.get("username", "")), str(body.get("name", "")), str(body.get("role", "user")), email=str(body.get("email", "")), google_only=bool(body.get("googleOnly")))
            self._send_json(HTTPStatus.OK, {"ok": True, "user": user, "tempPassword": pw})
            return
        m = re.match(r"^/api/users/([a-z0-9._-]{3,40})(/reset)?$", path)
        if m:
            me = self._need_user(admin=True)
            name, reset = m.group(1), bool(m.group(2))
            if method == "POST" and reset:
                self._read_body()
                self._send_json(HTTPStatus.OK, {"ok": True, "tempPassword": auth.reset_password(name)})
                return
            if method == "PATCH" and not reset:
                body = self._read_body()
                if name == me["username"] and (body.get("disabled") or body.get("role") == "user"):
                    raise AuthError(400, "Không tự khóa hoặc hạ quyền chính mình.")
                user = auth.update_user(
                    name,
                    role=body.get("role"),
                    disabled=body.get("disabled"),
                    name=body.get("name"),
                    email=body.get("email"),
                )
                self._send_json(HTTPStatus.OK, {"ok": True, "user": user})
                return
            if method == "DELETE" and not reset:
                if name == me["username"]:
                    raise AuthError(400, "Không tự xóa chính mình.")
                auth.delete_user(name)
                self._send_json(HTTPStatus.OK, {"ok": True})
                return
        if method == "POST" and path == "/api/link":
            user = self._need_user()
            if user["mustChange"]:
                raise AuthError(403, "Cần đổi mật khẩu trước.")
            body = self._read_body()
            url = body.get("url") if isinstance(body, dict) else None
            if not isinstance(url, str) or not url.strip():
                raise AuthError(400, "Chưa có đường link.")
            knl_link.check_rate(user["username"])
            self._send_json(HTTPStatus.OK, {"ok": True, **knl_link.read_link(url, user["username"])})
            return
        if method == "POST" and path == "/api/pdf":
            user = self._need_user()
            if user["mustChange"]:
                raise AuthError(403, "Cần đổi mật khẩu trước.")
            self._send_json(HTTPStatus.OK, {"ok": True, **knl_pdf.read_pdf(self._read_pdf_body(), user["username"])})
            return
        if method == "POST" and path == "/api/ai":
            user = self._need_user()
            if user["mustChange"]:
                raise AuthError(403, "Cần đổi mật khẩu trước.")
            body = self._read_body()
            task = str(body.get("task", "")).strip()
            if task not in knl_prompt.TASKS:
                raise AuthError(400, f"Invalid task: {task}")
            state = auth.read_state().get("data")
            # Luật và khuôn JSON do máy chủ dựng; "system", "schema" trình duyệt gửi lên (nếu có) bị bỏ
            system_text, schema = knl_prompt.build(task, body.get("input", {}), state)
            guard_input(task, body.get("input", {}), state)
            user_input, bg_ids = attach_background(task, body.get("input", {}), state)
            pdf = knl_pdf.held(user["username"], user_input.get("file") if isinstance(user_input, dict) else None) if task == "pdf" else None
            if isinstance(user_input, dict) and user_input.get("fromCompanyContext"):
                system_text += "\n\n" + FROM_COMPANY_TEXT
            log_ai_sources(task, user_input, user["username"])
            data, meta = run_ai_task(
                task=task,
                system_text=system_text,
                user_input=user_input,
                schema=schema,
                preferred_provider=str(body.get("provider", "auto")),
                strict=bool(body.get("strict", False)),
                pdf=pdf,
            )
            if isinstance(data, dict):
                check_company_refs(data, bg_ids)
            self._send_json(HTTPStatus.OK, {"ok": True, "data": data, "meta": meta})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found"})


def main() -> None:
    load_dotenv()
    try:
        port = int(os.environ.get("PORT", "8000"))
    except ValueError:
        port = 8000

    host = os.environ.get("HOST", "127.0.0.1")
    try:
        first = auth.bootstrap_admin()
        n_users = len(auth.list_users())
    except AuthError as exc:
        print(f"LỖI nơi lưu dữ liệu: {exc.message}")
        raise SystemExit(1)
    handler = partial(KNLHandler, directory=str(ROOT_DIR))
    server = ThreadingHTTPServer((host, port), handler)

    cfg = configured_providers()
    print("=" * 60)
    print(f"KNL đang chạy tại: http://{host}:{port}/")
    print("Nơi lưu dữ liệu:", "Supabase" if auth._supabase() else f"file trong {auth.DATA_DIR}")
    if first:
        print(f"Đã tạo quản trị viên đầu tiên '{first}' từ KNL_ADMIN_USER; bắt buộc đổi mật khẩu khi đăng nhập.")
    elif not n_users:
        print("CHƯA CÓ TÀI KHOẢN. Tạo quản trị viên đầu tiên: python3 scripts/tai_khoan.py them <ten> --vai admin")
    if cfg:
        print("Các AI provider đã cấu hình (theo thứ tự ưu tiên):")
        for item in cfg:
            print(f"  - {item['label']} ({item['id']}): {', '.join(item['models'])}")
    else:
        print("CHÚ Ý: Chưa có API key nào trong file .env.")
        print("  Hãy mở file .env, điền GEMINI_API_KEY (hoặc GROQ_API_KEY / OPENROUTER_API_KEY)")
        print("  rồi khởi động lại server. Hiện tại web sẽ chạy ở chế độ giả lập.")
    print("Nhấn Ctrl+C để dừng server.")
    print("=" * 60)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server KNL.")
        server.server_close()


if __name__ == "__main__":
    main()
