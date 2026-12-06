-- Le service de comptes (GoTrue) doit être propriétaire de tout ce qui est dans le schéma auth
-- (la base y dépose des fonctions et une table de départ appartenant à supabase_admin).
DO $$
DECLARE r record;
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'auth') THEN RETURN; END IF;
  EXECUTE 'ALTER SCHEMA auth OWNER TO supabase_auth_admin';
  FOR r IN
    SELECT format('ALTER %s %s OWNER TO supabase_auth_admin',
             CASE c.relkind WHEN 'S' THEN 'SEQUENCE' WHEN 'v' THEN 'VIEW' WHEN 'm' THEN 'MATERIALIZED VIEW' ELSE 'TABLE' END,
             c.oid::regclass) AS cmd
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'auth' AND c.relkind IN ('r','p','S','v','m')
      AND pg_get_userbyid(c.relowner) <> 'supabase_auth_admin'
  LOOP EXECUTE r.cmd; END LOOP;
  FOR r IN
    SELECT format('ALTER %s %s OWNER TO supabase_auth_admin', CASE p.prokind WHEN 'p' THEN 'PROCEDURE' ELSE 'FUNCTION' END, p.oid::regprocedure) AS cmd
    FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
    WHERE n.nspname = 'auth' AND p.prokind IN ('f','p')
      AND pg_get_userbyid(p.proowner) <> 'supabase_auth_admin'
  LOOP EXECUTE r.cmd; END LOOP;
END $$;
