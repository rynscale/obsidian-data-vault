#!/usr/bin/env python3
"""
profile_data.py — depose un fichier, recois un rapport.

Usage:
    python3 scripts/profile_data.py data/raw/mon_fichier.csv
    python3 scripts/profile_data.py            # profile TOUT data/raw/

Lit .csv .tsv .xlsx .json .parquet, ecrit une note Markdown dans analysis/.
"""
import sys, os, pathlib, datetime

try:
    import pandas as pd
except ImportError:
    sys.exit("Env Python absent. Lance : ./scripts/setup_env.sh")

VAULT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = VAULT / "data/raw", VAULT / "analysis"


def load(p: pathlib.Path) -> pd.DataFrame:
    s = p.suffix.lower()
    if s == ".csv":
        for enc in ("utf-8", "latin-1", "utf-16"):
            for sep in (",", ";", "\t", "|"):
                try:
                    df = pd.read_csv(p, encoding=enc, sep=sep, low_memory=False)
                    if df.shape[1] > 1:
                        return df
                except Exception:
                    continue
        return pd.read_csv(p, encoding="latin-1", engine="python", on_bad_lines="skip")
    if s == ".tsv":
        return pd.read_csv(p, sep="\t", low_memory=False)
    if s in (".xlsx", ".xls"):
        return pd.read_excel(p)
    if s == ".json":
        return pd.read_json(p)
    if s == ".parquet":
        return pd.read_parquet(p)
    raise ValueError(f"format non gere : {s}")


def profile(p: pathlib.Path) -> pathlib.Path:
    df = load(p)
    today = datetime.date.today().isoformat()
    L = [
        f"# Profil — {p.name}",
        "",
        f"- **Fichier** : `{p.relative_to(VAULT)}`",
        f"- **Analyse le** : {today}",
        f"- **Dimensions** : {len(df):,} lignes x {len(df.columns)} colonnes",
        f"- **Memoire** : {df.memory_usage(deep=True).sum() / 1e6:.1f} Mo",
        "",
        "## Colonnes",
        "",
        "| Colonne | Type | Remplies | Vides | Valeurs uniques | Exemple |",
        "|---|---|---|---|---|---|",
    ]
    for c in df.columns:
        col = df[c]
        nn, nu = col.notna().sum(), col.nunique(dropna=True)
        ex = str(col.dropna().iloc[0])[:40].replace("|", "\\|") if nn else "—"
        pct = (len(df) - nn) / len(df) * 100 if len(df) else 0
        L.append(f"| `{c}` | {col.dtype} | {nn:,} | {pct:.0f}% | {nu:,} | {ex} |")

    num = df.select_dtypes("number")
    if not num.empty:
        L += ["", "## Statistiques (colonnes numeriques)", "", num.describe().T.round(2).to_markdown()]

    flags = []
    if (d := df.duplicated().sum()):
        flags.append(f"- {d:,} lignes strictement dupliquees")
    if (br := df.isna().all(axis=1).sum()):
        flags.append(f"- {br:,} lignes entierement vides")
    for c in df.columns:
        r = df[c].isna().mean() if len(df) else 0
        if df[c].isna().all():
            flags.append(f"- `{c}` est entierement vide")
        elif r > 0.5:
            flags.append(f"- `{c}` vide a {r*100:.0f}% — colonne peu exploitable")
        elif r > 0:
            flags.append(f"- `{c}` : {df[c].isna().sum():,} valeur(s) manquante(s) ({r*100:.0f}%)")
    for c in df.select_dtypes("number").columns:
        if (neg := (df[c] < 0).sum()):
            flags.append(f"- `{c}` contient {neg:,} valeur(s) negative(s)")
    for c in df.select_dtypes(include=["object", "str"]).columns:
        nb = df[c].dropna().astype(str)
        if len(nb) and (ws := (nb != nb.str.strip()).sum()):
            flags.append(f"- `{c}` : {ws:,} valeur(s) avec espaces en trop")
    L += ["", "## Points d'attention", ""] + (flags or ["- Rien a signaler."])
    L += ["", "## Apercu", "", df.head(10).to_markdown(index=False)]

    OUT.mkdir(exist_ok=True)
    dest = OUT / f"profil-{p.stem}-{today}.md"
    dest.write_text("\n".join(L), encoding="utf-8")
    return dest


def main():
    args = sys.argv[1:]
    if args:
        targets = [pathlib.Path(a) if os.path.isabs(a) else VAULT / a for a in args]
    else:
        RAW.mkdir(parents=True, exist_ok=True)
        targets = [f for f in sorted(RAW.iterdir())
                   if f.suffix.lower() in {".csv", ".tsv", ".xlsx", ".xls", ".json", ".parquet"}]
    if not targets:
        print(f"Aucun fichier a analyser. Depose tes donnees dans {RAW.relative_to(VAULT)}/")
        return
    for t in targets:
        if not t.exists():
            print(f"  introuvable : {t}")
            continue
        try:
            print(f"  OK  {t.name} -> {profile(t).relative_to(VAULT)}")
        except Exception as e:
            print(f"  ERR {t.name} : {e}")


if __name__ == "__main__":
    main()
