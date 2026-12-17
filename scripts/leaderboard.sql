-- Cited By daily leaderboard. Paste into Supabase: SQL Editor -> New query -> Run.
-- One row per player per day. Players can add their own score once; nobody can read player ids.
create table if not exists daily_scores (
  day date not null,
  player uuid not null,
  name text not null default 'Anonymous researcher' check (char_length(name) between 1 and 24),
  score int not null check (score between 0 and 10),
  ms int not null check (ms between 5000 and 3600000),
  calls text not null check (calls ~ '^[01]{10}$'),
  created_at timestamptz not null default now(),
  primary key (day, player),
  check (score = length(replace(calls, '0', ''))),
  check (day between current_date - 1 and current_date + 1)
);
alter table daily_scores enable row level security;
drop policy if exists "add own score" on daily_scores;
create policy "add own score" on daily_scores for insert to anon with check (true);
grant insert on table public.daily_scores to anon;  -- new Supabase projects do not grant this by default
-- no select/update/delete policies: reads go through the functions below

create or replace function daily_board(d date, p uuid) returns json
language sql stable security definer set search_path = public as $$
  with s as (
    select *, rank() over (order by score desc, ms asc) as r from daily_scores where day = d
  )
  select json_build_object(
    'n', (select count(*) from s),
    'dist', (select json_agg(coalesce(x.c, 0) order by g) from generate_series(0, 10) g
             left join (select score, count(*) c from s group by score) x on x.score = g),
    'calls', (select json_agg((select count(*) from s where substr(calls, i, 1) = '1') order by i)
              from generate_series(1, 10) i),
    'top', (select coalesce(json_agg(json_build_object('r', r, 'name', name, 'score', score, 'ms', ms, 'me', player = p) order by r, ms), '[]')
            from (select * from s order by r, ms limit 10) t),
    'me', (select json_build_object('r', r, 'score', score, 'ms', ms,
                  'below', (select count(*) from s s2 where s2.r > s.r)) from s where player = p)
  );
$$;

create or replace function set_name(d date, p uuid, n text) returns void
language sql security definer set search_path = public as $$
  update daily_scores set name = left(coalesce(nullif(trim(n), ''), 'Anonymous researcher'), 24)
  where day = d and player = p;
$$;

revoke all on function daily_board(date, uuid) from public;
revoke all on function set_name(date, uuid, text) from public;
grant execute on function daily_board(date, uuid) to anon;
grant execute on function set_name(date, uuid, text) to anon;
