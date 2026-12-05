#!/usr/bin/env bash
# Ajoute à deploy/.env les secrets de la base auto-hébergée. N'écrase JAMAIS une valeur existante.
# Rien n'est affiché : les valeurs vont directement dans .env (droits 600).
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "deploy/.env introuvable"; exit 1; }
[ -z "$(tail -c1 .env)" ] || echo >> .env

lire() { grep -E "^$1=" .env | head -1 | cut -d= -f2- || true; }
ajouter() { # nom valeur
  if grep -qE "^$1=" .env; then echo "  déjà présent : $1"; else printf '%s=%s\n' "$1" "$2" >> .env; echo "  ajouté       : $1"; fi
}
b64url() { openssl enc -base64 -A | tr '+/' '-_' | tr -d '='; }
jeton() { # rôle -> jeton signé avec JWT_SECRET (valable 10 ans)
  local h p s iat exp
  iat=$(date +%s); exp=$((iat + 10 * 365 * 24 * 3600))
  h=$(printf '%s' '{"alg":"HS256","typ":"JWT"}' | b64url)
  p=$(printf '%s' "{\"role\":\"$1\",\"iss\":\"supabase\",\"iat\":$iat,\"exp\":$exp}" | b64url)
  s=$(printf '%s' "$h.$p" | openssl dgst -binary -sha256 -hmac "$JWT_SECRET" | b64url)
  printf '%s' "$h.$p.$s"
}

echo "Secrets de la base :"
ajouter JWT_SECRET "$(openssl rand -hex 32)"
JWT_SECRET=$(lire JWT_SECRET)
ajouter POSTGRES_PASSWORD "$(openssl rand -hex 24)"
ajouter ANON_KEY "$(jeton anon)"
ajouter SERVICE_ROLE_KEY "$(jeton service_role)"
ajouter SECRET_KEY_BASE "$(openssl rand -hex 48)"
ajouter REALTIME_DB_ENC_KEY "$(openssl rand -hex 8)"
ajouter S3_PROTOCOL_ACCESS_KEY_ID "$(openssl rand -hex 16)"
ajouter S3_PROTOCOL_ACCESS_KEY_SECRET "$(openssl rand -hex 32)"
ajouter API_DOMAIN "api.ambiance-rugby.fr"

if ! grep -qE "^APISPORTS_KEY=.+" .env; then
  read -rsp "Clé API-Sports (invisible, Entrée pour passer) : " cle; echo
  [ -n "$cle" ] && { sed -i '/^APISPORTS_KEY=$/d' .env; ajouter APISPORTS_KEY "$cle"; } || echo "  APISPORTS_KEY non renseignée (la synchronisation des scores ne marchera pas sans)"
else echo "  déjà présent : APISPORTS_KEY"; fi
grep -qE "^SEND_EMAIL_HOOK_SECRET=.+" .env || echo "ATTENTION : SEND_EMAIL_HOOK_SECRET absent de .env (format v1,whsec_…) : les e-mails de compte ne partiront pas."
chmod 600 .env
echo "Terminé."
