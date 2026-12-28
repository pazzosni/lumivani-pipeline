# 자막이 나오는 시각을 실제 말과 맞추기: 조각별로 따로 만든 소리를 이어 붙인 것과 문장 소리를 DTW로 맞춘다. run.py align.py [write]
import json, sys, os, numpy as np, soundfile as sf
import voice as V   # 음성을 다시 만들고 timeline.json도 새로 쓴다
from voice import S, T, B, sp_, say
def feat(s, sr, hop=.01):
    n = int(.025 * sr); h = int(hop * sr); s = np.pad(s, (n // 2, n)); f = np.abs(np.fft.rfft(np.stack([s[i:i + n] * np.hanning(n) for i in range(0, len(s) - n, h)]), 1024)) ** 2
    mel = np.linspace(0, 2595 * np.log10(1 + 8000 / 700), 34); hz = 700 * (10 ** (mel / 2595) - 1); b = hz / (sr / 2) * 512; k = np.arange(513)[:, None]
    M = np.maximum(0, np.minimum((k - b[:-2]) / (b[1:-1] - b[:-2]), (b[2:] - k) / (b[2:] - b[1:-1]))); L = np.log(f @ M + 1e-5); c = L @ np.cos(np.pi * np.outer(np.arange(32) + .5, np.arange(1, 14)) / 32); return (c - c.mean(0)) / (c.std(0) + 1e-6)
for l, tl in zip(S["lines"], T["lines"]):
    parts = l["cap"].replace("*", "").split("|"); w = l["who"]; sp = l.get("speed", S["voices"][w]["speed"]); s, sr = sf.read(os.path.join(B, f"l{tl['i']}.wav"))
    ps = [say(sp_(p), w, sp)[0] for p in parts]; a = feat(np.concatenate(ps), sr); b = feat(s, sr); D = ((a[:, None] - b[None]) ** 2).sum(2) ** .5; C = np.full((len(a) + 1, len(b) + 1), 1e9); C[0, 0] = 0
    for i in range(len(a)):
        for j in range(len(b)): C[i + 1, j + 1] = D[i, j] + min(C[i, j], C[i, j + 1] + .5, C[i + 1, j] + .5)
    i, j, path = len(a), len(b), {}
    while i and j: path[i - 1] = j - 1; i, j = min(((i - 1, j - 1), (i - 1, j), (i, j - 1)), key=lambda q: C[q])
    cut = [path[min(len(a) - 1, int(x / sr * 100))] / 100 for x in np.cumsum([0] + [len(p) for p in ps])[1:-1]]; old = [round(c[1] - tl["start"], 2) for c in tl["caps"][1:]]
    h = 240; q = [np.sqrt(np.mean(s[z:z + h] ** 2)) < .012 for z in range(0, len(s) - h, h)] + [False]; z0 = None      # 쉬는 곳이면 다음 말이 시작될 때 자막을 바꾼다
    for z, v in enumerate(q):
        if v and z0 is None: z0 = z
        if not v and z0 is not None:
            if z - z0 >= 10: cut = [z / 100 - .03 if z0 / 100 - .06 <= c <= z / 100 + .06 else c for c in cut]
            z0 = None
    print(tl["i"], "지금", old, "맞춤", cut)
    if "write" in sys.argv:
        e = [tl["start"]] + [round(tl["start"] + c, 3) for c in cut] + [round(tl["start"] + tl["dur"], 3)]
        for q, c in enumerate(tl["caps"]): c[1], c[2] = e[q], e[q + 1]
if "write" in sys.argv: json.dump(T, open("timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
