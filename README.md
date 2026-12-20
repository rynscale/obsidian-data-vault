# Vault data — Obsidian + Claude

Poste de travail pour l'analyse de donnees : on depose un fichier, on recoit une note Obsidian exploitable.

## Principe

Ce repo versionne **la machine, pas la matiere**. Le code d'analyse est public ; les donnees ne quittent jamais la machine locale (elles partent vers un repo prive separe).

```
data/raw/      donnees deposees        (local)
data/clean/    donnees nettoyees       (local)
analysis/      rapports generes        (local)
dashboards/    visuels HTML            (local)
exports/       livrables               (local)
notebooks/     exploration             (local)
scripts/       code d'analyse          (public)
```

## Demarrage

```bash
./scripts/setup_env.sh                                  # construit l'env Python
.venv/bin/python scripts/profile_data.py                # profile tout data/raw/
.venv/bin/python scripts/profile_data.py data/raw/x.csv # un fichier precis
./scripts/sync.sh "message"                             # sauvegarde tout
```

## Scripts

| Script | Role |
|---|---|
| `profile_data.py` | Profile un fichier (CSV/Excel/JSON/Parquet) : dimensions, types, taux de remplissage, doublons, stats, apercu. Sort une note Markdown. |
| `sync.sh` | Sauvegarde tout : le code ici, le contenu vers un repo prive. |
| `save.sh` | Commit + push du code, avec garde-fou qui bloque si un secret tente de passer. |
| `backup.sh` | Sauvegarde le contenu du vault vers le repo prive (liste explicite, secrets exclus par construction). |
| `setup_env.sh` | (Re)construit l'environnement Python. |

## Stack

Python 3.11 · pandas · polars · duckdb · matplotlib · plotly · openpyxl · pyarrow
Obsidian + Dataview

## Securite

`.gitignore` exclut par defaut : donnees (`*.csv`, `*.xlsx`, `*.parquet`, `*.db`), secrets (`credentials.md`, `.env`, `*client_secret*.json`, `*.pem`), PII (`*.pdf`, medias) et la config locale.

Verifier avant d'ajouter un fichier :

```bash
git check-ignore -v <fichier>
```
