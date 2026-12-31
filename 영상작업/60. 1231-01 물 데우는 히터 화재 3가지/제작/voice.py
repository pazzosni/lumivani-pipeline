# -*- coding: utf-8 -*-
"""음성 + timeline.json.  python.exe -X utf8 run.py voice.py   (문장·목소리는 script.json)"""
import os, json, math
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
H = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(H)); B = os.path.join(H, "_build")
S = json.load(open(os.path.join(H, "script.json"), encoding="utf-8"))
k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
ST = {w: sum(k.get_voice_style(n) * a for n, a in v["mix"].items() if a) for w, v in S["voices"].items()}
def trim(s, sr): ix = np.where(np.abs(s) > .01)[0]; return s[max(0, ix[0] - int(.015 * sr)):ix[-1] + int(.06 * sr)]
def say(t, w, sp): s, sr = k.create(t, voice=ST[w], speed=sp, lang="en-us"); return trim(s, sr), sr
FIX = {"AT&T": "A T and T", "$1,290": "one thousand two hundred ninety dollars", "$1,000": "a thousand dollars", "“": "", "”": "", "’": "'", "PIN": "pin", "Yazio": "Yahtzee-oh", "26.5 million": "twenty-six point five million", "tear": "tare", "CPSC.gov/recalls.": "C P S C dot gov, slash recalls.", "7,000": "seven thousand", "SHEIN": "Sheein", "ER.": "E R.", "U.S.": "U S", "24th,": "twenty-fourth,", "2026.": "twenty twenty-six."}
def sp_(p):
    for a, b in FIX.items(): p = p.replace(a, b)
    return p
t, L = .05, []; GAP = S.get("gap", .16)
for i, l in enumerate(S["lines"]):
    parts = l["cap"].replace("*", "").split("|"); w = l["who"]; sp = l.get("speed", S["voices"][w]["speed"])
    s, sr = say(l.get("say") or " ".join(parts).replace("tear", "tare"), w, sp); ws = [len(say(sp_(p), w, sp)[0]) for p in parts]; d = len(s) / sr
    if i == 0 and d > 2.75: s, sr = say(l.get("say") or " ".join(parts), w, sp * d / 2.7); d = len(s) / sr     # 훅은 3초 안
    cut = np.cumsum([0] + ws) / sum(ws) * d; hop = int(.01 * sr); e = np.array([np.sqrt(np.mean(s[j:j + hop] ** 2)) for j in range(0, len(s) - hop, hop)]); e = np.convolve(e, np.ones(3) / 3, "same")
    for j in range(1, len(cut) - 1):
        a = max(0, int((cut[j] - .14) * 100)); cut[j] = (a + int(np.argmin(e[a:a + 28]))) / 100
    if i: t += .3 if i == 1 else GAP
    sf.write(os.path.join(B, f"l{i}.wav"), s, sr)
    L.append(dict(i=i, who=w, start=round(t, 3), dur=round(d, 3), caps=[[c, round(t + a, 3), round(t + b, 3)] for c, a, b in zip(l["cap"].split("|"), cut, cut[1:])])); t += d
T = dict(total=math.ceil((t + .27) * 30) / 30, lines=L); json.dump(T, open(os.path.join(H, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for l in L: print(l["i"], l["who"], " / ".join(f"{c[1]:.2f} {c[0]}" for c in l["caps"]), f"~{l['start']+l['dur']:.2f}")
print("전체", T["total"])
