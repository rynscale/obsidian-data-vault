# CLAUDE.md — regles de ce vault

Vault de travail data. Lis ce fichier avant toute action.

## 1. Le repo GitHub est PUBLIC

Consequence unique mais absolue : **aucune donnee client, aucun nom, aucun email, aucune cle ne doit entrer dans un fichier versionne.**

Frontiere en place (voir `.gitignore`) :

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

## 2. Environnement Python

Toujours `.venv/bin/python`, jamais `python3` nu.

```bash
.venv/bin/python scripts/profile_data.py data/raw/fichier.csv
```

Dispo : pandas 3.1, polars 2.2, duckdb 2.0, matplotlib, plotly, openpyxl, pyarrow.
Env casse -> `./scripts/setup_env.sh`.

## 3. Flux de travail data

1. L'utilisateur depose un fichier dans `data/raw/`
2. `.venv/bin/python scripts/profile_data.py` -> rapport dans `analysis/`
3. Analyse approfondie -> note Markdown dans `analysis/`
4. Visuel -> HTML dans `dashboards/`
5. `./scripts/save.sh` pousse le code sur GitHub (les donnees restent locales)

## 4. Sauvegarde

`./scripts/save.sh ["message"]` — commit + push, avec garde-fou anti-secret integre.
Ne jamais faire `git add -A && git push` a la main sans verifier `git status`.

## 5. Backups existants

`~/vault-backups/` contient l'historique Git d'avant le 2026-12-20 :
- `lfg-mao-history-2026-12-20.bundle` — ancien historique complet (124 fichiers, SOPs, dashboards)
- `lfg-mao-dotgit-2026-12-20.tar.gz` — copie brute du `.git`
- `lfg-mao-trash-content-2026-12-20.tar.gz` — 206 fichiers du `.trash` (travail client oct-dec, absent de Git)

Restaurer : `git clone ~/vault-backups/lfg-mao-history-2026-12-20.bundle <dossier>`
Ces archives ne doivent **jamais** etre copiees dans le vault (elles contiennent des donnees clients).

## 6. Langue

Repondre en francais.
