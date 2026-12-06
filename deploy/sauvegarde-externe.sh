#!/usr/bin/env bash
# Copie CHIFFRÉE des sauvegardes vers un stockage S3 hors du serveur (Scaleway, Paris), avec restic.
#   bash deploy/sauvegarde-externe.sh configurer    # une seule fois : saisie des clés (cachée), création du dépôt chiffré, première copie, tâche de 3h50
#   bash deploy/sauvegarde-externe.sh               # lance une copie maintenant
#   bash deploy/sauvegarde-externe.sh verifier      # liste les copies présentes et contrôle un échantillon
#   bash deploy/sauvegarde-externe.sh desinstaller  # retire la tâche planifiée (ne supprime rien dans le stockage)
# Journal : /var/log/sauvegarde-externe.log
#
# Contenu copié : les dumps de la base (/opt/sauvegardes/base), le fichier de secrets deploy/.env
# (indispensable pour tout reconstruire) et le volume des fichiers envoyés (storage).
# Tout est chiffré AVANT l'envoi : sans la phrase de passe, rien n'est lisible, même par le fournisseur.
# ATTENTION : la phrase de passe n'est écrite qu'ici, sur le serveur (/root/.ambiance-restic.env) : la garder AUSSI dans un
# gestionnaire de mots de passe, sinon les copies sont perdues avec le serveur.
#
# Restaurer (exemple, depuis n'importe quelle machine ayant restic et les clés) :
#   restic snapshots ; restic restore latest --target /tmp/restauration
set -euo pipefail
CONF="${AMBIANCE_RESTIC_CONF:-/root/.ambiance-restic.env}"
CRON=/etc/cron.d/ambiance-sauvegarde-externe
DEPLOY=$(cd "$(dirname "$0")" && pwd)
JOURNAL=/var/log/sauvegarde-externe.log

log() { echo "$(date '+%F %T') $*"; }

charger() {
  if [ ! -f "$CONF" ]; then
    echo "Pas encore configuré : lance d'abord  bash $0 configurer"
    exit 1
  fi
  set -a
  # shellcheck disable=SC1090
  . "$CONF"
  set +a
}

volume_storage() {
  local v
  v=$(docker volume ls -q | grep -E '(^|_)storage_data$' | head -1 || true)
  if [ -n "$v" ]; then
    docker volume inspect -f '{{.Mountpoint}}' "$v"
  fi
}

sauvegarder() {
  charger
  if ! find /opt/sauvegardes/base -name 'base-*.dump' -mmin -1800 2>/dev/null | grep -q .; then
    log "Attention : aucun dump de la base de moins de 30 h dans /opt/sauvegardes/base."
  fi
  local chemins=(/opt/sauvegardes/base "$DEPLOY/.env") s
  s=$(volume_storage || true)
  if [ -n "$s" ]; then
    chemins+=("$s")
  else
    log "Attention : volume des fichiers envoyés (storage) introuvable, non copié."
  fi
  log "Copie chiffrée en cours : ${chemins[*]}"
  restic backup --tag auto --host ambiance-vps "${chemins[@]}"
  restic forget --tag auto --keep-daily 14 --keep-weekly 8 --keep-monthly 6 --prune
  log "Copie terminée."
}

configurer() {
  if [ "$(id -u)" != 0 ]; then echo "À lancer en root."; exit 1; fi
  if ! command -v restic >/dev/null 2>&1; then
    echo "Installation de restic (outil de copie chiffrée)…"
    apt-get update -qq && apt-get install -y -qq restic
  fi
  echo "Les clés ne s'affichent pas quand tu les tapes : c'est normal."
  local bucket region ak sk p1 p2
  read -rp "Nom du bucket : " bucket
  read -rp "Région [fr-par] : " region
  region=${region:-fr-par}
  read -rp "Clé d'accès (Access key) : " ak
  read -rsp "Clé secrète (Secret key, saisie cachée) : " sk; echo
  read -rsp "Phrase de passe de chiffrement, 12 caractères minimum (saisie cachée) : " p1; echo
  read -rsp "Retape la phrase de passe : " p2; echo
  if [ -z "$bucket" ] || [ -z "$ak" ] || [ -z "$sk" ]; then echo "Bucket, clé d'accès et clé secrète sont obligatoires."; exit 1; fi
  if [ "$p1" != "$p2" ] || [ "${#p1}" -lt 12 ]; then echo "Phrases différentes ou trop courtes : recommence."; exit 1; fi
  umask 077
  {
    printf 'RESTIC_REPOSITORY=%q\n' "s3:https://s3.${region}.scw.cloud/${bucket}"
    printf 'AWS_ACCESS_KEY_ID=%q\n' "$ak"
    printf 'AWS_SECRET_ACCESS_KEY=%q\n' "$sk"
    printf 'AWS_DEFAULT_REGION=%q\n' "$region"
    printf 'RESTIC_PASSWORD=%q\n' "$p1"
  } > "$CONF"
  chmod 600 "$CONF"
  charger
  if ! restic cat config >/dev/null 2>&1; then
    echo "Création du dépôt chiffré…"
    restic init
  fi
  sauvegarder
  printf '50 3 * * * root bash %s/sauvegarde-externe.sh >> %s 2>&1\n' "$DEPLOY" "$JOURNAL" > "$CRON"
  chmod 644 "$CRON"
  echo
  echo "Copie externe installée : chaque nuit à 3h50 (après la sauvegarde de 3h30)."
  echo "RAPPEL : garde ta phrase de passe dans ton gestionnaire de mots de passe, hors du serveur."
}

case "${1:-}" in
  configurer) configurer ;;
  verifier)
    charger
    restic snapshots --compact
    restic check --read-data-subset=5%
    ;;
  desinstaller)
    rm -f "$CRON"
    echo "Tâche planifiée retirée (le stockage et ses copies restent intacts)."
    ;;
  "") sauvegarder ;;
  *) echo "Usage : sauvegarde-externe.sh [configurer|verifier|desinstaller]"; exit 1 ;;
esac
