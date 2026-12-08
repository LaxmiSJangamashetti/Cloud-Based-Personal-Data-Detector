begin;

create table if not exists public.app_users (
    id uuid primary key default gen_random_uuid(),
    username text not null unique,
    password_hash text not null,
    failed_attempts integer not null default 0,
    locked_until timestamptz,
    created_at timestamptz not null default now(),
    constraint app_users_username_format
        check (username ~ '^[a-z0-9_.-]{3,30}$')
);

alter table public.scan_reports
    add column if not exists user_id uuid
        references public.app_users (id) on delete cascade;

alter table public.scan_reports
    add column if not exists file_type text not null default 'unknown';

delete from public.scan_reports where user_id is null;

alter table public.scan_reports alter column user_id set not null;

alter table public.scan_reports drop column if exists file_name;
alter table public.scan_reports drop column if exists masked_preview;

do $$
begin
    if not exists (
        select 1 from pg_constraint
        where conname = 'scan_reports_file_type_check'
    ) then
        alter table public.scan_reports
            add constraint scan_reports_file_type_check
            check (file_type in ('txt', 'pdf', 'docx', 'unknown'));
    end if;
end
$$;

create index if not exists scan_reports_user_date_idx
    on public.scan_reports (user_id, scan_date desc);

alter table public.app_users enable row level security;
alter table public.scan_reports enable row level security;

revoke all on table public.app_users from anon, authenticated;
revoke all on table public.scan_reports from anon, authenticated;

commit;

select column_name, data_type
from information_schema.columns
where table_schema = 'public' and table_name = 'scan_reports'
order by ordinal_position;
