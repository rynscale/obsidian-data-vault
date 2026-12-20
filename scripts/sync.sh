#!/usr/bin/env bash
# sync.sh — LA commande. Sauvegarde tout, aux bons endroits.
#   -> code & structure  vers le repo PUBLIC
#   -> notes & donnees   vers le repo PRIVE
# Usage : ./scripts/sync.sh ["message"]
set -uo pipefail
cd "$(dirname "$0")/.."
MSG="${*:-Sync $(date '+%Y-%m-%d %H:%M')}"

echo "──────────── 1/2  PUBLIC (code) ────────────"
./scripts/save.sh "$MSG"
echo
echo "──────────── 2/2  PRIVE (contenu) ────────────"
./scripts/backup.sh "$MSG"
echo
echo "Termine."
