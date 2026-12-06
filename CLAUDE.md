# Ambiance Rugby — consignes pour Claude

Toujours répondre en français. Projet de Théo Sarrat (ambiance-rugby.fr), média rugby. Théo n'est pas administrateur système : expliquer simplement, une étape à la fois, et dire ce que fait une commande avant de la lancer.

Pour le code du site (Next.js) : voir aussi @AGENTS.md

## Où l'on se trouve

Ce dépôt tourne sur un VPS HostMyServers (Lyon, 2 vCPU, 4 Go de RAM, IP 45.145.167.92) dans `/opt/ambiancerugby`. Tout est dans Docker (dossier `deploy/`), derrière Caddy. DNS chez Cloudflare (nuages gris, « DNS only »).

Services (`cd /opt/ambiancerugby/deploy`, toujours `docker compose --profile base …`) :
- `app` : le site Next.js (port 3000, interne). `caddy` : HTTPS et routage (80/443). Mode maintenance : `bash deploy/maintenance.sh on|off`.
- Pile Supabase auto-hébergée (migrée depuis Supabase hébergé le 06/12/2026) : `db` (Postgres 17), `auth` (GoTrue), `rest` (PostgREST), `realtime`, `storage`, `fn-sync` et `fn-effectifs` (fonctions Deno). API publique : `https://api.ambiance-rugby.fr` (Caddy), CORS limité au site.
- Les tâches planifiées sont des jobs `pg_cron` dans la base (`cron.job`), qui appellent `http://app:3000/api/...`, `http://fn-sync:8000/`, etc. via `pg_net`.
- Supabase hébergé (projet `wsgetpnrloqrsvootoml`) est FIGÉ depuis la bascule : toutes ses tâches sont éteintes. C'est un filet de sécurité, ne pas le rallumer ni l'écrire.

Commandes utiles :
- Accès base : `docker compose --profile base exec -T db psql -U supabase_admin -h localhost -d postgres -c "…"`
- Journaux : `docker compose --profile base logs --tail 30 <service>`
- Mise à jour du site : `bash deploy/mettre-a-jour.sh` (git pull + reconstruction, plusieurs minutes, forte consommation de mémoire)
- Mise à jour automatique de nuit : `deploy/mise-a-jour-auto.sh` (cron 4h00, reprises 4h30/5h00/5h30). Elle ne reconstruit que `app`, jamais `db`, refuse s'il y a un match en direct, active la maintenance, arrête `app` pour libérer sa mémoire (refuse sous 1,2 Go disponibles et remet l'ancien site), teste le site et revient à l'ancienne version en cas d'échec (version fautive notée dans `/var/lib/ambiance-mise-a-jour/dernier-echec`). Journal : `/var/log/mise-a-jour-auto.log`. Les changements de schéma de base restent manuels (sauvegarde + confirmation de Théo). Théo discute avec Claude dans l'application, qui publie sur GitHub : le serveur récupère tout seul la nuit.
- Sauvegardes : `/opt/sauvegardes/` ; sauvegarde quotidienne de la base `bash deploy/sauvegarde-base.sh` (installée en cron à 3h30). Copie chiffrée hors serveur : `deploy/sauvegarde-externe.sh` (restic vers Scaleway Object Storage, Paris ; cron 3h50 ; journal `/var/log/sauvegarde-externe.log` ; clés et phrase de passe dans `/root/.ambiance-restic.env`, jamais dans le dépôt ni dans une conversation). Installation par Théo : `bash deploy/sauvegarde-externe.sh configurer` (saisie cachée).
- `deploy/migrer.sh` : étapes de la migration (reparer, restaurer, verifier…). La migration est terminée ; ne pas relancer `copier`, `restaurer` ni `basculer` sans demande explicite.

## Règles de prudence (à respecter strictement)

- Ne jamais redémarrer ni recréer `db` sans l'accord explicite de Théo. Ne jamais supprimer un volume Docker (`db_data`, `storage_data`, `caddy_data`) ni lancer `docker compose down -v`.
- Avant toute modification de schéma ou de données en masse : faire une sauvegarde (`bash deploy/sauvegarde-base.sh`) et demander confirmation.
- Ne jamais afficher le contenu de `deploy/.env` (secrets). Pour lire une valeur, l'utiliser sans l'imprimer. Ne jamais copier de secret dans un commit, un message ou un fichier du dépôt.
- La mémoire est limitée : mesuré le 06/12/2026, ≈ 3,0 Go utilisés sur 3,8 Go (swap de 2 Go déjà entamé de ~480 Mo), dont **≈ 2 Go pour le seul conteneur `app` (site Next.js)** ; `db` n'en prend que ≈ 240 Mo. Cause de la grosse consommation du site à élucider (fuite ou cache ?) avant de rallumer les tâches lourdes. Éviter les opérations lourdes (reconstruction du site, gros exports) quand un match est en direct ; en cas de reconstruction, activer la maintenance avant.
- Ne pas allumer d'un coup les tâches pg_cron lourdes : les rallumer une par une et surveiller `free -h` et les journaux (la base hébergée a été saturée à cause de ça).
- Commits : message en français, terminé par la ligne `Co-Authored-By: Claude <noreply@anthropic.com>`. Ne pas pousser sans que Théo l'ait demandé.

## Pièges déjà rencontrés

- Le fichier `docker-compose.yml` est dans `deploy/` : toute commande `docker compose` se lance depuis ce dossier.
- `docker compose restart` ne relit PAS le `.env` ni la config : pour appliquer un changement, utiliser `up -d <service>` (recrée le conteneur).
- Les variables `NEXT_PUBLIC_*` sont figées à la construction du site : les changer demande de reconstruire `app` (`up -d --build app`).
- Le résolveur DNS du serveur garde en cache les réponses « introuvable » (plusieurs minutes). Le conteneur `app` joint `api.ambiance-rugby.fr` via `extra_hosts: host-gateway`.
- `SITE_DOMAIN` dans `.env` contient deux domaines séparés par une virgule : ne pas l'utiliser dans une URL (utiliser `NEXT_PUBLIC_SITE_URL`).
- Les stats détaillées LNR (plaquages…) sont publiées plusieurs heures après le match : la fonction SQL `feuilles_a_traiter` relit les matchs récents sans plaquages (au plus une fois toutes les 6 h) ; c'est la tâche `feuilles-espn` (route `/api/feuilles`) qui s'en charge, quel que soit son nom.
- Un test websocket avec `curl` doit forcer `--http1.1`.

## État au 06/12/2026 (à mettre à jour)

- Fait : site et base sur le serveur, tâches essentielles allumées (as-live, as-daily, feuilles-espn, effectifs-lnr, etc.), sauvegarde quotidienne installée ; mentions légales mises à jour (HostMyServers) ; mise à jour automatique de nuit installée ; sécurité du 06/12 : pare-feu ufw (22/80/443) actif au démarrage, fail2ban actif, mises à jour de sécurité automatiques, fonctions internes de l'API verrouillées (`deploy/supabase/durcissement-api.sql` appliqué), SSH par clé uniquement (`/etc/ssh/sshd_config.d/00-durcissement.conf` : mot de passe interdit, root par clé seulement). Copie chiffrée hors serveur configurée le 07/12 (première copie vérifiée, `restic check` sans erreur) ; essai de restauration complet à faire un jour.
- À faire : redémarrage du serveur (mise à jour système en attente, redémarre aussi `db` : accord de Théo requis, après sauvegarde) ; utilisateur dédié à la place de `root` ; contrôle des mots de passe piratés dans GoTrue (`GOTRUE_PASSWORD_HIBP_ENABLED`) ; vérifier la première mise à jour automatique (la nuit suivant l'installation, une reconstruction est forcée : elle embarque la correction des droits du cache du `Dockerfile`, commit fa4416e) et relever sa durée réelle dans le journal ; rallumer une à une les tâches éteintes (`as-catchup`, `as-stats`, `diffuseurs`, `effectifs-carriere`, `effectifs-enrich`, `effectifs-squads`, `notes-joueurs`, `rugby-ratings`, `vider-actions`) ; test d'inscription avec e-mail de confirmation et du paiement boutique.
