-- Install with the private bank via build-install.mjs.
begin;
set local lock_timeout='3s';
create schema if not exists joulu;
revoke all on schema joulu from public, anon, authenticated;
create table if not exists joulu.cards_v2 (
  quiz text not null default 'christmas',
  n integer not null check(n>0),
  primary key(quiz,n),
  card jsonb not null check (
    (card->>'correct')::integer between 0 and 3
    and jsonb_array_length(card#>'{fi,choices}')=4
    and jsonb_array_length(card#>'{en,choices}')=4
  )
);
create table if not exists joulu.rooms_v2 (
  id uuid primary key default gen_random_uuid(),
  code text unique not null check(code ~ '^[0-9]{6}$'),
  stage text not null default 'lobby' check(stage in ('lobby','question','reveal','final','empty')),
  quiz text not null default 'christmas',
  total integer not null default 15 check(total>0),
  n integer not null default 0 check(n between 0 and total),
  expires timestamptz not null default now() + interval '6 hours'
);
-- Upgrade existing single-quiz installations without replacing cards or open games.
do $$ begin
  if not exists(select from pg_attribute where attrelid='joulu.cards_v2'::regclass
                and attname='quiz' and not attisdropped) then
    alter table joulu.cards_v2 add column quiz text not null default 'christmas',
      drop constraint cards_v2_pkey, drop constraint cards_v2_n_check,
      add primary key(quiz,n), add check(n>0);
    alter table joulu.rooms_v2 add column quiz text not null default 'christmas',
      add column total integer not null default 15 check(total>0),
      drop constraint rooms_v2_n_check, add check(n between 0 and total);
  end if;
end $$;
create index if not exists room_expiry on joulu.rooms_v2(expires);

-- A single membership per identity. Only the host has a null name.
create table if not exists joulu.members_v2 (
  uid uuid primary key,
  room_id uuid not null references joulu.rooms_v2(id) on delete cascade,
  id uuid unique not null default gen_random_uuid(),
  name text check (char_length(name) between 1 and 24),
  approved boolean not null default false,
  score integer not null default 0,
  choice integer check(choice between 0 and 3),
  skipped boolean not null default false,
  seen timestamptz not null default now(),
  joined timestamptz not null default now()
);
create unique index if not exists room_host on joulu.members_v2(room_id) where name is null;
create unique index if not exists room_names on joulu.members_v2(room_id,lower(name));
create table if not exists joulu.attempts_v2 (
  uid uuid not null, action text not null, stamp timestamptz not null default clock_timestamp()
);
create index if not exists attempt_owner on joulu.attempts_v2(uid,action,stamp);
create index if not exists attempt_expiry on joulu.attempts_v2(stamp);
create table if not exists joulu.settings_v2 (
  singleton boolean primary key default true check(singleton),
  enabled boolean not null default true
);
insert into joulu.settings_v2 default values on conflict do nothing;
alter table joulu.cards_v2 enable row level security;
alter table joulu.rooms_v2 enable row level security;
alter table joulu.members_v2 enable row level security;
alter table joulu.attempts_v2 enable row level security;
alter table joulu.settings_v2 enable row level security;
revoke all on joulu.cards_v2, joulu.rooms_v2, joulu.members_v2, joulu.attempts_v2, joulu.settings_v2
  from public, anon, authenticated;

-- Realtime carries only a per-user invalidation. Membership and answers stay private.
create table if not exists public.joulu_signal_v2 (
  recipient uuid primary key, changed_at timestamptz not null default clock_timestamp()
);
alter table public.joulu_signal_v2 enable row level security;
revoke all on public.joulu_signal_v2 from public, anon, authenticated;
grant select on public.joulu_signal_v2 to authenticated;
drop policy if exists own_signal_v2 on public.joulu_signal_v2;
create policy own_signal_v2 on public.joulu_signal_v2 for select to authenticated
  using (recipient=(select auth.uid()));
do $$ begin
  if exists(select from pg_publication where pubname='supabase_realtime') and not exists
    (select from pg_publication_tables where pubname='supabase_realtime' and schemaname='public' and tablename='joulu_signal_v2')
  then alter publication supabase_realtime add table public.joulu_signal_v2; end if;
end $$;

-- Shared capacity and private daily totals across all quizzes.
alter table joulu.rooms_v2 add column if not exists lobby_until timestamptz not null
  default now()+interval '30 minutes';
create or replace function joulu.open_v2(r joulu.rooms_v2) returns boolean
language sql stable set search_path=pg_catalog,pg_temp as $$
  select r.expires>now() and (r.stage<>'lobby' or r.lobby_until>now())
$$;
revoke all on function joulu.open_v2(joulu.rooms_v2) from public, anon, authenticated;

create table if not exists joulu.usage_v2 (
  day_utc date not null, event text not null, amount bigint not null,
  primary key(day_utc,event)
);
alter table joulu.usage_v2 enable row level security;
revoke all on joulu.usage_v2 from public, anon, authenticated;
create or replace function joulu.count_v2(metric text, delta integer default 1) returns void
language sql set search_path=pg_catalog,joulu,pg_temp as $$
  insert into usage_v2(day_utc,event,amount) values((now() at time zone 'UTC')::date,metric,delta)
  on conflict(day_utc,event) do update set amount=usage_v2.amount+excluded.amount
$$;
revoke all on function joulu.count_v2(text,integer) from public, anon, authenticated;

-- Called on new games and by daily maintenance.
create or replace function joulu.cleanup_v2() returns void
language plpgsql set search_path=pg_catalog,joulu,pg_temp as $$
begin
  delete from rooms_v2 where id in
    (select g.id from rooms_v2 g where not open_v2(g) order by g.id for update skip locked);
  delete from attempts_v2 where stamp < now()-interval '1 minute';
  delete from public.joulu_signal_v2 where changed_at < now()-interval '6 hours'
    and not exists (select from members_v2 where uid=recipient);
end;
$$;
revoke all on function joulu.cleanup_v2() from public, anon, authenticated;

create or replace function public.joulupeli_v2_ready() returns boolean
language sql stable security definer set search_path=pg_catalog,joulu,pg_temp as $$
  select exists(select from settings_v2 where enabled) and (select count(*)=15 from cards_v2 where quiz='christmas')
$$;
revoke all on function public.joulupeli_v2_ready() from public;
grant execute on function public.joulupeli_v2_ready() to anon,authenticated;

create or replace function public.joulupeli_v2(act text, args jsonb default '{}')
returns jsonb language plpgsql security definer set search_path=pg_catalog,joulu,pg_temp
as $$
declare
  u uuid := auth.uid();
  r rooms_v2;
  me members_v2;
  host boolean;
  target uuid;
  requested text := coalesce(args->>'quiz','christmas');
  question_count integer;
  team_name text;
  picked integer;
  q jsonb;
  item jsonb;
  roster jsonb;
  changed boolean := false;
  all_devices boolean := false;
  leaving boolean := false;
  home constant jsonb := '{"stage":"home"}';
begin
  if u is null then raise exception 'AUTH'; end if;
  if act is null or act not in ('state','create','join','approve','remove','skip','start','next','lock','leave','close') then
    raise exception 'INVALID';
  end if;

  -- Two tabs sharing one session must not create two rooms or occupy two roles.
  if act in ('create','join') then
    perform pg_advisory_xact_lock(hashtextextended(u::text, 938));
    if exists(select from members_v2 m join rooms_v2 g on g.id=m.room_id
              where m.uid=u and open_v2(g)) then
      act:='state';
    else
      if (select count(*) from attempts_v2 where uid=u and action=act and stamp>now()-interval '1 minute')
          >= (case when act='create' then 4 else 8 end) then
        return '{"error":"LIMIT"}'::jsonb;
      end if;
      insert into attempts_v2(uid,action) values(u,act);
      delete from rooms_v2 g where not open_v2(g) and id=(select room_id from members_v2 where uid=u);
    end if;
  end if;

  if act='create' then
    -- Only a complete, server-installed bank may create rooms. Existing links default to Christmas.
    select count(*) into question_count from cards_v2 where quiz=requested
      having min(n)=1 and max(n)=count(*);
    if question_count is null or not exists(select from settings_v2 where enabled) then
      return '{"error":"PAUSED"}'::jsonb;
    end if;
    -- Serialize only room creation so simultaneous hosts cannot take the last slot twice.
    perform pg_advisory_xact_lock(938,20);
    perform cleanup_v2();
    if (select count(*) from rooms_v2 g where open_v2(g))>=20 then
      perform count_v2('room_limit');
      return '{"error":"CAPACITY"}'::jsonb;
    end if;
    for i in 1..12 loop
      insert into rooms_v2(quiz,total,code) values(requested,question_count,(100000+floor(random()*900000)::integer)::text)
        on conflict(code) do nothing returning * into r;
      exit when found;
    end loop;
    if r.id is null then return '{"error":"BUSY"}'::jsonb; end if;
    insert into members_v2(uid,room_id) values(u,r.id);
    perform count_v2('created');
  elsif act='join' then
    select * into r from rooms_v2
      where code=args->>'code' and quiz=requested and stage='lobby' and open_v2(rooms_v2) for update;
    if not found then return '{"error":"CODE"}'::jsonb; end if;
    team_name:=trim(regexp_replace(args->>'name','[[:space:]]+',' ','g'));
    if team_name is null or char_length(team_name) not between 1 and 24 or team_name ~ '[[:cntrl:]]' then
      return '{"error":"NAME"}'::jsonb;
    end if;
    if (select count(*) from members_v2 where room_id=r.id and name is not null)>=8 then
      perform count_v2('team_limit');
      return '{"error":"FULL"}'::jsonb;
    end if;
    insert into members_v2(uid,room_id,name) values(u,r.id,team_name) on conflict do nothing;
    if not found then return '{"error":"TAKEN"}'::jsonb; end if;
    perform count_v2('joined');
    changed:=true;
  else
    -- Serialise only this room, including concurrent final answers.
    select * into r from rooms_v2
      where id=(select room_id from members_v2 where uid=u) and open_v2(rooms_v2) for update;
    if not found then return home; end if;
    if act<>'state' and (args->>'room') is distinct from r.id::text then raise exception 'STALE'; end if;
  end if;

  select * into me from members_v2 where uid=u and room_id=r.id;
  if not found then return home; end if;
  host:=me.name is null;
  if act in ('create','join') then
    insert into public.joulu_signal_v2(recipient) values(u) on conflict(recipient)
      do update set changed_at=clock_timestamp();
  end if;
  if not host and act not in ('state','join','lock','leave') then raise exception 'HOST'; end if;

  if act='close' then
    update public.joulu_signal_v2 set changed_at=clock_timestamp()
      where recipient in (select uid from members_v2 where room_id=r.id);
    delete from rooms_v2 where id=r.id;
    return home || jsonb_build_object('total',r.total);
  elsif act='leave' then
    if host then raise exception 'INVALID'; end if;
    delete from members_v2 where uid=u and room_id=r.id;
    leaving:=true;
    changed:=true;
    all_devices:=me.approved;
    if r.stage<>'lobby' and not exists(select from members_v2 where room_id=r.id and approved) then
      r.stage:='empty';
    end if;
  elsif act in ('approve','remove','skip') then
    target:=(args->>'team')::uuid;
    if act='approve' and r.stage='lobby' then
      update members_v2 set approved=true where room_id=r.id and id=target and name is not null;
    elsif act='remove' and r.stage in ('lobby','question') then
      if r.stage='question' and (select count(*) from members_v2 where room_id=r.id and approved)<=1 then
        raise exception 'LAST';
      end if;
      delete from members_v2 where room_id=r.id and id=target and name is not null;
    elsif act='skip' and r.stage='question' and r.n=(args->>'n')::integer then
      update members_v2 set skipped=true where room_id=r.id and id=target and approved and choice is null;
    else raise exception 'STALE';
    end if;
    if not found then raise exception 'STALE'; end if;
    changed:=true;
    all_devices:=true;
  elsif act='start' then
    if r.stage<>'lobby' then raise exception 'STALE'; end if;
    if not exists(select from members_v2 where room_id=r.id and approved) then raise exception 'APPROVE'; end if;
    delete from members_v2 where room_id=r.id and name is not null and not approved;
    perform count_v2('started');
    r.n:=1; r.stage:='question'; changed:=true; all_devices:=true;
  elsif act='next' then
    if r.stage<>'reveal' or r.n is distinct from (args->>'n')::integer then raise exception 'STALE'; end if;
    if r.n=r.total then
      perform count_v2('finished');
      r.stage:='final';
    else
      update members_v2 set choice=null, skipped=false where room_id=r.id and approved;
      r.n:=r.n+1;
      r.stage:='question';
    end if;
    changed:=true; all_devices:=true;
  elsif act='lock' then
    if not me.approved or me.skipped or r.stage<>'question'
      or r.n is distinct from (args->>'n')::integer or me.choice is not null then
      raise exception 'LOCKED';
    end if;
    picked:=(args->>'choice')::integer;
    if picked is null or picked not between 0 and 3 then raise exception 'PICK'; end if;
    update members_v2 set choice=picked where room_id=r.id and uid=u;
    me.choice:=picked;
    changed:=true;
  end if;

  if not host and not leaving then
    update members_v2 set seen=now() where uid=u and room_id=r.id and seen<now()-interval '4 seconds';
  end if;
  if r.stage in ('question','reveal') then
    select card into strict q from cards_v2 where quiz=r.quiz and n=r.n;
    if r.stage='question' and changed and not exists(
      select from members_v2 where room_id=r.id and approved and not skipped and choice is null
    ) then
      update members_v2 set score=score+1 where room_id=r.id and approved and choice=(q->>'correct')::integer;
      r.stage:='reveal'; all_devices:=true;
    end if;
  end if;
  if changed then
    -- Background sync never extends an idle lobby. The six-hour deadline stays fixed.
    if r.stage='lobby' then
      update rooms_v2 set lobby_until=least(expires,now()+interval '30 minutes') where id=r.id;
    else
      update rooms_v2 set stage=r.stage,n=r.n where id=r.id and (stage<>r.stage or n<>r.n);
    end if;
    -- For pending requests and intermediate locks only the host needs an update.
    update public.joulu_signal_v2 set changed_at=clock_timestamp()
      where recipient in (select uid from members_v2 where room_id=r.id and (all_devices or name is null))
      and recipient<>u;
  end if;
  if leaving then return home; end if;
  if not host and not me.approved then
    return jsonb_build_object('stage','pending','room',r.id,'quiz',r.quiz,'name',me.name);
  end if;
  if r.stage in ('question','reveal') then
    select jsonb_object_agg(lang,jsonb_build_object(
      'title',q->lang->'title','choices',q->lang->'choices'
    )) into item from unnest(array['fi','en']) as lang;
    if r.stage='reveal' then
      item:=q;
      if not host then item:=item #- '{fi,cue}' #- '{en,cue}'; end if;
    end if;
  end if;
  select coalesce(jsonb_agg(jsonb_build_object(
    'id',id,'name',name,'approved',approved,'score',score,'skipped',skipped,
    'locked',choice is not null,'offline',host and seen<now()-interval '22 seconds',
    'won',case when r.stage='reveal' then choice=(q->>'correct')::integer end
  ) order by joined,id),'[]'::jsonb) into roster from members_v2
    where room_id=r.id and name is not null and (approved or host);
  return jsonb_build_object('host',host,'room',r.id,'stage',r.stage,'n',r.n,'card',item,'total',r.total,'quiz',r.quiz,
    'code',case when host and r.stage='lobby' then r.code end,'teams',roster,
    'me',me.id,'choice',me.choice);
end;
$$;
revoke all on function public.joulupeli_v2(text,jsonb) from public,anon;
grant execute on function public.joulupeli_v2(text,jsonb) to authenticated;
-- Supabase-only maintenance. No public RPC and no access from either browser role.
create or replace function joulu.daily_v2() returns void
language plpgsql set search_path=pg_catalog,joulu,pg_temp as $$
declare
  cutoff timestamptz := now()-interval '30 days';
  removed integer;
begin
  perform cleanup_v2();
  -- Preserve permanent accounts, recently refreshed sessions and any current player.
  delete from auth.users u
    where u.is_anonymous is true
      and greatest(u.created_at,u.updated_at,u.last_sign_in_at)<cutoff
      and not exists(select from auth.sessions s where s.user_id=u.id and
        greatest(s.created_at,s.updated_at,s.refreshed_at at time zone 'UTC')>=cutoff)
      and not exists(select from members_v2 m where m.uid=u.id)
      and not exists(select from attempts_v2 a where a.uid=u.id)
      and not exists(select from public.joulu_signal_v2 s where s.recipient=u.id);
  get diagnostics removed = row_count;
  perform count_v2('anonymous_removed',removed);
  delete from usage_v2 where day_utc < (now() at time zone 'UTC')::date - 90;
end;
$$;
revoke all on function joulu.daily_v2() from public, anon, authenticated;

-- The in-memory practice server has no Supabase Auth or scheduler.
do $setup$ begin
  if to_regclass('auth.users') is not null and exists(select from pg_available_extensions where name='pg_cron') then
    create extension if not exists pg_cron;
    perform cron.schedule('bible-quiz-maintenance','15 3 * * *','select joulu.daily_v2()');
  end if;
end $setup$;
-- PRIVATE_BANK
notify pgrst, 'reload schema';
commit;
