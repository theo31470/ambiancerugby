-- Étapes à faire APRÈS la restauration des données (lancé par migrer.sh finaliser).
-- Variables psql attendues : sync_secret, shop_secret.
-- Index de recherche de joueurs par nom (l'extension pg_trgm doit exister avant)
CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA extensions;
CREATE INDEX IF NOT EXISTS players_name_trgm ON public.players USING gin (((first_name || ' '::text) || last_name) extensions.gin_trgm_ops);
\set ON_ERROR_STOP on

-- 1. Délais d'attente des rôles de l'API (protègent la base d'une requête lourde)
alter role anon set statement_timeout = '3s';
alter role authenticated set statement_timeout = '8s';
alter role authenticator set statement_timeout = '8s';
alter role authenticator set lock_timeout = '8s';

-- 2. Création automatique du profil à l'inscription
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- 3. Temps réel : les tables suivies par le site
do $$
declare t text;
begin
  if not exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    create publication supabase_realtime;
  end if;
  foreach t in array array['matches', 'match_events', 'notifications'] loop
    if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = t) then
      execute format('alter publication supabase_realtime add table public.%I', t);
    end if;
  end loop;
end $$;

-- 4. Stockage : les deux dossiers du site et leurs règles
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values
  ('media', 'media', true, 5242880, '{image/jpeg,image/png,image/webp,image/avif,image/gif}'),
  ('sav', 'sav', false, 8388608, '{image/jpeg,image/png,image/webp,image/heic,image/heif}')
on conflict (id) do update set public = excluded.public, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists media_avatar_delete on storage.objects;
drop policy if exists media_avatar_insert on storage.objects;
drop policy if exists media_avatar_update on storage.objects;
drop policy if exists media_staff_delete on storage.objects;
drop policy if exists media_staff_insert on storage.objects;
drop policy if exists media_staff_update on storage.objects;
create policy media_avatar_delete on storage.objects for delete to authenticated
  using (bucket_id = 'media' and (storage.foldername(name))[1] = 'avatars' and (storage.foldername(name))[2] = (select auth.uid())::text);
create policy media_avatar_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'media' and (storage.foldername(name))[1] = 'avatars' and (storage.foldername(name))[2] = (select auth.uid())::text);
create policy media_avatar_update on storage.objects for update to authenticated
  using (bucket_id = 'media' and (storage.foldername(name))[1] = 'avatars' and (storage.foldername(name))[2] = (select auth.uid())::text);
create policy media_staff_delete on storage.objects for delete to authenticated
  using (bucket_id = 'media' and (select public.is_staff()));
create policy media_staff_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'media' and (select public.is_staff()));
create policy media_staff_update on storage.objects for update to authenticated
  using (bucket_id = 'media' and (select public.is_staff()));

-- 5. Secrets partagés (nouveaux, propres à ce serveur)
delete from vault.secrets where name in ('sync_secret', 'shop_secret');
select vault.create_secret(:'sync_secret', 'sync_secret', 'Secret partagé entre pg_cron, les fonctions et le site');
select vault.create_secret(:'shop_secret', 'shop_secret', 'Écritures boutique depuis le site');

-- 6. Adresses : les appels de la base visent maintenant les conteneurs du serveur
do $$
declare f text; def text; nouveau text;
begin
  foreach f in array array['call_sync','call_effectifs','lnr_diag','call_diffuseurs','call_effectifs_lnr','call_feuilles','call_simulations','envoyer_push'] loop
    def := pg_get_functiondef(('public.' || f)::regproc);
    nouveau := replace(def, 'https://wsgetpnrloqrsvootoml.supabase.co/functions/v1/sync', 'http://fn-sync:8000/');
    nouveau := replace(nouveau, 'https://wsgetpnrloqrsvootoml.supabase.co/functions/v1/effectifs', 'http://fn-effectifs:8000/');
    nouveau := replace(nouveau, 'https://wsgetpnrloqrsvootoml.supabase.co/functions/v1/lnr-diag', 'http://fn-sync:8000/lnr-diag');
    nouveau := replace(nouveau, 'https://ambiance-rugby.fr/api/', 'http://app:3000/api/');
    if nouveau is distinct from def then execute nouveau; end if;
  end loop;
end $$;

-- 7. Tâches planifiées (toutes créées ARRÊTÉES : on les allume avec migrer.sh taches)
do $$
declare j record;
begin
  for j in select jobid from cron.job loop perform cron.unschedule(j.jobid); end loop;
end $$;
select cron.schedule(n, s, c) from (values
  ('as-daily', '15 3 * * *', $c$ select public.call_sync('daily') $c$),
  ('as-live', '* * * * *', $c$ select public.maybe_sync_live() $c$),
  ('as-catchup', '45 */3 * * *', $c$ select public.maybe_sync_catchup() $c$),
  ('as-stats', '*/4 3-6 * * *', $c$ select public.maybe_sync_stats() $c$),
  ('clubs-depuis-matchs', '35 4 * * *', $c$select public.clubs_depuis_matchs()$c$),
  ('diffuseurs', '23 5,11,17,23 * * *', $c$select public.call_diffuseurs()$c$),
  ('effectifs-carriere', '27 * * * *', $c$select public.maybe_sync_carrieres()$c$),
  ('effectifs-enrich', '12 * * * *', $c$select public.maybe_enrich_players()$c$),
  ('effectifs-lnr', '17 4 * * *', $c$select public.call_effectifs_lnr()$c$),
  ('effectifs-squads', '42 * * * *', $c$select public.maybe_sync_squads()$c$),
  ('feuilles-espn', '*/2 * * * *', $c$select public.maybe_call_feuilles()$c$),
  ('fusion-doublons-surs', '40 5 * * *', $c$select public.fusionner_doublons_surs()$c$),
  ('grades-supporters', '17 4 * * *', $c$select public.maj_grades()$c$),
  ('normes-postes', '41 3 * * 1', $c$select public.recalculer_normes_postes()$c$),
  ('notes-joueurs', '7 * * * *', $c$select public.noter_en_attente(300)$c$),
  ('rappels-renouvellement', '40 9 * * *', $c$select net.http_post(url := 'http://app:3000/api/abonnement/rappels', headers := jsonb_build_object('Content-Type','application/json','x-sync-secret',(select decrypted_secret from vault.decrypted_secrets where name='sync_secret')), body := '{}'::jsonb)$c$),
  ('rugby-ratings', '*/15 * * * *', $c$ select public.recompute_ratings_if_needed() $c$),
  ('simulations-quotidiennes', '10 5 * * *', $c$select public.call_simulations()$c$),
  ('vider-actions', '*/5 * * * *', $c$select public.vider_actions_en_attente()$c$),
  ('purge-journal-cron', '30 3 * * *', $c$delete from cron.job_run_details where end_time < now() - interval '3 days'$c$)
) as t(n, s, c);
select cron.alter_job(jobid, active := false) from cron.job;

select 'Étape finale terminée : ' || count(*) || ' tâches planifiées (arrêtées)' as resultat from cron.job;
