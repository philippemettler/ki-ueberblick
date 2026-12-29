# Behält die 5 neuesten Wochen, löscht Älteres und prüft die Dateien. Aufruf im Hauptordner: python3 tools/archiv.py [Ordner]
import glob, json, os, sys
os.chdir(sys.argv[1] if len(sys.argv) > 1 else ".")
N, P = json.load(open("news.json")), json.load(open("podcast.json"))
N["wochen"] = sorted(N["wochen"], key=lambda w: w["id"], reverse=True)[:5]
ids = [w["id"] for w in N["wochen"]]
weg = [i["id"] for i in N["items"] if i["w"] < ids[-1]]
N["items"] = [i for i in N["items"] if i["w"] >= ids[-1]]
P["folgen"] = sorted((f for f in P["folgen"] if f["datum"] in ids), key=lambda f: f["datum"], reverse=True)
audio = {f["audio"] for f in P["folgen"]}
mp3 = [m for m in glob.glob("podcast-*.mp3") if m not in audio]
K = {"neu", "praxis", "politik", "sicher", "arbeit", "kinder", "mensch", "firma"}
assert len(set(ids)) == len(ids), "Woche doppelt"
assert len({i["id"] for i in N["items"]}) == len(N["items"]), "Meldung doppelt"
for i in N["items"]:
    assert i["w"] in ids and i["k"] in K and i["u"].startswith("https://") and set(i["f"]) <= {"team", "firma", "privat"}, i["id"]
for a in audio: assert os.path.exists(a), a
assert "ß" not in json.dumps([N, P], ensure_ascii=False), "ß gefunden"
teile = []
for k, v in N.items():
    teile.append(json.dumps(k) + ": " + ("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)))
open("news.json", "w").write("{\n" + ",\n".join(teile) + "\n}\n")
json.dump(P, open("podcast.json", "w"), ensure_ascii=False, indent=1)
for m in mp3: os.remove(m)
print("Wochen:", ids, "| Meldungen:", len(N["items"]), "| gelöscht:", weg, mp3)
