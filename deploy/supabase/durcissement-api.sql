-- Durcissement de l'API publique (api.ambiance-rugby.fr) : retire le droit d'appel anonyme / connecté
-- sur des fonctions internes SECURITY DEFINER. Ces fonctions ne sont appelées que par la base (déclencheurs,
-- tâches pg_cron) ou par le serveur du site avec la clé « service_role » (/api/feuilles) : rien ne change pour le site.
--
-- Risque corrigé : diffuser_notif(...) permettait à n'importe qui (sans compte) d'insérer des notifications
-- au contenu libre pour tous les supporters d'un club via POST /rest/v1/rpc/diffuser_notif.
--
-- À lancer APRÈS une sauvegarde (bash deploy/sauvegarde-base.sh), une seule fois ; relançable sans danger :
--   docker compose --profile base exec -T db psql -U supabase_admin -h localhost -d postgres < supabase/durcissement-api.sql
DO $$
DECLARE
  f text;
  fonctions text[] := ARRAY[
    'public.diffuser_notif(uuid, text, text, text, text)',
    'public.traiter_actions(uuid, boolean)',
    'public.vider_actions_en_attente()',
    'public.appliquer_bonus_offensif(uuid)',
    'public.classer_departage(uuid)'
  ];
BEGIN
  FOREACH f IN ARRAY fonctions LOOP
    IF to_regprocedure(f) IS NULL THEN
      RAISE NOTICE 'absente, ignorée : %', f;
      CONTINUE;
    END IF;
    EXECUTE format('REVOKE EXECUTE ON FUNCTION %s FROM PUBLIC, anon, authenticated', f);
    EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO service_role', f);
    -- les tâches pg_cron peuvent tourner sous le rôle postgres : on lui garde l'accès
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'postgres') THEN
      EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO postgres', f);
    END IF;
    RAISE NOTICE 'verrouillée : %', f;
  END LOOP;
END $$;

-- contrôle : doit afficher false / false / true pour chacune des 5 fonctions
SELECT p.oid::regprocedure AS fonction,
       has_function_privilege('anon', p.oid, 'execute') AS anon,
       has_function_privilege('authenticated', p.oid, 'execute') AS connecte,
       has_function_privilege('service_role', p.oid, 'execute') AS service
FROM pg_proc p
WHERE p.pronamespace = 'public'::regnamespace
  AND p.proname IN ('diffuser_notif','traiter_actions','vider_actions_en_attente','appliquer_bonus_offensif','classer_departage')
ORDER BY p.proname;
