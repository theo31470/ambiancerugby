#!/usr/bin/env bash
# Met le site à jour depuis GitHub (à lancer sur le serveur) : bash /opt/ambiancerugby/deploy/mettre-a-jour.sh
set -e
cd /opt/ambiancerugby
git pull --ff-only
cd deploy
# mode.caddy (site normal ou maintenance) n'est pas dans Git : on le crée au premier passage
[ -f mode.caddy ] || cp caddy/normal.caddy mode.caddy
docker compose up -d --build
docker image prune -f >/dev/null
docker compose ps
