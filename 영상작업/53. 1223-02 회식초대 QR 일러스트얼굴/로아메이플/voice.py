# -*- coding: utf-8 -*-
"""음성 + timeline.json.  python.exe -X utf8 run.py voice.py   (문장·목소리·언어는 script.json)"""
import os, json, math
import numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(H)); B = os.path.join(H, "_build")
C = json.load(open(os.path.join(H, "script.json"), encoding="utf-8")); LG = C["lang"]; S = C[LG]
k = st = None
if S["voice"]:
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
    st = sum(k.get_voice_style(n) * w for n, w in S["voice"].items())
def trim(s, sr):
    ix = np.where(np.abs(s) > .01)[0]; return s[max(0, ix[0] - int(.015 * sr)):ix[-1] + int(.06 * sr)]
def say(t, sp):
    s, sr = k.create(t, voice=st, speed=sp, lang=S["tts_lang"]); return trim(s, sr), sr
t, L = .06, []
for i, l in enumerate(S["lines"]):
    parts = l["cap"].replace("*", "").split("|")
    if l.get("wav"):
        s, sr = sf.read(os.path.join(H, l["wav"]), dtype="float32"); s = trim(s.mean(1) if s.ndim > 1 else s, sr); w = [len(p) for p in parts]
    elif k: s, sr = say(l.get("say") or " ".join(parts), l.get("speed", S["speed"])); w = [len(say(p, S["speed"])[0]) for p in parts]
    else: raise SystemExit(f"{LG} {i + 1}번째 대사에 wav 파일을 적어 주세요 (이 PC kokoro에는 이 언어 목소리가 없음)")
    d = len(s) / sr; cut = np.cumsum([0] + w) / sum(w) * d
    hop = int(.01 * sr); e = np.array([np.sqrt(np.mean(s[j:j + hop] ** 2)) for j in range(0, len(s) - hop, hop)]); e = np.convolve(e, np.ones(3) / 3, "same")
    for j in range(1, len(cut) - 1):                       # 가까운 작은 소리 자리로 맞춤
        a = int((cut[j] - .12) * 100); cut[j] = (a + int(np.argmin(e[a:a + 25]))) / 100
    if i: t = t + .3 if l["seg"] != S["lines"][i - 1]["seg"] else t + .12
    sf.write(os.path.join(B, f"l{i}.wav"), s, sr)
    L.append(dict(i=i, seg=l["seg"], start=round(t, 3), dur=round(d, 3), caps=[[c, round(t + a, 3), round(t + b, 3)] for c, a, b in zip(l["cap"].split("|"), cut, cut[1:])])); t += d
T = dict(lang=LG, total=math.ceil((t + .75) * 30) / 30, lines=L)
json.dump(T, open(os.path.join(H, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for l in L:
    for c in l["caps"]: print(f"{c[1]:6.2f}~{c[2]:6.2f}  {c[0]}")
print("전체", T["total"])
