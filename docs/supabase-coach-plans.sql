-- Ironbook: plans a coach sends to a client (v119).
-- Run once: Supabase -> SQL Editor -> paste everything -> Run. It adds one new table and changes nothing that is already there.
-- It is safe to run it again.

create table if not exists public.coach_plans (
  id uuid primary key,
  coach_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  client_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (kind in ('workout','meal')),
  data jsonb not null check (pg_column_size(data) < 200000),
  off boolean not null default false,
  updated_at timestamptz not null default clock_timestamp()
);
create index if not exists coach_plans_client on public.coach_plans (client_id, coach_id);

-- the server writes the time itself, and a plan never moves to another coach or client
create or replace function public.coach_plans_stamp() returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op = 'UPDATE' and (new.id <> old.id or new.coach_id <> old.coach_id or new.client_id <> old.client_id or new.kind <> old.kind) then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  new.updated_at := clock_timestamp();
  return new;
end $$;
drop trigger if exists coach_plans_stamp on public.coach_plans;
create trigger coach_plans_stamp before insert or update on public.coach_plans for each row execute function public.coach_plans_stamp();

alter table public.coach_plans enable row level security;
revoke all on public.coach_plans from anon, authenticated;
grant select, insert, update on public.coach_plans to authenticated;

-- the coach: own rows, and only for people who are his or her clients now
drop policy if exists "coach reads" on public.coach_plans;
create policy "coach reads" on public.coach_plans for select to authenticated
  using (coach_id = (select auth.uid()));
drop policy if exists "coach adds" on public.coach_plans;
create policy "coach adds" on public.coach_plans for insert to authenticated
  with check (coach_id = (select auth.uid()) and exists (select 1 from public.profiles p where p.id = client_id and p.coach_id = (select auth.uid())));
drop policy if exists "coach changes" on public.coach_plans;
create policy "coach changes" on public.coach_plans for update to authenticated
  using (coach_id = (select auth.uid()))
  with check (coach_id = (select auth.uid()) and exists (select 1 from public.profiles p where p.id = client_id and p.coach_id = (select auth.uid())));

-- the client: only reads, and only what the present coach sent
drop policy if exists "client reads" on public.coach_plans;
create policy "client reads" on public.coach_plans for select to authenticated
  using (client_id = (select auth.uid()) and exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.coach_id = coach_plans.coach_id));

notify pgrst, 'reload schema';
