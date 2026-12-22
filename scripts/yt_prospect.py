#!/usr/bin/env python3
"""
yt_prospect.py — recherche YouTube FR + stats de chaines via l'API Data v3.
Restaure les 3 filtres impossibles sans cle : abonnes, activite 90j, frequence 60j.

Usage:
    .venv/bin/python scripts/yt_prospect.py "investissement immobilier halal" "sous-location professionnelle"
    .venv/bin/python scripts/yt_prospect.py --channel UCxxxx        # stats d'une chaine precise
"""
import os, sys, json, pathlib, datetime, urllib.parse, urllib.request, urllib.error

VAULT = pathlib.Path(__file__).resolve().parent.parent
API = "https://www.googleapis.com/youtube/v3"


def load_key() -> str:
    env = VAULT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("YOUTUBE_API_KEY"):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
                if k:
                    return k
    k = os.environ.get("YOUTUBE_API_KEY", "")
    if not k:
        sys.exit("Aucune cle. Colle-la dans .env :  YOUTUBE_API_KEY=\"...\"")
    return k


KEY = load_key()


def call(endpoint: str, **params) -> dict:
    params["key"] = KEY
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        try:
            msg = json.loads(body)["error"]["message"]
        except Exception:
            msg = body[:300]
        sys.exit(f"Erreur API ({e.code}) : {msg}")


def search_channels(q: str, days: int = 90, n: int = 25) -> list[str]:
    """Chaines FR ayant publie dans les `days` derniers jours."""
    after = (datetime.datetime.now(datetime.timezone.utc)
             - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids, token = [], None
    while len(ids) < n:
        p = dict(part="snippet", q=q, type="video", maxResults=50,
                 publishedAfter=after, relevanceLanguage="fr", regionCode="FR",
                 order="relevance")
        if token:
            p["pageToken"] = token
        r = call("search", **p)
        for it in r.get("items", []):
            cid = it["snippet"]["channelId"]
            if cid not in ids:
                ids.append(cid)
        token = r.get("nextPageToken")
        if not token:
            break
    return ids[:n]


def channel_stats(ids: list[str]) -> list[dict]:
    out = []
    for i in range(0, len(ids), 50):
        r = call("channels", part="snippet,statistics,contentDetails",
                 id=",".join(ids[i:i + 50]), maxResults=50)
        out += r.get("items", [])
    return out


def upload_rhythm(uploads_playlist: str, days: int = 60) -> tuple[int, str]:
    """Nombre de videos sur `days` jours + date de la derniere."""
    r = call("playlistItems", part="snippet", playlistId=uploads_playlist, maxResults=50)
    items = r.get("items", [])
    if not items:
        return 0, "non verifie"
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    dates = []
    for it in items:
        try:
            dates.append(datetime.datetime.fromisoformat(
                it["snippet"]["publishedAt"].replace("Z", "+00:00")))
        except Exception:
            pass
    if not dates:
        return 0, "non verifie"
    return sum(1 for d in dates if d >= cutoff), max(dates).strftime("%Y-%m-%d")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)

    if args[0] == "--channel":
        rows = channel_stats(args[1:])
        queries = ["(chaines fournies)"]
    else:
        queries = args
        ids = []
        for q in queries:
            print(f"  recherche : {q}")
            ids += [c for c in search_channels(q) if c not in ids]
        print(f"  {len(ids)} chaines actives (90j) trouvees")
        rows = channel_stats(ids)

    data = []
    for ch in rows:
        st, sn = ch.get("statistics", {}), ch.get("snippet", {})
        if st.get("hiddenSubscriberCount"):
            subs = "masque"
        else:
            subs = int(st.get("subscriberCount", 0))
        pl = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        n60, last = upload_rhythm(pl) if pl else (0, "non verifie")
        data.append({
            "nom": sn.get("title", "non verifie"),
            "url": f"https://www.youtube.com/channel/{ch['id']}",
            "abonnes": subs,
            "videos": int(st.get("videoCount", 0)),
            "vues": int(st.get("viewCount", 0)),
            "videos_60j": n60,
            "derniere": last,
            "pays": sn.get("country", "non verifie"),
            "desc": (sn.get("description", "") or "").replace("\n", " ")[:200],
        })

    data.sort(key=lambda r: (r["abonnes"] if isinstance(r["abonnes"], int) else -1), reverse=True)

    today = datetime.date.today().isoformat()
    out = VAULT / "prospection"
    out.mkdir(exist_ok=True)
    dest = out / f"youtube-{today}.md"
    L = [f"# YouTube — chaines actives (90 j)", "",
         f"- Requetes : {', '.join(queries)}", f"- Date : {today}",
         f"- Chaines : {len(data)}", "",
         "| Chaine | Abonnes | Videos | Vues | Vidéos 60j | Derniere | Pays | URL |",
         "|---|---:|---:|---:|---:|---|---|---|"]
    for r in data:
        subs = f"{r['abonnes']:,}" if isinstance(r["abonnes"], int) else r["abonnes"]
        L.append(f"| {r['nom']} | {subs} | {r['videos']:,} | {r['vues']:,} | "
                 f"{r['videos_60j']} | {r['derniere']} | {r['pays']} | {r['url']} |")
    L += ["", "## Descriptions", ""]
    for r in data:
        L.append(f"- **{r['nom']}** — {r['desc'] or 'non verifie'}")
    dest.write_text("\n".join(L), encoding="utf-8")
    print(f"  -> {dest.relative_to(VAULT)}")

    seuil = [r for r in data if isinstance(r["abonnes"], int) and r["abonnes"] >= 10000]
    actifs = [r for r in seuil if r["videos_60j"] >= 8]
    print(f"  {len(seuil)} chaines >= 10 000 abonnes | {len(actifs)} postent >= 1x/semaine sur 60j")


if __name__ == "__main__":
    main()
