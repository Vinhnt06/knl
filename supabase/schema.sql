-- Chạy một lần trong Supabase: SQL Editor → New query → dán → Run.
-- Bảng chứa 3 dòng: users (tài khoản), sessions (phiên đăng nhập), state (nguồn, khung, quy tắc).
create table if not exists public.knl_store (
  key text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now()
);

-- Bật khóa dòng và KHÔNG tạo policy nào: khóa "anon" công khai không đọc được gì.
-- Chỉ máy chủ KNL (dùng khóa service_role bí mật) đọc và ghi được.
alter table public.knl_store enable row level security;
