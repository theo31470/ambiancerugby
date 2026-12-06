#!/usr/bin/env bash
# Mise à jour automatique du site depuis GitHub, de nuit (4h00, avec reprises à 4h30, 5h00 et 5h30).
#   bash deploy/mise-a-jour-auto.sh installer     # installe la tâche planifiée (une seule fois)
#   bash deploy/mise-a-jour-auto.sh desinstaller  # la retire
#   bash deploy/mise-a-jour-auto.sh               # lance une mise à jour maintenant (mêmes contrôles)
#   bash deploy/mise-a-jour-auto.sh forcer        # idem, même s'il n'y a rien de nouveau sur GitHub
# Journal : /var/log/mise-a-jour-auto.log
#
# Ce que fait le script, dans l'ordre :
#   1. regarde s'il y a du nouveau sur GitHub (sinon il s'arrête sans rien toucher) ;
#   2. refuse de travailler si un match est en direct ou si des fichiers du serveur ont été modifiés à la main ;
#   3. active la maintenance, arrête le site pour libérer sa mémoire (refuse si moins de 1,2 Go restent), récupère le code, reconstruit SEUL le site (jamais la base de données) ;
#   4. vérifie que le site répond, puis coupe la maintenance ;
#   5. en cas d'échec : remet l'ancienne version du site et ne réessaie pas la version fautive.
# La base de données, ses volumes et le fichier .env ne sont jamais touchés.
set -uo pipefail
cd "$(dirname "$0")"
DEPLOY=$(pwd)
DEPOT=$(cd .. && pwd)
JOURNAL=/var/log/mise-a-jour-auto.log
ETAT="${AMBIANCE_ETAT:-/var/lib/ambiance-mise-a-jour}"
MARQUEUR_FORCER="$ETAT/forcer"
ECHEC="$ETAT/dernier-echec"
CRON=/etc/cron.d/ambiance-mise-a-jour

log() { echo "$(date '+%F %T') $*"; }

if [ "${1:-}" = installer ]; then
  mkdir -p "$ETAT"
  printf '0,30 4,5 * * * root bash %s/mise-a-jour-auto.sh >> %s 2>&1\n' "$DEPLOY" "$JOURNAL" > "$CRON"
  chmod 644 "$CRON"
  # premier passage : on reconstruit même sans nouveauté (correction des droits du cache en attente)
  touch "$MARQUEUR_FORCER"
  echo "Mise à jour automatique installée : chaque nuit à 4h00 (reprises 4h30, 5h00, 5h30 si un match en direct l'a bloquée)."
  echo "Cette nuit, une reconstruction aura lieu même sans nouveauté (premier passage)."
  echo "Journal : $JOURNAL"
  exit 0
fi
if [ "${1:-}" = desinstaller ]; then
  rm -f "$CRON" "$MARQUEUR_FORCER"
  echo "Mise à jour automatique retirée."
  exit 0
fi

mkdir -p "$ETAT"

# un seul passage à la fois (et pas en même temps qu'un autre lancement de ce script)
exec 9>"$ETAT/verrou"
flock -n 9 || { log "Un autre passage est déjà en cours : abandon."; exit 0; }

FORCER=0
[ "${1:-}" = forcer ] && FORCER=1
[ -f "$MARQUEUR_FORCER" ] && FORCER=1

# --- 1. Y a-t-il du nouveau ? ---
if ! git -C "$DEPOT" fetch -q origin main; then
  log "Impossible de joindre GitHub : abandon (rien n'a été modifié)."
  exit 1
fi
AVANT=$(git -C "$DEPOT" rev-parse HEAD)
DISTANT=$(git -C "$DEPOT" rev-parse origin/main)

if [ "$AVANT" = "$DISTANT" ] && [ "$FORCER" = 0 ]; then
  exit 0   # rien de nouveau : silence
fi
if [ -f "$ECHEC" ] && [ "$(cat "$ECHEC")" = "$DISTANT" ] && [ "$FORCER" = 0 ]; then
  exit 0   # cette version a déjà échoué : on n'insiste pas (voir le journal)
fi

# si les seuls changements sont de la documentation, inutile de couper le site
if [ "$AVANT" != "$DISTANT" ] && [ "$FORCER" = 0 ]; then
  if ! git -C "$DEPOT" diff --name-only "$AVANT" "$DISTANT" | grep -qvE '\.md$'; then
    if git -C "$DEPOT" diff --quiet && git -C "$DEPOT" diff --cached --quiet; then
      git -C "$DEPOT" merge --ff-only -q origin/main \
        && log "Seulement de la documentation : code récupéré (${DISTANT:0:7}), pas de reconstruction."
    fi
    exit 0
  fi
fi

log "=== Mise à jour : ${AVANT:0:7} -> ${DISTANT:0:7} (forcer=$FORCER) ==="

# --- 2. Contrôles de sécurité ---
if ! git -C "$DEPOT" diff --quiet || ! git -C "$DEPOT" diff --cached --quiet; then
  log "Des fichiers suivis par Git ont été modifiés à la main sur le serveur : abandon. (git status pour voir lesquels)"
  exit 1
fi

DIRECT=$(docker compose --profile base exec -T db psql -U supabase_admin -h localhost -d postgres -tAc \
  "select count(*) from matches where status in ('live','halftime')" 2>/dev/null | tr -d '[:space:]')
if ! [[ "$DIRECT" =~ ^[0-9]+$ ]]; then
  log "Impossible de savoir s'il y a un match en direct (base injoignable ?) : abandon par prudence."
  exit 1
fi
if [ "$DIRECT" -gt 0 ]; then
  log "$DIRECT match(s) en direct : mise à jour reportée au prochain passage."
  exit 0
fi

# --- 3. Préparation du retour arrière, maintenance, reconstruction ---
CONTENEUR=$(docker compose --profile base ps -q app)
if [ -n "$CONTENEUR" ]; then
  IMAGE_ANCIENNE=$(docker inspect -f '{{.Image}}' "$CONTENEUR")
  NOM_IMAGE=$(docker inspect -f '{{.Config.Image}}' "$CONTENEUR")
  docker tag "$IMAGE_ANCIENNE" ambiance-app:avant-mise-a-jour
else
  NOM_IMAGE=""
  log "Attention : le conteneur du site ne tourne pas, pas de retour arrière possible vers une image."
fi

test_site() {   # le site répond-il (code HTTP < 500) ? on réessaie jusqu'à ~2 minutes
  local i
  for i in $(seq 1 24); do
    if docker compose --profile base exec -T app node -e \
      "fetch('http://127.0.0.1:3000/').then(r=>process.exit(r.status<500?0:1)).catch(()=>process.exit(1))" >/dev/null 2>&1; then
      return 0
    fi
    sleep 5
  done
  return 1
}

[ -f mode.caddy ] || cp caddy/normal.caddy mode.caddy
bash maintenance.sh on >/dev/null || log "Attention : la maintenance n'a pas pu être activée."
DEBUT=$(date +%s)

# le site Next.js occupe souvent ~2 Go de mémoire : pendant la maintenance on l'arrête pour laisser la place à la construction
docker compose --profile base stop app >/dev/null 2>&1
DISPO=$(free -m | awk '/^Mem:/ {print $7}')
if [ "${DISPO:-0}" -lt 1200 ]; then
  log "Mémoire disponible insuffisante pour reconstruire (${DISPO} Mo, il en faut au moins 1200) : abandon, l'ancien site est remis en ligne."
  docker compose --profile base start app >/dev/null 2>&1
  if test_site; then
    bash maintenance.sh off >/dev/null
  else
    log "ATTENTION : l'ancien site ne répond pas après le redémarrage, il reste en MAINTENANCE. Intervention nécessaire."
  fi
  exit 1
fi

if git -C "$DEPOT" merge --ff-only -q origin/main \
   && docker compose --profile base up -d --build app \
   && test_site; then
  bash maintenance.sh off >/dev/null
  rm -f "$MARQUEUR_FORCER" "$ECHEC"
  docker image prune -f >/dev/null 2>&1
  log "Mise à jour réussie en $(( $(date +%s) - DEBUT )) s. Site en ligne (${DISTANT:0:7})."
  exit 0
fi

# --- 4. Échec : retour à l'ancienne version ---
log "ÉCHEC de la mise à jour : retour à l'ancienne version (${AVANT:0:7})."
echo "$DISTANT" > "$ECHEC"
rm -f "$MARQUEUR_FORCER"
docker compose --profile base logs --tail 40 app 2>&1 | sed 's/^/    /'
git -C "$DEPOT" reset -q --hard "$AVANT"
if [ -n "$NOM_IMAGE" ] && docker image inspect ambiance-app:avant-mise-a-jour >/dev/null 2>&1; then
  docker tag ambiance-app:avant-mise-a-jour "$NOM_IMAGE"
  docker compose --profile base up -d --no-build app
fi
if test_site; then
  bash maintenance.sh off >/dev/null
  log "Retour arrière réussi : l'ancien site est en ligne. La version ${DISTANT:0:7} ne sera pas réessayée automatiquement."
  exit 1
fi
log "ÉCHEC DU RETOUR ARRIÈRE : le site reste en MAINTENANCE. Intervention nécessaire (docker compose --profile base logs app)."
exit 2
