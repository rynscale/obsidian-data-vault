# CLAUDE.md — regles de ce vault

Vault de travail data. Lis ce fichier avant toute action.

## 1. DEUX repos, deux roles

| Repo | Visibilite | Depot git | Contenu |
|---|---|---|---|
| `obsidian-data-vault` | **PUBLIC** | `.git/` (dans le vault) | la machine : scripts, README, config |
| `lfg-mao-vault-backup` | **PRIVE** | `~/.vault-backup.git` | la matiere : notes, analyses, donnees, `.trash/` |

Deux depots independants sur la meme arborescence. Le `.gitignore` du vault ne concerne QUE le repo public ; le prive utilise une liste explicite construite dans `scripts/backup.sh`.

**Aucun secret ne va dans l'un ni dans l'autre.** `credentials.md`, `client_secret*.json`, `*.pem`, `*.key`, `.env` sont exclus des deux cotes. Ils vivent uniquement sur le disque local.

## 2. Le repo public est PUBLIC

Consequence absolue : **aucune donnee client, aucun nom, aucun email, aucune cle ne doit entrer dans un fichier suivi par le repo public.**

Frontiere en place (voir `.gitignore`, architecture liste blanche — tout est refuse par defaut) :

| Versionne (public) | Jamais versionne (local) |
|---|---|
| `scripts/` — code d'analyse | `data/` — fichiers bruts |
| `README.md`, `CLAUDE.md` | `analysis/` — rapports generes |
| `.obsidian/*.json` — config | `dashboards/`, `exports/`, `notebooks/` |
| `.gitkeep` | `credentials.md`, `.env`, `*client_secret*.json` |
| | `.claude/`, `.claudian/`, `.trash/` |
| | tout `.csv .xlsx .pdf .parquet .db` |

Avant d'ajouter un fichier au repo : verifier `git check-ignore -v <fichier>`.
Si un fichier contient un nom de personne reelle, un email ou un montant client -> il va dans un dossier ignore.

## 3. Environnement Python

Toujours `.venv/bin/python`, jamais `python3` nu.

```bash
.venv/bin/python scripts/profile_data.py data/raw/fichier.csv
```

Dispo : pandas 3.1, polars 2.2, duckdb 2.0, matplotlib, plotly, openpyxl, pyarrow.
Env casse -> `./scripts/setup_env.sh`.

## 4. Flux de travail data

1. L'utilisateur depose un fichier dans `data/raw/`
2. `.venv/bin/python scripts/profile_data.py` -> rapport dans `analysis/`
3. Analyse approfondie -> note Markdown dans `analysis/`
4. Visuel -> HTML dans `dashboards/`
5. `./scripts/sync.sh` sauvegarde tout aux bons endroits

## 5. Sauvegarde

| Commande | Effet |
|---|---|
| `./scripts/sync.sh ["msg"]` | **la commande par defaut** — pousse le code (public) ET le contenu (prive) |
| `./scripts/save.sh ["msg"]` | code uniquement -> repo public |
| `./scripts/backup.sh ["msg"]` | contenu uniquement -> repo prive |

Les trois ont un garde-fou anti-secret qui bloque le push si un fichier sensible apparait.
Ne jamais faire `git add -A && git push` a la main.

Pour agir sur le repo prive en ligne de commande :
`git --git-dir="$HOME/.vault-backup.git" --work-tree="/Applications/LFG MAO" <commande>`

## 6. Backups existants

`~/vault-backups/` contient l'historique Git d'avant le 2026-12-20 :
- `lfg-mao-history-2026-12-20.bundle` — ancien historique complet (124 fichiers, SOPs, dashboards)
- `lfg-mao-dotgit-2026-12-20.tar.gz` — copie brute du `.git`
- `lfg-mao-trash-content-2026-12-20.tar.gz` — 206 fichiers du `.trash` (travail client oct-dec, absent de Git)

Restaurer : `git clone ~/vault-backups/lfg-mao-history-2026-12-20.bundle <dossier>`
Ces archives ne doivent **jamais** etre copiees dans le vault (elles contiennent des donnees clients).

## 7. Langue

Repondre en francais.
