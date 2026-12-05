#!/usr/bin/env bash
# Met le site à jour depuis GitHub (à lancer sur le serveur) : bash /opt/ambiancerugby/deploy/mettre-a-jour.sh
set -e
cd /opt/ambiancerugby
git pull --ff-only
cd deploy
docker compose up -d --build
docker image prune -f >/dev/null
docker compose ps
