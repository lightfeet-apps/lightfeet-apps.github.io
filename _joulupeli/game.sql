-- Run in a dedicated Supabase project. No solutions or secrets in this file.
begin;
create schema if not exists joulu;
revoke all on schema joulu from public, anon, authenticated;
create table if not exists joulu.owner (id uuid primary key);
create table if not exists joulu.questions (
  n int primary key check (n between 1 and 15),
  card jsonb not null
);
-- One game at a time. The room row serializes all changes, including the final lock.
create table if not exists joulu.room (
  singleton boolean primary key default true check(singleton),
  id uuid not null default gen_random_uuid(),
  code text not null,
  stage text not null default 'lobby',
  n int not null default 0,
  expires timestamptz not null default now() + interval '6 hours'
);
create table if not exists joulu.teams (
  user_id uuid primary key, id uuid unique not null default gen_random_uuid(),
  name text not null, approved boolean not null default false,
  score int not null default 0, choice int,
  skipped boolean not null default false, seen timestamptz not null default now(),
  joined timestamptz not null default now()
);
alter table joulu.teams drop constraint if exists teams_choice_check;
alter table joulu.teams add constraint teams_choice_check check(choice between 0 and 3);
create unique index if not exists team_name on joulu.teams (lower(name));
create table if not exists joulu.attempts (uid uuid, stamp timestamptz default now());
-- Realtime broadcasts a change notification only. All data is read via the gated RPC.
create table if not exists public.joulu_signal (recipient uuid primary key, tick bigint not null default 1);
alter table public.joulu_signal enable row level security;
revoke all on public.joulu_signal from public, anon, authenticated;
grant select on public.joulu_signal to authenticated;
drop policy if exists own_signal on public.joulu_signal;
create policy own_signal on public.joulu_signal for select to authenticated using (recipient = (select auth.uid()));
do $$ begin
  if exists(select from pg_publication where pubname='supabase_realtime') and not exists
    (select from pg_publication_tables where pubname='supabase_realtime' and schemaname='public' and tablename='joulu_signal')
  then alter publication supabase_realtime add table public.joulu_signal;
  end if;
end $$;

create or replace function public.joulupeli(act text, args jsonb default '{}')
returns jsonb language plpgsql security definer set search_path = pg_catalog, joulu
as $$
declare
  u uuid := auth.uid();
  host boolean := exists(select from owner where id=u);
  r room;
  me teams;
  target uuid;
  q jsonb;
  item jsonb;
  roster jsonb;
  team_name text;
  picked int;
  total constant int := 15;
  changed boolean := false;
begin
  if u is null then raise exception 'Kirjaudu uudelleen.'; end if;
  if act='status' then return jsonb_build_object('host',host); end if;
  if not host and act not in ('join','state','lock','leave') then
    raise exception 'Vain pelinvetäjä voi tehdä tämän.';
  end if;
  if act='create' then
    if not host then raise exception 'Ei oikeutta.'; end if;
    if (select count(*) from questions where jsonb_array_length(card->'choices')=4) <> total then
      raise exception 'Pelin kysymykset puuttuvat.';
    end if;
    delete from room where expires<=now() or stage='final';
    insert into room(code) values((100000+floor(random()*900000)::int)::text)
      on conflict do nothing;
    if not found then raise exception 'Peli on jo käynnissä.'; end if;
    -- The singleton is locked. Clear entries from before the new lobby opened.
    delete from teams where joined <= clock_timestamp();
    delete from attempts where stamp <= clock_timestamp();
    delete from public.joulu_signal where recipient not in (select id from owner);
    changed:=true;
  end if;
  select * into r from room where expires>now() for update;
  if r.id is null then return jsonb_build_object('stage','home','host',host,'total',total); end if;
  if act not in ('state','create','join') and (args->>'room') is distinct from r.id::text then
    raise exception 'Peli on vaihtunut.';
  end if;
  select * into me from teams where user_id=u;
  if act='join' and not host and me.id is null then
    delete from attempts where stamp < now() - interval '1 minute';
    if (select count(*) from attempts where uid=u)>=8 then
      return '{"error":"Odota minuutti ja yritä uudelleen."}'::jsonb;
    end if;
    insert into attempts(uid) values(u);
    if r.stage<>'lobby' or r.code is distinct from args->>'code' then
      return '{"error":"Tarkista pelikoodi. Liittyminen voi olla suljettu."}'::jsonb;
    end if;
    team_name:=trim(regexp_replace(args->>'name','[[:space:]]+',' ','g'));
    if team_name is null or char_length(team_name) not between 1 and 24
      or team_name ~ '[[:cntrl:]]' then raise exception 'Anna 1–24 merkin nimi.'; end if;
    if (select count(*) from teams)>=24 then raise exception 'Peli on täynnä.'; end if;
    insert into teams(user_id,name) values(u,team_name)
      on conflict do nothing returning * into me;
    if not found then raise exception 'Nimi on jo käytössä. Valitse toinen.'; end if;
    changed:=true;
  end if;
  if not host and me.id is null then return '{"stage":"home","host":false}'::jsonb; end if;
  if act='close' and host then
    update public.joulu_signal set tick=tick+1
      where recipient in (select id from owner union select user_id from teams);
    delete from teams where exists (select from room where id=r.id);
    delete from room where id=r.id;
    return jsonb_build_object('stage','home','host',true,'total',total);
  elsif act='leave' and not me.approved then
    delete from teams where user_id=u;
    update public.joulu_signal set tick=tick+1
      where recipient=u or recipient in (select id from owner);
    return '{"stage":"home","host":false}'::jsonb;
  elsif act in ('approve','remove','skip') then
    target:=(args->>'team')::uuid;
    if act='approve' and r.stage='lobby' then
      update teams set approved=true where id=target;
    elsif act='remove' and r.stage in ('lobby','question') then
      if r.stage='question' and (select count(*) from teams where approved)<=1 then
        raise exception 'Viimeistä tiimiä ei voi poistaa kesken pelin.';
      end if;
      delete from teams where id=target;
    elsif act='skip' and r.stage='question' and r.n=(args->>'n')::int then
      update teams set skipped=true where id=target and approved and choice is null;
    else raise exception 'Tilanne muuttui. Tarkista tiimit.';
    end if;
    changed:=true;
  elsif act='start' and r.stage='lobby' then
    if not exists(select from teams where approved) then raise exception 'Hyväksy ensin tiimi.'; end if;
    delete from teams where not approved;
    r.n:=1; r.stage:='question'; changed:=true;
  elsif act='next' and r.stage='reveal' and r.n=(args->>'n')::int then
    if r.n=total then
      r.stage:='final';
    else
      update teams set choice=null, skipped=false where approved;
      r.n:=r.n+1;
      r.stage:='question';
    end if;
    changed:=true;
  elsif act='lock' then
    if not coalesce(me.approved,false) or me.skipped or r.stage<>'question'
       or r.n is distinct from (args->>'n')::int or me.choice is not null then
      raise exception 'Vastausta ei voi enää muuttaa.';
    end if;
    picked:=(args->>'choice')::int;
    if picked is null or picked<0 or picked>3 then
      raise exception 'Valitse vaihtoehto.';
    end if;
    update teams set choice=picked where user_id=u;
    changed:=true;
  end if;

  if not host then
    update teams set seen=now() where user_id=u and seen<now()-interval '4 seconds';
    select * into me from teams where user_id=u;
  end if;
  if r.n>0 then
    select card into strict q from questions where n=r.n;
  end if;
  if r.stage='question' and not exists(select from teams where approved and not skipped and choice is null) then
    update teams set score=score+1 where approved and choice=(q->>'correct')::int;
    r.stage:='reveal'; changed:=true;
  end if;
  if changed then
    update room set stage=r.stage,n=r.n where id=r.id;
    insert into public.joulu_signal(recipient)
      select id from owner union select user_id from teams
      on conflict(recipient) do nothing;
    update public.joulu_signal set tick=tick+1
      where recipient in (select id from owner union select user_id from teams)
         or recipient=target;
  end if;
  if not host and not me.approved then
    return jsonb_build_object('stage','pending','room',r.id,'name',me.name);
  end if;
  if r.stage in ('question','reveal') then
    item:=jsonb_build_object('title',q->'title','choices',q->'choices');
    if r.stage='reveal' then
      item:=item || jsonb_build_object('correct',q->'correct','why',q->'why','ref',q->'ref','book',q->'book');
      if host and q ? 'cue' then item:=item || jsonb_build_object('cue',q->'cue'); end if;
    end if;
  end if;
  select coalesce(jsonb_agg(jsonb_build_object(
    'id',id,'name',name,'approved',approved,'score',score,'skipped',skipped,
    'locked',choice is not null,'offline',host and seen<now()-interval '22 seconds',
    'won',case when r.stage='reveal' then choice=(q->>'correct')::int end
  ) order by joined,id),'[]'::jsonb) into roster from teams where approved or host;
  return jsonb_build_object('host',host,'room',r.id,'stage',r.stage,'n',r.n,'card',item,'total',total,
    'code',case when host and r.stage='lobby' then r.code end,'teams',roster,
    'me',me.id,'choice',me.choice);
end;
$$;
revoke all on function public.joulupeli(text,jsonb) from public,anon;
grant execute on function public.joulupeli(text,jsonb) to authenticated;
commit;
