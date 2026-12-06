#!/usr/bin/env bash
# Migration de Supabase hébergé vers la base auto-hébergée sur ce serveur. À lancer sur le serveur, étape par étape :
#   bash deploy/migrer.sh secrets     génère les secrets dans deploy/.env
#   bash deploy/migrer.sh demarrer    télécharge et démarre la pile (base, comptes, API, temps réel, stockage, fonctions)
#   bash deploy/migrer.sh copier      copie les données depuis Supabase hébergé (demande son mot de passe, invisible)
#   bash deploy/migrer.sh reparer     remet les mots de passe des rôles et redémarre les services
#   bash deploy/migrer.sh restaurer   recopie depuis les sauvegardes déjà téléchargées (sans mot de passe hébergé)
#   bash deploy/migrer.sh finaliser   règles, stockage, secrets, adresses, tâches planifiées (arrêtées)
#   bash deploy/migrer.sh verifier    contrôles de bon fonctionnement + comparaison des données
#   bash deploy/migrer.sh basculer    le site utilise la nouvelle base (reconstruction)
#   bash deploy/migrer.sh taches      allume les tâches planifiées essentielles
# Supabase hébergé n'est jamais modifié ni supprimé par ce script.
set -euo pipefail
cd "$(dirname "$0")"
DC="docker compose --profile base"
SAUV=/opt/sauvegardes
REF=wsgetpnrloqrsvootoml
POOLER=aws-1-eu-west-3.pooler.supabase.com
lire() { grep -E "^$1=" .env | head -1 | cut -d= -f2-; }
psqlbase() { $DC exec -T db psql -U supabase_admin -h localhost -d postgres -v ON_ERROR_STOP=1 "$@"; }

motsdepasse() {
  psqlbase -v pw="$(lire POSTGRES_PASSWORD)" <<'SQL'
SELECT format('ALTER ROLE %I WITH PASSWORD %L', rolname, :'pw')
FROM pg_roles
WHERE rolname IN ('authenticator','supabase_auth_admin','supabase_storage_admin','supabase_admin','postgres','pgbouncer')
\gexec
SQL
  psqlbase -c "create schema if not exists _realtime; alter schema _realtime owner to supabase_admin;"
  psqlbase < supabase/proprietaire-auth.sql
  psqlbase -c "create extension if not exists pg_trgm with schema extensions" -c "create extension if not exists unaccent with schema extensions" -c "create extension if not exists pgcrypto with schema extensions" -c 'create extension if not exists "uuid-ossp" with schema extensions' -c "create extension if not exists pg_net with schema extensions" -c "create extension if not exists pg_stat_statements with schema extensions" -c "create extension if not exists pg_cron" -c "create extension if not exists supabase_vault cascade" >/dev/null
}
auth_prete() {
  [ "$(psqlbase -tA -c "select to_regclass('auth.identities') is not null" 2>/dev/null)" = "t" ] || { echo "Le service de comptes n'a pas créé sa structure : copie refusée. Lance : bash deploy/migrer.sh reparer"; exit 1; }
}
restaurer_dumps() {
  D="$1"; auth_prete
  echo "3/4 Restauration des comptes…"
  $DC exec -T db pg_restore -U supabase_admin -h localhost -d postgres --data-only --disable-triggers --no-owner < "$D/auth.dump"
  echo "4/4 Restauration des données du site (quelques minutes)…"
  set +e
  $DC exec -T db pg_restore -U supabase_admin -h localhost -d postgres --no-owner --role=postgres < "$D/public.dump" > "$D/restauration.log" 2>&1
  set -e
  echo "Erreurs signalées : $(grep -c 'error' "$D/restauration.log" || true)  (journal : $D/restauration.log)"
  grep -i 'error' "$D/restauration.log" | head -15 || true
}

case "${1:-}" in
secrets)
  bash supabase/generer-secrets.sh ;;

demarrer)
  grep -q '^JWT_SECRET=' .env || { echo "Lance d'abord : bash deploy/migrer.sh secrets"; exit 1; }
  $DC pull db auth rest realtime storage fn-sync fn-effectifs
  $DC up -d --wait --wait-timeout 600 db
  motsdepasse
  $DC up -d --wait --wait-timeout 300 auth storage
  $DC up -d rest realtime fn-sync fn-effectifs caddy
  sleep 8
  $DC ps
  echo; echo "Mémoire du serveur :"; free -h | head -2 ;;

copier)
  $DC ps --status running db auth | grep -q db || { echo "La pile n'est pas démarrée (migrer.sh demarrer)"; exit 1; }
  auth_prete
  read -rsp "Mot de passe de la base Supabase HÉBERGÉE (invisible) : " PGPW; echo
  D="$SAUV/migration-$(date +%F-%H%M)"; mkdir -p "$D"; echo "$D" > "$SAUV/derniere-migration"
  dump() { docker run --rm -e PGPASSWORD="$PGPW" -v "$D":/d postgres:17 pg_dump -h "$POOLER" -p 5432 -U "postgres.$REF" -d postgres "$@"; }
  echo "1/4 Lecture des comptes utilisateurs…"
  dump -Fc -a -t auth.users -t auth.identities -t auth.mfa_factors -f /d/auth.dump
  echo "2/4 Lecture des tables et fonctions du site…"
  dump -Fc -n public --no-owner -f /d/public.dump
  unset PGPW
  ls -lh "$D"
  restaurer_dumps "$D" ;;

reparer)
  motsdepasse
  $DC up -d --force-recreate auth storage rest realtime fn-sync fn-effectifs
  sleep 20; $DC ps ;;

restaurer)
  restaurer_dumps "$(cat "$SAUV/derniere-migration")" ;;

finaliser)
  SYNC=$(openssl rand -hex 32); SHOP=$(openssl rand -hex 32)
  psqlbase -v sync_secret="$SYNC" -v shop_secret="$SHOP" < supabase/post-restauration.sql
  unset SYNC SHOP ;;

verifier)
  KEY=$(lire ANON_KEY); API="https://$(lire API_DOMAIN)"
  echo "== Services =="; $DC ps --format 'table {{.Service}}\t{{.Status}}'
  echo "== Comptes (auth) =="; curl -s -m 15 -o /dev/null -w "santé: HTTP %{http_code}\n" "$API/auth/v1/health"
  echo "== API des données (rôle anonyme) =="; curl -s -m 15 -w "\nHTTP %{http_code}\n" "$API/rest/v1/teams?select=id,name&limit=2" -H "apikey: $KEY" -H "Authorization: Bearer $KEY"
  echo "== Stockage =="; curl -s -m 15 -o /dev/null -w "HTTP %{http_code}\n" "$API/storage/v1/status"
  echo "== Temps réel (poignée de main) =="
  curl -s --http1.1 -m 15 -o /dev/null -w "HTTP %{http_code} (101 attendu)\n" -H "Connection: Upgrade" -H "Upgrade: websocket" -H "Sec-WebSocket-Version: 13" -H "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" "$API/realtime/v1/websocket?apikey=$KEY&vsn=1.0.0" || true
  echo "== Secrets de la base =="; psqlbase -t -c "select 'sync_secret lu par la base : ' || public.check_sync_secret((select decrypted_secret from vault.decrypted_secrets where name='sync_secret'))" 
  echo "== Comparaison des données (lecture par l'API des deux bases) =="
  NOM="nouvelle-$(date +%H%M)"
  docker run --rm --add-host "$(lire API_DOMAIN):host-gateway" --env-file .env -e SAUV_NOM="$NOM" -e NEXT_PUBLIC_SUPABASE_URL="$API" -e SUPABASE_SERVICE_ROLE_KEY="$(lire SERVICE_ROLE_KEY)" -v "$PWD":/app -v "$SAUV":/sauv -w /app node:22-alpine node sauvegarde-api.mjs | tail -4
  NOUV=$(ls -dt "$SAUV/$NOM"-* | head -1)
  ANC=$(ls -dt "$SAUV"/ancienne-* "$SAUV"/api-* "$SAUV"/avant-* 2>/dev/null | head -1 || true)
  if [ -z "$ANC" ]; then
    echo "Pas de sauvegarde de référence ici : lecture de Supabase hébergé (adresse et clé encore dans .env)…"
    docker run --rm --env-file .env -e SAUV_NOM="ancienne-$(date +%H%M)" -v "$PWD":/app -v "$SAUV":/sauv -w /app node:22-alpine node sauvegarde-api.mjs | tail -3
    ANC=$(ls -dt "$SAUV"/ancienne-* | head -1)
  fi
  echo "Ancienne : $ANC"; echo "Nouvelle : $NOUV"
  docker run --rm -v "$PWD":/app -v "$SAUV":/sauv -w /app node:22-alpine node supabase/comparer.mjs "/sauv/$(basename "$ANC")" "/sauv/$(basename "$NOUV")" ;;

basculer)
  cp .env ".env.avant-bascule-$(date +%F-%H%M)"
  API="https://$(lire API_DOMAIN)"
  sed -i "s#^NEXT_PUBLIC_SUPABASE_URL=.*#NEXT_PUBLIC_SUPABASE_URL=$API#" .env
  sed -i "s#^NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=.*#NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=$(lire ANON_KEY)#" .env
  sed -i "s#^SUPABASE_SERVICE_ROLE_KEY=.*#SUPABASE_SERVICE_ROLE_KEY=$(lire SERVICE_ROLE_KEY)#" .env
  chmod 600 .env ".env.avant-bascule-"*
  $DC up -d --build app
  docker image prune -f >/dev/null
  $DC ps
  echo "Le site utilise maintenant la nouvelle base. L'ancien .env est conservé (.env.avant-bascule-*)." ;;

taches)
  psqlbase < supabase/taches-actives.sql ;;

*)
  sed -n 2,12p "$0"; exit 1 ;;
esac
