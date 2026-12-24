-- Fresh research workspace only. Existing unowned rows are deliberately excluded.
create table public.assessments (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  payload jsonb not null
);
create index assessments_owner_time on public.assessments(owner_id, created_at desc);
alter table public.assessments enable row level security;
revoke all on public.assessments from public, anon, authenticated;
grant select, insert on public.assessments to authenticated;
create policy own_read on public.assessments for select to authenticated
  using (owner_id = auth.uid());
create policy own_write on public.assessments for insert to authenticated
  with check (owner_id = auth.uid());

-- A one-bit readiness probe. No visits, user IDs or table contents are read.
create function public.respira_ready() returns boolean
language sql stable security invoker set search_path = ''
as $$
  select exists (
    select 1 from pg_catalog.pg_class
    where oid = pg_catalog.to_regclass('public.assessments') and relrowsecurity
  );
$$;
revoke all on function public.respira_ready() from public;
grant execute on function public.respira_ready() to anon, authenticated;
