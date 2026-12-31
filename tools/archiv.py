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
# Übersetzungen: Altes entfernen, Vollständigkeit prüfen
for sp in ("en", "it"):
    X = json.load(open(sp + ".json"))
    X["wochen"] = {k: v for k, v in X["wochen"].items() if k in ids}
    X["items"] = {k: v for k, v in X["items"].items() if k in {i["id"] for i in N["items"]}}
    X["folgen"] = {k: v for k, v in X["folgen"].items() if k in {f["datum"] for f in P["folgen"]}}
    fehlt = [i["id"] for i in N["items"] if len(X["items"].get(i["id"], [])) != 3] + [w for w in ids if w not in X["wochen"]]
    for w in N["wochen"]:
        y = X["wochen"].get(w["id"], {})
        if (w["lead"] and not y.get("lead")) or len(y.get("kurz", [])) != len(w["kurz"]): fehlt.append("Woche " + w["id"])
    for f in P["folgen"]:
        k = X["folgen"].get(f["datum"], {}).get("kapitel", [])
        if [len(a["text"]) for a in k] != [len(a["text"]) for a in f["kapitel"]]: fehlt.append("Folge " + f["datum"])
    if len(X["agenda"]) != len(N["agenda"]): fehlt.append("agenda")
    assert not fehlt, f"{sp}.json unvollständig: {fehlt}"
    json.dump(X, open(sp + ".json", "w"), ensure_ascii=False, indent=1)
assert "ß" not in json.dumps([N, P], ensure_ascii=False), "ß gefunden"
teile = []
for k, v in N.items():
    teile.append(json.dumps(k) + ": " + ("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)))
open("news.json", "w").write("{\n" + ",\n".join(teile) + "\n}\n")
json.dump(P, open("podcast.json", "w"), ensure_ascii=False, indent=1)
for m in mp3: os.remove(m)
print("Wochen:", ids, "| Meldungen:", len(N["items"]), "| gelöscht:", weg, mp3)
