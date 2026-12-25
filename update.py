import json, time, urllib.request, urllib.error
from pathlib import Path

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "roblox-hub"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

games = json.loads(Path("games.json").read_text(encoding="utf-8"))
out = Path("data.json")
data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
places = sorted({str(g["p"]) for g in games if g["p"] > 0})

# 1. Look up each new game's universe ID once; stop politely if rate limited.
for p in places:
    if data.get(p, {}).get("u"):
        continue
    try:
        u = get(f"https://apis.roblox.com/universes/v1/places/{p}/universe")["universeId"]
        if u:
            data.setdefault(p, {})["u"] = u
        time.sleep(1)
    except urllib.error.HTTPError as e:
        print("lookup", p, e.code)
        if e.code == 429:
            break
    except Exception as e:
        print("lookup", p, e)

# 2. Stats and thumbnails, 50 games per request. Old values stay if a request fails.
ids = {str(data[p]["u"]): p for p in places if data.get(p, {}).get("u")}
keys = list(ids)
for i in range(0, len(keys), 50):
    batch = ",".join(keys[i:i + 50])
    try:
        for x in get(f"https://games.roblox.com/v1/games?universeIds={batch}")["data"]:
            data[ids[str(x["id"])]].update(
                playing=x["playing"], visits=x["visits"], max=x["maxPlayers"],
                by=x["creator"]["name"], desc=(x["description"] or "")[:600])
    except Exception as e:
        print("stats", e)
    try:
        url = ("https://thumbnails.roblox.com/v1/games/multiget/thumbnails?universeIds="
               f"{batch}&countPerResult=1&defaults=true&size=768x432&format=Png")
        for x in get(url)["data"]:
            t = x.get("thumbnails") or []
            if t and t[0].get("state") == "Completed":
                data[ids[str(x["universeId"])]]["img"] = t[0]["imageUrl"]
    except Exception as e:
        print("thumbs", e)
    time.sleep(2)

out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
print(sum("img" in v for v in data.values()), "of", len(places), "have art")
