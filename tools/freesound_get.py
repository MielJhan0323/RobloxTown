"""Download CC0 sound effects from Freesound (API key is injected by the session proxy).
python tools/freesound_get.py <out_dir> name="query"[:maxsec] ...  -> <out_dir>/<name>.mp3 + credits.json"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path

API = "https://freesound.org/apiv2/search/text/"


def get(url):
    req = urllib.request.Request(url, headers={"Authorization": "Token proxy-injected", "User-Agent": "sfx-fetch"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    credits = json.loads((out / "credits.json").read_text()) if (out / "credits.json").exists() else {}
    for arg in sys.argv[2:]:
        name, q = arg.split("=", 1)
        mx = 6.0
        if ":" in q:
            q, mx = q.rsplit(":", 1); mx = float(mx)
        flt = f'license:"Creative Commons 0" duration:[0.1 TO {mx}]'
        url = API + "?" + urllib.parse.urlencode({"query": q, "filter": flt, "sort": sys.argv[0] and __import__("os").environ.get("FS_SORT", "downloads_desc"),
                                                   "fields": "id,name,username,duration,previews,url", "page_size": 5})
        res = json.loads(get(url)).get("results", [])
        if not res:
            print(f"{name}: NOTHING for '{q}'"); continue
        r = res[0]
        (out / f"{name}.mp3").write_bytes(get(r["previews"]["preview-hq-mp3"]))
        credits[name] = {"query": q, "id": r["id"], "title": r["name"], "by": r["username"], "url": r["url"],
                         "sec": round(r["duration"], 2), "license": "CC0"}
        print(f"{name}: {r['name']} ({r['duration']:.1f}s) by {r['username']}")
    (out / "credits.json").write_text(json.dumps(credits, indent=1))


if __name__ == "__main__":
    main()
