#!/usr/bin/env bash
# Sauvegarde quotidienne de la base auto-hébergée (garde 14 jours). Installation : bash deploy/sauvegarde-base.sh installer
set -euo pipefail
cd "$(dirname "$0")"
DEST=/opt/sauvegardes/base
if [ "${1:-}" = installer ]; then
  mkdir -p "$DEST"
  printf '30 3 * * * root bash %s/sauvegarde-base.sh >> /var/log/sauvegarde-base.log 2>&1\n' "$(pwd)" > /etc/cron.d/ambiance-sauvegarde
  chmod 644 /etc/cron.d/ambiance-sauvegarde
  echo "Sauvegarde quotidienne installée (3h30). Fichiers dans $DEST, 14 jours conservés."
  exit 0
fi
mkdir -p "$DEST"
F="$DEST/base-$(date +%F-%H%M).dump"
docker compose --profile base exec -T db pg_dump -U supabase_admin -h localhost -d postgres -Fc -T cron.job_run_details > "$F.tmp"
mv "$F.tmp" "$F"
find "$DEST" -name 'base-*.dump' -mtime +14 -delete
echo "$(date '+%F %T') sauvegarde OK : $F ($(du -h "$F" | cut -f1))"
