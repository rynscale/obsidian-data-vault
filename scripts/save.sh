#!/usr/bin/env bash
# save.sh — sauvegarde le vault sur GitHub. Zero reflexion requise.
# Usage : ./scripts/save.sh  [message optionnel]
set -euo pipefail
cd "$(dirname "$0")/.."

MSG="${*:-Sauvegarde $(date '+%Y-%m-%d %H:%M')}"

# Garde-fou : refuse de pousser si un secret a echappe au gitignore
LEAK=$(git diff --cached --name-only 2>/dev/null; git ls-files -o --exclude-standard 2>/dev/null)
if echo "$LEAK" | grep -qiE '(^|/)(credentials\.md|\.env|.*client_secret.*\.json|.*token.*\.json|.*\.pem|.*\.key)$'; then
  echo "STOP : un fichier sensible est sur le point d'etre pousse :"
  echo "$LEAK" | grep -iE '(^|/)(credentials\.md|\.env|.*client_secret.*\.json|.*token.*\.json|.*\.pem|.*\.key)$' | sed 's/^/   /'
  echo "Rien n'a ete pousse. Corrige .gitignore d'abord."
  exit 1
fi

git add -A
if git diff --cached --quiet; then
  echo "Rien de nouveau a sauvegarder."
  exit 0
fi

echo "=== Ce qui part ==="
git diff --cached --name-status | sed 's/^/   /'
git commit -q -m "$MSG"

if git remote get-url origin >/dev/null 2>&1; then
  git push -q origin main && echo "Pousse sur GitHub : $(git remote get-url origin)"
else
  echo "Commit local fait. Aucun remote GitHub configure pour l'instant."
fi
