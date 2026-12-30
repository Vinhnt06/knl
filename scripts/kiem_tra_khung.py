#!/usr/bin/env python3
"""Kiểm tra file khung năng lực (6 cột) theo quy tắc MVP.

Chạy hoàn toàn trên máy, chỉ dùng thư viện chuẩn, không gửi dữ liệu đi đâu.

Ví dụ:
    python3 -I scripts/kiem_tra_khung.py output/khung-moi.csv
    python3 -I scripts/kiem_tra_khung.py output/khung-moi.csv --mau du-lieu/mau.csv --out output/bao-cao.md

File đầu vào cần có đủ 6 cột (tên cột theo config/quy-tac.json). Cột thừa được bỏ qua.
File 7 cột cũ có thêm cột Phòng ban vẫn kiểm tra được, kèm các quy tắc của cột đó.
Dòng không có Tên và không có Level (ví dụ dòng tiêu chuẩn hành vi trong file mẫu cũ) được bỏ qua.

Mã thoát: 0 nếu không có LỖI, 1 nếu có LỖI, 2 nếu không đọc được file.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config" / "quy-tac.json"

LOI = "LỖI"
CANH_BAO = "CẢNH BÁO"


# ---------- tiện ích văn bản ----------

def norm(s: str | None) -> str:
    """Gộp khoảng trắng và xuống dòng thành một dấu cách."""
    return re.sub(r"\s+", " ", (s or "").strip())


def key(s: str | None) -> str:
    return norm(s).lower()


def words(s: str) -> list[str]:
    return re.findall(r"\w+", key(s))


def jaccard(a: str, b: str) -> float:
    A, B = set(words(a)), set(words(b))
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def contains_term(text: str, term: str) -> bool:
    """Tìm cụm từ trong câu; có ranh giới từ nếu cụm có chữ."""
    t, k = key(text), key(term)
    if not k:
        return False
    if re.search(r"\w", k):
        return re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", t) is not None
    return k in t


# "Đúng định hướng", "định hướng đã có", "chuyển đổi số" là danh từ, không tính là động từ cấp cao
NOUN_BEFORE = ("đúng", "theo", "các", "những", "một", "về", "của", "bám sát", "nắm", "nắm bắt", "nắm rõ", "hiểu", "hiểu rõ",
               "tuân thủ", "thực hiện", "triển khai", "truyền đạt", "phổ biến", "cụ thể hóa")
NOUN_AFTER = ("đã", "được giao", "được duyệt", "chung", "của")


def high_verb_in(text: str, verb: str) -> bool:
    k = re.escape(key(verb))
    before, after = ("|".join(re.escape(key(w)) for w in ws) for ws in (NOUN_BEFORE, NOUN_AFTER))
    rest = re.sub(re.escape(key("chuyển đổi số")) + r"(?!\w| liệu)", " , ", key(text))
    rest = re.sub(rf"(?<!\w)(?:{before})\s+{k}(?!\w)", " , ", rest)
    rest = re.sub(rf"(?<!\w){k}(?=\s+(?:{after})(?!\w))", " , ", rest)
    return contains_term(rest, verb)


# ---------- đọc file ----------

@dataclass
class LevelRow:
    level: str
    dau_chi: str
    bieu_hien: str
    dong: int


@dataclass
class NangLuc:
    phong_ban: str | None
    nhom: str
    ten: str
    dinh_nghia: str
    dong: int
    nguon: str
    levels: list[LevelRow] = field(default_factory=list)


@dataclass
class KetQuaDoc:
    nang_luc: list[NangLuc]
    van_de: list[tuple[str, str, str]]
    so_dong_bo_qua: int
    cot_thua: list[str]
    co_phong_ban: bool = False


def doc_file(path: Path, cfg: dict) -> KetQuaDoc:
    text = path.read_text(encoding="utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))
    van_de: list[tuple[str, str, str]] = []

    can = [key(c) for c in cfg["cot"]]
    header_idx = None
    for i, r in enumerate(rows):
        cells = [key(c) for c in r]
        if all(c in cells for c in can):
            header_idx = i
            break
    if header_idx is None:
        thieu = can
        if rows:
            cells = [key(c) for c in rows[0]]
            thieu = [c for c, raw in zip(can, cfg["cot"]) if c not in cells]
        ten_thieu = [raw for raw in cfg["cot"] if key(raw) in thieu]
        van_de.append((LOI, path.name, f"Thiếu cột bắt buộc: {', '.join(ten_thieu)}"))
        return KetQuaDoc([], van_de, 0, [])

    header = [key(c) for c in rows[header_idx]]
    idx = {c: header.index(c) for c in can}
    k_pb = key(cfg.get("cot_phong_ban", "Phòng ban"))
    c_pb = header.index(k_pb) if k_pb in header else None
    cot_thua = [norm(c) for c in rows[header_idx] if key(c) and key(c) not in can and key(c) != k_pb]
    c_nhom, c_ten, c_dn, c_lv, c_dc, c_bh = (idx[c] for c in can)

    def get(r: list[str], j: int) -> str:
        return r[j] if j < len(r) else ""

    nang_luc: list[NangLuc] = []
    bo_qua = 0
    cur: NangLuc | None = None
    for i in range(header_idx + 1, len(rows)):
        r = rows[i]
        dong = i + 1  # số thứ tự bản ghi CSV (1 = dòng tiêu đề nếu tiêu đề ở đầu)
        if not any(norm(c) for c in r):
            continue
        ten, lv = norm(get(r, c_ten)), norm(get(r, c_lv))
        if not ten and not lv:
            bo_qua += 1
            continue
        if ten:
            cur = NangLuc(None if c_pb is None else norm(get(r, c_pb)), norm(get(r, c_nhom)), ten, norm(get(r, c_dn)), dong, path.name)
            nang_luc.append(cur)
        elif cur is None:
            van_de.append((LOI, f"{path.name} bản ghi {dong}", "Có Level nhưng chưa có Tên năng lực ở trên"))
            continue
        else:
            for ten_cot, j in (("Phòng ban", c_pb), ("Nhóm", c_nhom), ("Định nghĩa/Mô tả", c_dn)):
                if j is not None and norm(get(r, j)):
                    van_de.append((CANH_BAO, f"{cur.ten} · bản ghi {dong}",
                                   f"Cột {ten_cot} nên để trống ở dòng Level 2, 3"))
        cur.levels.append(LevelRow(lv, norm(get(r, c_dc)), norm(get(r, c_bh)), dong))

    return KetQuaDoc(nang_luc, van_de, bo_qua, cot_thua, c_pb is not None)


# ---------- kiểm tra ----------

def kiem_tra_nang_luc(nl: NangLuc, cfg: dict) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    vt = nl.ten

    if not nl.nhom:
        out.append((LOI, vt, "Thiếu Nhóm"))
    elif not any(key(nl.nhom).startswith(key(n)) for n in cfg["nhom_hop_le"]):
        out.append((CANH_BAO, vt, f"Nhóm '{nl.nhom}' không bắt đầu bằng: {', '.join(cfg['nhom_hop_le'])}"))

    # Phòng ban: Cốt lõi dùng chung cả công ty, Chuyên môn thuộc một phòng
    if nl.phong_ban is not None:
        toan_cty = cfg.get("phong_ban_cot_loi", "Toàn công ty")
        la_cot_loi = key(nl.nhom).startswith(key(cfg.get("nhom_cot_loi", "NL Cốt lõi")))
        if not nl.phong_ban:
            out.append((LOI, vt, "Thiếu Phòng ban ở dòng Level 1"))
        elif la_cot_loi and key(nl.phong_ban) != key(toan_cty):
            out.append((LOI, vt, f"Năng lực Cốt lõi dùng chung cả công ty: Phòng ban phải là '{toan_cty}', đang là '{nl.phong_ban}'"))
        elif not la_cot_loi and key(nl.phong_ban) == key(toan_cty):
            out.append((LOI, vt, f"Năng lực Chuyên môn phải ghi tên phòng ban, không ghi '{toan_cty}'"))

    if not nl.dinh_nghia:
        out.append((LOI, vt, "Thiếu Định nghĩa/Mô tả"))
    else:
        prefix = cfg.get("dinh_nghia_nen_bat_dau_bang")
        if prefix and not key(nl.dinh_nghia).startswith(key(prefix)):
            out.append((CANH_BAO, vt, f"Định nghĩa nên bắt đầu bằng '{prefix}…' (theo văn phong mẫu)"))

    levels_can = cfg["levels"]
    thuc_te = [lr.level for lr in nl.levels]
    if [key(x) for x in thuc_te] != [key(x) for x in levels_can]:
        out.append((LOI, vt, f"Cần đúng {len(levels_can)} dòng theo thứ tự {', '.join(levels_can)}; "
                             f"đang có: {', '.join(thuc_te) or '(không có)'}"))

    dong_tu = cfg["dong_tu_theo_level"]
    cam_l1 = cfg.get("dong_tu_cap_cao_khong_dung_o_level_1", [])
    for lr in nl.levels:
        lv = next((x for x in levels_can if key(x) == key(lr.level)), None)
        vtl = f"{vt} · {lr.level or '?'}"
        if lv is None:
            out.append((LOI, vtl, f"Level không hợp lệ: '{lr.level}'"))
            continue

        mong_doi = cfg["dau_chi"].get(lv, "")
        if key(lr.dau_chi) != key(mong_doi):
            out.append((LOI, vtl, f"Dấu chỉ sai. Cần: \"{mong_doi}\""))

        bh = lr.bieu_hien
        if not bh:
            out.append((LOI, vtl, "Biểu hiện hành vi trống"))
            continue

        n = len(words(bh))
        if n < cfg["so_tu_toi_thieu"] or n > cfg["so_tu_toi_da"]:
            out.append((CANH_BAO, vtl, f"Độ dài {n} từ, nên trong khoảng "
                                      f"{cfg['so_tu_toi_thieu']}–{cfg['so_tu_toi_da']} từ"))
        if not bh.rstrip().endswith("."):
            out.append((CANH_BAO, vtl, "Thiếu dấu chấm cuối câu"))

        if not any(contains_term(bh, v) for v in dong_tu.get(lv, [])):
            out.append((CANH_BAO, vtl, f"Không thấy động từ đặc trưng của {lv} "
                                      f"(ví dụ: {', '.join(dong_tu.get(lv, [])[:4])})"))
        if key(lv) == key(levels_can[0]):
            cao = [v for v in cam_l1 if high_verb_in(bh, v)]
            if cao:
                out.append((CANH_BAO, vtl, f"Level 1 dùng động từ cấp cao: {', '.join(cao)}"))

        mo_ho = [w for w in cfg["tu_mo_ho"] if contains_term(bh, w)]
        if mo_ho:
            out.append((CANH_BAO, vtl, f"Từ mơ hồ, nên thay bằng hành vi quan sát được: {', '.join(mo_ho)}"))

    for a, b in zip(nl.levels, nl.levels[1:]):
        s = jaccard(a.bieu_hien, b.bieu_hien)
        if s > cfg["nguong_giong_level_ke"]:
            out.append((CANH_BAO, vt, f"{a.level} và {b.level} giống nhau {s:.0%} (ngưỡng "
                                      f"{cfg['nguong_giong_level_ke']:.0%}) → có thể chồng lấn"))
    return out


def kiem_tra_cheo(moi: list[NangLuc], mau: list[NangLuc], cfg: dict) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    nguong = cfg["nguong_giong_nang_luc_khac"]

    # Trùng tên trong cùng file (cùng phòng ban; năng lực Chuyên môn dùng chung được xuất hiện ở nhiều phòng)
    da_thay: dict[tuple[str, str], NangLuc] = {}
    for nl in moi:
        k = (key(nl.phong_ban or ""), key(nl.ten))
        if k in da_thay:
            out.append((LOI, nl.ten, f"Trùng tên với năng lực ở bản ghi {da_thay[k].dong}"))
        else:
            da_thay[k] = nl

    # Năng lực Chuyên môn không được trùng tên năng lực Cốt lõi
    nhom_cl = key(cfg.get("nhom_cot_loi", "NL Cốt lõi"))
    cot_loi = {key(nl.ten): nl for nl in moi + mau if key(nl.nhom).startswith(nhom_cl)}
    for nl in moi:
        if not key(nl.nhom).startswith(nhom_cl) and key(nl.ten) in cot_loi:
            out.append((LOI, nl.ten, f"Trùng tên năng lực Cốt lõi (bản ghi {cot_loi[key(nl.ten)].dong}, {cot_loi[key(nl.ten)].nguon}). Năng lực Chuyên môn không được trùng Cốt lõi"))

    # So với bộ mẫu: trùng tên / tên gần giống
    for nl in moi:
        for m in mau:
            if key(nl.ten) == key(m.ten):
                if not (key(nl.nhom).startswith(nhom_cl) != key(m.nhom).startswith(nhom_cl)):
                    out.append((LOI, nl.ten, f"Đã có trong bộ mẫu ({m.nguon})"))
            else:
                s = jaccard(nl.ten, m.ten)
                if s >= 0.5:
                    out.append((CANH_BAO, nl.ten, f"Tên gần giống '{m.ten}' ({m.nguon}), kiểm tra có trùng ý không"))

    # Lặp khuôn: cùng level giống năng lực khác (trong file + bộ mẫu)
    doi_chieu = [(nl, "trong file") for nl in moi] + [(m, m.nguon) for m in mau]
    for i, nl in enumerate(moi):
        for j, (khac, nguon) in enumerate(doi_chieu):
            if khac is nl or (nguon == "trong file" and j < i) or key(khac.ten) == key(nl.ten):
                continue
            for a in nl.levels:
                for b in khac.levels:
                    if key(a.level) != key(b.level) or not a.bieu_hien or not b.bieu_hien:
                        continue
                    s = jaccard(a.bieu_hien, b.bieu_hien)
                    if s > nguong:
                        out.append((CANH_BAO, f"{nl.ten} · {a.level}",
                                    f"Giống '{khac.ten}' ({nguon}) {s:.0%} → có thể lặp khuôn"))
    return out


# ---------- báo cáo ----------

def bao_cao(path: Path, kq: KetQuaDoc, van_de: list[tuple[str, str, str]], so_mau: int) -> str:
    loi = [v for v in van_de if v[0] == LOI]
    cb = [v for v in van_de if v[0] == CANH_BAO]
    lines = [f"# Báo cáo kiểm tra: {path.name}", ""]
    lines.append(f"- Số năng lực: **{len(kq.nang_luc)}**")
    if so_mau:
        lines.append(f"- Đối chiếu với bộ mẫu: {so_mau} năng lực")
    lines.append(f"- **{len(loi)} lỗi**, **{len(cb)} cảnh báo**")
    if kq.so_dong_bo_qua:
        lines.append(f"- Bỏ qua {kq.so_dong_bo_qua} dòng không có Tên và Level (ví dụ dòng tiêu chuẩn hành vi)")
    if kq.cot_thua:
        lines.append(f"- Cột thừa (không kiểm tra): {', '.join(kq.cot_thua)}")
    lines.append("")
    lines.append("**Kết luận:** " + ("Chưa đạt, cần sửa lỗi." if loi else
                                    ("Đạt cấu trúc; người duyệt xem các cảnh báo." if cb else "Đạt, không có cảnh báo.")))
    lines.append("")

    if kq.nang_luc:
        lines += ["## Tổng hợp theo năng lực", "", "| Năng lực | Lỗi | Cảnh báo |", "|---|---|---|"]
        def thuoc(vt: str, ten: str) -> bool:
            return vt == ten or vt.startswith(ten + " ·")

        for nl in kq.nang_luc:
            l = sum(1 for v in van_de if v[0] == LOI and thuoc(v[1], nl.ten))
            c = sum(1 for v in van_de if v[0] == CANH_BAO and thuoc(v[1], nl.ten))
            lines.append(f"| {nl.ten} | {l} | {c} |")
        lines.append("")

    for ten_muc, ds in (("Lỗi (bắt buộc sửa)", loi), ("Cảnh báo (🚩 người duyệt xem)", cb)):
        if ds:
            lines += [f"## {ten_muc}", ""]
            lines += [f"- **{vt}**: {nd}" for _, vt, nd in ds]
            lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm tra file khung năng lực 6 cột.")
    ap.add_argument("file", type=Path, help="File CSV cần kiểm tra")
    ap.add_argument("--mau", type=Path, action="append", default=[],
                    help="File bộ mẫu để đối chiếu trùng tên / lặp khuôn (dùng nhiều lần được)")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="File quy tắc JSON")
    ap.add_argument("--out", type=Path, help="Ghi báo cáo ra file .md thay vì in ra màn hình")
    args = ap.parse_args(argv)

    try:
        cfg = json.loads(args.config.read_text(encoding="utf-8"))
        kq = doc_file(args.file, cfg)
        mau: list[NangLuc] = []
        for p in args.mau:
            mau += doc_file(p, cfg).nang_luc
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, csv.Error) as e:
        print(f"Không đọc được file: {e}", file=sys.stderr)
        return 2

    van_de = list(kq.van_de)
    for nl in kq.nang_luc:
        van_de += kiem_tra_nang_luc(nl, cfg)
    van_de += kiem_tra_cheo(kq.nang_luc, mau, cfg)

    text = bao_cao(args.file, kq, van_de, len(mau))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"Đã ghi báo cáo: {args.out}")
    else:
        print(text)
    return 1 if any(v[0] == LOI for v in van_de) else 0


if __name__ == "__main__":
    sys.exit(main())
