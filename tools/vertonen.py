import json, re, subprocess, sys
import numpy as np, soundfile as sf
from piper_tts import PiperVoice
# Aufruf: python3 tools/vertonen.py folge.json <Modellordner> <Ausgabe.mp3> <Meta.json>
src, m, mp3, meta = sys.argv[1:5]
F = json.load(open(src))
SAY = {"AI-Update":"Eh-Ei Apdeet", "METR":"Meter", "JFrog":"Dschäi-Frogg", "Anthropic":"Änthroppik", "Claude":"Klohd", "ChatGPT":"Tschätt G P T",
 "Wellhub":"Well-Habb", "Indeed":"Indiid", "OECD":"O-E-C-D", "MIT":"Emm-Ei-Ti", "USA":"U-S-A", "US-":"U-S-", "Research":"Rissörtsch",
 "Nature":"Neetscher", "Junioren":"Junjoren", "Gemini":"Dschemmini", "Cookies":"Kuckies", "Updates":"Apdeets", "Google":"Guhgel"}
def say(t):
    t = re.sub(r"(?<=\d)'(?=\d)", "", t)
    t = re.sub(r"(?<=[A-Za-z] )(\d)\.(\d)(?!\d)", r"\1 Punkt \2", t)
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![A-Za-zÄÖÜäöü])" + re.escape(k) + ("" if k.endswith("-") else r"(?![A-Za-zÄÖÜäöü])"), SAY[k], t)
    return t
V = PiperVoice.load(f"{m}/de_DE-thorsten-high.onnx")
sr = V.config.sample_rate
def speak(t): return np.concatenate([c.audio_float_array for c in V.synthesize(t)])
sil = lambda s: np.zeros(int(sr*s), np.float32)
def chime(notes):
    t = np.arange(int(sr*1.5))/sr; o = np.zeros_like(t)
    for i, f in enumerate(notes):
        u = np.clip(t-i*.16, 0, None); o += np.sin(2*np.pi*f*u)*np.exp(-4*u)*np.minimum(u*80, 1)*.1
    return o.astype(np.float32)
out, n, chap = [], 0, []
def add(a):
    global n
    out.append(a); n += len(a)
add(chime([392, 494, 587, 784])); add(sil(.2))
for i, k in enumerate(F["kapitel"]):
    if i: add(sil(.5)); chap.append(n/sr); add(chime([587, 784])[:int(sr*1.1)])
    else: chap.append(0)
    for p in k["text"]:
        for s in re.split(r"(?<=[.!?:])(?<!\b\d\.)(?<!\b\d\d\.)\s+(?=[A-ZÄÖÜ0-9])", p):
            add(speak(say(s))); add(sil(.28))
        add(sil(.35))
add(chime([784, 587, 392]))
sf.write("/tmp/p.wav", np.concatenate(out), sr)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/tmp/p.wav","-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-ac","1","-b:a","64k","-metadata","title=AI-Update, "+F["titel"],"-metadata","artist=AI-Update",mp3], check=True)
F["audio"] = mp3.split("/")[-1]; F["dauer"] = round(n/sr)
for k, t in zip(F["kapitel"], chap): k["start"] = round(t, 1)
json.dump(F, open(meta, "w"), ensure_ascii=False, indent=1)
print(F["dauer"]//60, "min", F["dauer"]%60, "s", [round(c) for c in chap])
