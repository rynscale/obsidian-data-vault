#!/usr/bin/env bash
# backup.sh — sauvegarde le CONTENU du vault vers le repo PRIVE.
# Depot separe : ~/.vault-backup.git (hors du vault, ignore le .gitignore public)
# Usage : ./scripts/backup.sh ["message"]
set -euo pipefail
export PATH="/opt/homebrew/bin:$PATH"

GD="$HOME/.vault-backup.git"
WT="/Applications/LFG MAO"
G=(git --git-dir="$GD" --work-tree="$WT")
MSG="${*:-Sauvegarde vault $(date '+%Y-%m-%d %H:%M')}"

cd "$WT"

# --- Liste explicite : on NOMME ce qu'on sauvegarde. Les secrets ne sont
#     jamais enumeres, donc ne peuvent pas entrer meme avec 'add -f'.
build_list() {
  find . \
    -path ./.git -prune -o \
    -path ./.venv -prune -o \
    -path ./.claudian -prune -o \
    -name '__pycache__' -prune -o \
    -name '.ipynb_checkpoints' -prune -o \
    -type f \
    ! -name '.DS_Store' \
    ! -name '*.pyc' \
    ! -name 'credentials.md' \
    ! -name '.env' \
    ! -name '.env.*' \
    ! -name '*client_secret*.json' \
    ! -name '*credentials*.json' \
    ! -name '*token*.json' \
    ! -name 'service-account*.json' \
    ! -name '*.pem' \
    ! -name '*.key' \
    ! -name '*.p12' \
    ! -path './.obsidian/workspace*' \
    -print0
}

# Garde-fou : si un secret apparait malgre tout, on arrete tout.
if build_list | tr '\0' '\n' | grep -qiE '(credentials\.md|client_secret.*\.json|\.env$|\.pem$|\.key$)'; then
  echo "STOP : un secret est apparu dans la liste. Rien n'a ete sauvegarde."
  exit 1
fi

build_list | xargs -0 "${G[@]}" add -f --

# Supprime de l'index ce qui n'existe plus sur le disque
"${G[@]}" ls-files -z | while IFS= read -r -d '' f; do
  [ -e "$f" ] || "${G[@]}" rm --cached -q --ignore-unmatch -- "$f"
done

if "${G[@]}" diff --cached --quiet; then
  echo "Rien de nouveau a sauvegarder."
  exit 0
fi

echo "=== Modifications ==="
"${G[@]}" diff --cached --name-status | head -15 | sed 's/^/   /'
TOT=$("${G[@]}" diff --cached --name-only | wc -l | tr -d ' ')
echo "   ($TOT fichier(s))"

"${G[@]}" commit -q -m "$MSG"
if "${G[@]}" remote get-url origin >/dev/null 2>&1; then
  "${G[@]}" push -q origin main && echo "Sauvegarde poussee (repo prive)."
else
  echo "Commit local fait. Remote prive pas encore configure."
fi
