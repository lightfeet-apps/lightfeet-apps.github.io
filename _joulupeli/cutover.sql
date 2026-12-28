-- Only apply after testing both clients. Existing games must finish before switching.
do $$ begin
  lock table joulu.room in share row exclusive mode;
  if exists(select from joulu.room where expires>now()) then
    raise exception 'An earlier game is active';
  end if;
  if not public.joulupeli_v2_ready() then raise exception 'Quiz v2 is not ready'; end if;
end $$;
create or replace function joulu.check_old_client() returns trigger
  language plpgsql set search_path=pg_catalog,joulu,pg_temp as $$
begin
  if public.joulupeli_v2_ready() then
    raise exception 'Uusi versio on saatavilla. Päivitä pelisivu.';
  end if;
  return new;
end;
$$;
create or replace trigger require_updated_client before insert on joulu.room
  for each row execute function joulu.check_old_client();
