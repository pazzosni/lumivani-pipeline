# -*- coding: utf-8 -*-
"""입 벌림 재기: run.py sync.py 이름_NN …  → 얼굴(안경·코)을 따라가며 입 상자를 잘라 입 안 어두운 넓이를 재고, 목소리 크기와 어긋남(초)을 구함. preview/sync_<이름>.jpg = 프레임별 입 + 파형"""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
from scipy.ndimage import gaussian_filter1d as g1
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(H, "s2v.json"))); w, h = 640, 1136; LAG = 1 / 16                                    # 뽑을 때 앞 1장을 더 버려서 k번 프레임의 때 = t0 + k/16 + LAG
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=640:1136", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)
A = np.asarray(Image.open(os.path.join(H, "그림", "anchor.png")).convert("RGB").resize((w, h), Image.LANCZOS)); K = w / 768 / 2          # preview/mon.png 는 768폭의 2배
FB = [round(v * K) for v in (570, 840, 1050, 1060)]; MB = [round(v * K) for v in (690, 1055, 960, 1235)]                                         # 안경~코 / 입~턱
gr = lambda a: a.astype(np.float32) @ np.array([.3, .59, .11], np.float32)
def track(F):
    T = gr(A)[FB[1]:FB[3], FB[0]:FB[2]]; T = T - T.mean(); th, tw = T.shape; m = 70; o = []; px, py = FB[0], FB[1]
    for f in F:
        y0, x0 = max(0, py - m), max(0, px - m); R = gr(f)[y0:py + th + m, x0:px + tw + m]; one = np.ones_like(T); c = fftconvolve(R, T[::-1, ::-1], "valid"); s = fftconvolve(R, one, "valid"); q = fftconvolve(R * R, one, "valid"); n = c / np.sqrt(np.maximum(q - s * s / T.size, 1)) / np.sqrt((T * T).sum())
        j, i = np.unravel_index(n.argmax(), n.shape); px, py = x0 + i, y0 + j; o.append((px - FB[0], py - FB[1], float(n.max())))
    return o
def mouths(F, tr): return [np.asarray(Image.fromarray(f).crop((MB[0] + dx, MB[1] + dy, MB[2] + dx, MB[3] + dy))) for f, (dx, dy, _) in zip(F, tr)]
def opening(M, quiet=None):                                             # 다문 입(조용한 때의 평균)과 얼마나 다른가. 이가 보이는 벌림도 잡힘
    G = np.stack([gr(a) for a in M]); G = G - np.median(G, (1, 2), keepdims=True); H_, W_ = G.shape[1:]; G = G[:, int(H_ * .15):int(H_ * .75), int(W_ * .2):int(W_ * .8)]
    ref = G[quiet].mean(0) if quiet is not None and quiet.any() else np.median(G, 0); return np.abs(G - ref).mean((1, 2))
def env(n, N, fps=16):
    n = S[n].get("src", n); a, r = sf.read(os.path.join(H, "_build", "s_%s.wav" % n)); a = np.r_[a, np.zeros(r)]; return np.array([np.sqrt(np.mean(a[int(max(0, (i - .5) / fps * r)):int((i + .5) / fps * r) + 1] ** 2)) for i in range(N)])
def one(name):
    name, _, v = name.partition(":"); n = v or name.rsplit("_", 1)[0]; F = rd(os.path.join(H, "후보v2", name + ".mp4")); N = len(F); tr = track(F); M = mouths(F, tr); op = opening(M); q = S.get(n)
    if not q: print(name, N, "추적", round(min(t[2] for t in tr), 2), np.round(op, 3)[:20]); return M
    e = env(n, N + 1)[1:]; op = opening(M, e < e.max() * .03); i0, i1 = max(0, round((q["a"] - q["t0"]) * 16) - 2), min(N, round((q["z"] - q["t0"]) * 16) + 2); t = np.arange(N) / 16 + LAG; L = np.arange(-.25, .2501, .01); a = g1(op, .7)[i0:i1]; r = [np.corrcoef(a, np.interp(t[i0:i1] - x, t, g1(e, .7)))[0, 1] for x in L]; b = int(np.argmax(r))
    quiet = e < e.max() * .04; print(name, v, "%d장 추적 %.2f | 입이 소리보다 %+.2f초 (상관 %.2f, 0초일 때 %.2f) | 조용할 때 벌림 %.1f / 말할 때 %.1f" % (N, min(x[2] for x in tr), L[b], r[b], r[25], op[i0:i1][quiet[i0:i1]].mean() if quiet[i0:i1].any() else -1, op[i0:i1][~quiet[i0:i1]].mean()), flush=True)
    c = 13; cw, ch = 150, round(150 * M[0].shape[0] / M[0].shape[1]); R = -(-(i1 - i0) // c); Z = Image.new("RGB", (c * cw, R * (ch + 62)), (16, 16, 20)); d = ImageDraw.Draw(Z); caps = [(x, p, y) for l in json.load(open(os.path.join(H, "timeline.json"), encoding="utf-8"))["lines"] for x, p, y in l["caps"]]
    for k, i in enumerate(range(i0, i1)):
        x, y = k % c * cw, k // c * (ch + 62); T = q["t0"] + i / 16 + LAG; Z.paste(Image.fromarray(M[i]).resize((cw - 2, ch), Image.LANCZOS), (x, y)); d.rectangle([x, y + ch + 40 - 38 * e[i] / e.max(), x + cw - 3, y + ch + 40], (90, 200, 120)); d.rectangle([x, y + ch + 40 - 38 * op[i] / max(op.max(), 1e-6), x + 40, y + ch + 40], (240, 90, 90))
        u = [s for s, p, z in caps if p <= T < z]; d.text((x + 2, y + ch + 44), "%.2f %s" % (T, u[0].replace("*", "")[:16] if u else ""), (255, 255, 255), font_size=13)
    Z.save(os.path.join(H, "preview", "sync_%s.jpg" % (name + v)), quality=90); return M
if __name__ == "__main__":
    for x in sys.argv[1:]: M = one(x)
