-- ═══════════════════════════════════════════════════════════
-- PH — session credits (already applied to the live project)
-- Kept here for reference / rebuilding. Safe to re-read; don't
-- re-run blindly on the live database.
-- ═══════════════════════════════════════════════════════════

-- Codes handed out at each session
create table if not exists public.session_codes (
  code        text primary key check (code ~ '^[A-Z0-9-]{4,24}$'),
  session     text not null,
  label       text,
  expires_at  timestamptz not null,
  active      boolean not null default true,
  created_by  text,
  created_at  timestamptz not null default now()
);

-- One row per person credited
create table if not exists public.contributions (
  id          uuid primary key default gen_random_uuid(),
  session     text not null,
  crew_id     uuid not null,              -- groups one submission (one shoot)
  handle      text not null check (handle ~ '^[a-z0-9._]{1,30}$'),
  role        text not null check (role in ('Model','Photographer','Videographer','Stylist','Hair & MUA','Director','Creative','Assistant','Other')),
  added_by    text not null,
  is_self     boolean not null default false,
  project     text check (char_length(project) <= 80),
  link        text check (char_length(link) <= 300),
  status      text not null default 'pending' check (status in ('pending','approved','rejected')),
  reviewed_by text,
  reviewed_at timestamptz,
  ip_hash     text,
  created_at  timestamptz not null default now()
);
create index if not exists contributions_session_status on public.contributions (session, status);
create index if not exists contributions_crew on public.contributions (crew_id);

alter table public.session_codes enable row level security;
alter table public.contributions enable row level security;

-- Team (Studio Room login) can do everything
create policy "team only" on public.session_codes for all
  using (lower(auth.jwt()->>'email') = 'studio@indiebycinema.com')
  with check (lower(auth.jwt()->>'email') = 'studio@indiebycinema.com');
create policy "team only" on public.contributions for all
  using (lower(auth.jwt()->>'email') = 'studio@indiebycinema.com')
  with check (lower(auth.jwt()->>'email') = 'studio@indiebycinema.com');

-- Public site: approved rows only, safe columns only. Codes never readable.
create policy "public reads approved" on public.contributions for select to anon
  using (status = 'approved');
revoke all on public.session_codes from anon;
revoke all on public.contributions from anon;
grant select (id, session, crew_id, handle, role, added_by, is_self, project, link, created_at)
  on public.contributions to anon;

-- Studio Room live updates
alter publication supabase_realtime add table public.contributions;

-- One push per submission (not per person)
create or replace function public.ph_notify_contributions() returns trigger
language plpgsql security definer set search_path = public as $$
declare r record;
begin
  for r in select session, min(added_by) as added_by, count(*) as n from new_rows group by session loop
    perform net.http_post(
      url := 'https://qpvyrqxnpzvcpbjuwqun.supabase.co/functions/v1/notify',
      headers := jsonb_build_object('Content-Type','application/json','x-ph-secret','<PH_WEBHOOK_SECRET>'),
      body := jsonb_build_object('type','credits','session',r.session,'added_by',r.added_by,'count',r.n)
    );
  end loop;
  return null;
end $$;
revoke execute on function public.ph_notify_contributions() from anon, authenticated, public;
revoke execute on function public.ph_notify_items() from anon, authenticated, public;

create trigger ph_notify_contributions after insert on public.contributions
  referencing new table as new_rows for each statement
  execute function public.ph_notify_contributions();

-- Submissions come in through the `contribute` edge function
-- (checks the code, cleans handles, rate-limits, inserts as pending).
