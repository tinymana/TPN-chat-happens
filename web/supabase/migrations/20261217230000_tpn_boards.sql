-- The Chat Happens! leaderboard. The studio PC writes it and the website reads it, both through the tpn-board function. Display names and points only, nothing that identifies an account.
create table if not exists public.tpn_boards (
  show text primary key check (show = 'chat'),
  body jsonb not null,
  updated_at timestamptz not null default now()
);
alter table public.tpn_boards enable row level security;
revoke all on public.tpn_boards from anon, authenticated;
-- The show's own row in the list of studio PCs. claim_until is in the past, so no PC can register until it's opened on purpose.
alter table public.tpn_desks drop constraint if exists tpn_desks_show_check;
alter table public.tpn_desks add constraint tpn_desks_show_check check (show in ('linda', 'desire', 'barry', 'chat'));
insert into public.tpn_desks(show, claim_until) values ('chat', now()) on conflict (show) do nothing;
