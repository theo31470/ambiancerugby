-- Extensions utilisées par le site, dans les mêmes schémas que sur Supabase hébergé.
-- Chaque création est protégée : un échec ne doit pas bloquer l'initialisation de la base.
do $$
declare e record;
begin
  for e in select * from (values
    ('pg_trgm', 'extensions'), ('unaccent', 'extensions'), ('pgcrypto', 'extensions'),
    ('uuid-ossp', 'extensions'), ('pg_net', 'extensions'), ('pg_stat_statements', 'extensions')
  ) as t(nom, schema) loop
    begin
      execute format('create extension if not exists %I with schema %I', e.nom, e.schema);
    exception when others then
      raise notice 'extension % non créée : %', e.nom, sqlerrm;
    end;
  end loop;
  begin create extension if not exists pg_cron; exception when others then raise notice 'pg_cron : %', sqlerrm; end;
  begin create extension if not exists supabase_vault with schema vault cascade; exception when others then raise notice 'supabase_vault : %', sqlerrm; end;
end $$;
