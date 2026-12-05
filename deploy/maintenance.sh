#!/usr/bin/env bash
# Active ou coupe la page de maintenance (le site devient inaccessible, 503) :
#   bash /opt/ambiancerugby/deploy/maintenance.sh on      # page de maintenance
#   bash /opt/ambiancerugby/deploy/maintenance.sh off     # site normal
#   bash /opt/ambiancerugby/deploy/maintenance.sh         # affiche l'état
set -e
cd "$(dirname "$0")"
case "${1:-}" in
  on)  cp caddy/maintenance.caddy mode.caddy ;;
  off) cp caddy/normal.caddy mode.caddy ;;
  "")  if cmp -s mode.caddy caddy/maintenance.caddy; then echo "Maintenance : ACTIVE (le site est inaccessible)"; else echo "Maintenance : coupée (site normal)"; fi; exit 0 ;;
  *)   echo "Usage : maintenance.sh on|off"; exit 1 ;;
esac
docker compose exec -T caddy caddy validate --config /etc/caddy/Caddyfile >/dev/null
docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile
if [ "$1" = on ]; then echo "Maintenance ACTIVÉE : le site affiche la page de maintenance."; else echo "Maintenance COUPÉE : le site est de nouveau en ligne."; fi
