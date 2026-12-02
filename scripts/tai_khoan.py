#!/usr/bin/env python3
"""Quản lý tài khoản KNL trên máy chủ (không cần mở web).

  python3 scripts/tai_khoan.py them <ten> [--vai admin|user] [--ten-hien-thi "Nguyễn A"]
  python3 scripts/tai_khoan.py ds
  python3 scripts/tai_khoan.py dat-lai <ten>      # sinh mật khẩu tạm mới
  python3 scripts/tai_khoan.py khoa <ten> | mo <ten> | xoa <ten>

Mật khẩu tạm in ra một lần duy nhất. Người dùng bị buộc đổi mật khẩu ở lần đăng nhập đầu.
"""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knl_auth as auth  # noqa: E402
from server import load_dotenv  # noqa: E402

load_dotenv()  # đọc .env để dùng cùng nơi lưu dữ liệu với máy chủ (Supabase nếu có)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("them")
    add.add_argument("ten")
    add.add_argument("--vai", choices=auth.ROLES, default="user")
    add.add_argument("--ten-hien-thi", default="")
    add.add_argument("--nhap-mat-khau", action="store_true", help="tự gõ mật khẩu thay vì sinh ngẫu nhiên")
    sub.add_parser("ds")
    for name in ("dat-lai", "khoa", "mo", "xoa"):
        sub.add_parser(name).add_argument("ten")
    args = ap.parse_args()

    try:
        if args.cmd == "them":
            pw = None
            if args.nhap_mat_khau:
                pw = getpass.getpass("Mật khẩu: ")
                if pw != getpass.getpass("Nhập lại: "):
                    print("Hai lần nhập không khớp.")
                    return 1
            user, temp = auth.create_user(args.ten, args.ten_hien_thi or args.ten, args.vai, pw)
            print(f"Đã tạo '{user['username']}' ({user['role']}).")
            print(f"Mật khẩu tạm (chỉ hiện một lần): {temp}")
        elif args.cmd == "ds":
            for u in auth.list_users():
                flags = ("khóa " if u["disabled"] else "") + ("chờ đổi mật khẩu" if u["mustChange"] else "")
                print(f"{u['username']:<20} {u['role']:<6} {u['name']}  {flags}".rstrip())
        elif args.cmd == "dat-lai":
            print(f"Mật khẩu tạm mới (chỉ hiện một lần): {auth.reset_password(args.ten.lower())}")
        elif args.cmd in ("khoa", "mo"):
            auth.update_user(args.ten.lower(), disabled=args.cmd == "khoa")
            print("Xong.")
        elif args.cmd == "xoa":
            auth.delete_user(args.ten.lower())
            print("Đã xóa.")
    except auth.AuthError as exc:
        print(f"Lỗi: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
