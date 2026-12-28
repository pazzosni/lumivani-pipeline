# 완성본 화면의 앵커가 원본 클립의 몇 초인지 되찾아 시간 밀림을 잰다: run.py lagchk.py 완성본
import sys, io, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from sync import rd, S, H, LAG, gr
import os
V = sys.argv[1]
def fr(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", V, "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout)).convert("RGB")
def nz(a): a = a - a.mean(); return a / (a.std() + 1e-6)
def box(im, k): return nz(gr(np.asarray(im.resize((96, 72), Image.LANCZOS))))
def go(name, clip, full, ts):
    F = rd(os.path.join(H, "후보v2", clip + ".mp4")); q = S[name]; o = []
    # 얼굴 상자(원본 640x1136 기준) → 완성본 자리
    b = (225, 335, 425, 485); src = np.stack([box(Image.fromarray(f).crop(b), 0) for f in F]); src = src - src.mean(0)
    with ThreadPoolExecutor(8) as ex: im = list(ex.map(fr, ts))
    X = [box(i.crop(full(b)), 0) for i in im]; X = np.stack(X); X = X - X.mean(0)
    for t, x in zip(ts, X): c = (src * x).sum((1, 2)) / np.sqrt((src ** 2).sum((1, 2)) * (x ** 2).sum()); j = int(c.argmax()); j2 = min(max(j, 1), len(c) - 2); d = (c[j2 - 1] - c[j2 + 1]) / (2 * (c[j2 - 1] - 2 * c[j2] + c[j2 + 1]) + 1e-9); o.append(q["t0"] + (j2 + np.clip(d, -1, 1)) / 16 + LAG - t)
    print(name, clip, "화면이 가리키는 때 - 실제 때(초): 가운데 %+.3f" % np.median(o), np.round(o, 2))
k = 1080 / 640; fs = lambda b: tuple(v * k for v in b)
def tv(b, W=1080, HH=1920):                                            # TV 속: tvpic 이 720폭 그림의 y=.147h 부터 TV 폭에 맞춰 줄임
    tw = 436 / 768 * W; x0 = 374 / 768 * W - tw / 2; y0 = 564 / 1360 * HH - 322 / 1360 * HH / 2; s = tw / 640; return (x0 + b[0] * s, y0 + (b[1] - .147 * 1136) * s, x0 + b[2] * s, y0 + (b[3] - .147 * 1136) * s)
def z3(b): z = 1.10; cw, ch = 640 / z, 1136 / z; x0 = .5 * 640 - cw / 2; y0 = min(max(.33 * 1136 - ch / 2, 0), 1136 - ch); return tuple(v * k for v in ((b[0] - x0) * z, (b[1] - y0) * z, (b[2] - x0) * z, (b[3] - y0) * z))
import json; C = json.load(open(os.path.join(H, "cuts.json"), encoding="utf-8"))["clips"]; R = lambda a, z: np.round(np.arange(a, z, .1), 2)
J = [("v1", tv, R(.5, .95)), ("v2", fs, R(4.9, 5.95)), ("v3", z3, R(18.6, 20.2)), ("v5", tv, R(33.3, 37.6)), ("v6", tv, R(37.9, 39.0))]
with ThreadPoolExecutor(5) as ex: list(ex.map(lambda a: go(a[0], C[a[0]]["file"], a[1], a[2]), J))
