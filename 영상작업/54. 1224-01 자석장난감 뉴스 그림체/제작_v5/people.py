# -*- coding: utf-8 -*-
"""1224-01 자석장난감 뉴스 (로아메이플 그림체).  run.py build.py sheet 이름 t,t,.. 칸수 너비 | make | audio"""
from core import *
import core
PK = json.load(open(os.path.join(H_, "pick.json"), encoding="utf-8"))
@lru_cache(None)
def hp(n): return Image.open(os.path.join(H_, "heads", n + ".png")).convert("RGBA")
PAD = 60                                                             # 테두리가 잘리지 않게
def pad(im): o = Image.new("RGBA", (1000 + 2 * PAD, 1000 + 2 * PAD), (0, 0, 0, 0)); o.paste(im, (PAD, PAD)); return o
@lru_cache(None)
def hbase(n, dim=1.):
    im = outline(pad(hp(n))); return tint(im, dim)
def tint(im, dim, sat=1.):
    if isinstance(dim, (int, float)): dim = (dim,) * 3
    if dim == (1, 1, 1) and sat == 1: return im
    a = np.asarray(im).astype(np.float32).copy(); g = a[..., :3].mean(2, keepdims=True); a[..., :3] = (g + (a[..., :3] - g) * sat) * np.array(dim, np.float32); return Image.fromarray(a.clip(0, 255).astype(np.uint8), im.mode)
@lru_cache(300)
def head(who, ex, m, dim=1.):
    im = hbase(who + "_base", dim).copy()
    for p in (f"{who}_{ex}", "M_" + m, who + "_top"): im.alpha_composite(tint(hp(p), dim), (PAD, PAD))
    return im
# ---------------- 사람 ----------------
BEAT = dict(A=(.66, 0.), B=(.61, 1.3), C=(.68, .5), D=(.64, 2.1), E=(.59, 3.0), F=(.63, 4.2))   # 사람마다 다른 박자
@lru_cache(None)
def body(n, dim, sat):                                                # 맨 아랫줄을 DN만큼 이어 붙여 화면 끝까지 닿게
    im = tint(Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGBA"), dim, sat); a = np.asarray(im); return Image.fromarray(np.concatenate([a, np.repeat(a[-3:-2], DN, 0)]))
DN = 400
BIG = 1.42                                                           # 진짜 머리보다 몇 배 크게
# v5: 머리는 목에 고정. 강조하는 말(노란 자막)에서만 문장당 1~2번, 아래로 5.5px·0.7도 작은 끄덕임
def _nods():
    o = []
    for l in LN: q = [c[1] for c in l["caps"] if "*" in c[0]]; o += q if len(q) < 3 else [q[0], q[-1]]
    return o
NODS = _nods(); ND = .46
def nod(t): return max([sin(pi * (t - q) / ND) ** 2 for q in NODS if 0 <= t - q < ND] or [0.])
LOG = []
def person(fr, cam, t, who, bod, x, y, hh, ex="calm", mode="listen", dim=1., sat=1., hdim=None, rot=0., amp=1., mouth=None, flip=False, tw=1.):
    """(x,y)=턱 자리, hh=화면 속 그림머리 높이. mode: talk / listen / back / cheer"""
    p = PK[bod]; img = body(bod, dim, sat); per, ph = BEAT[who]; k = hh / (BIG * p["hh"]); cx, cy = p["chin"]; bk = mode == "back"
    if mode == "listen": per *= 1.55
    g = nod(t) if mode == "talk" else 0.; ang = .7 * g; sy = sx = 1.
    fx = -1 if flip else 1; h0 = img.height - DN; bot = (h0 - cy) * k
    MB = cam @ mat(x, y + bot, rot, fx * k, k, cx, h0)       # 몸은 아래를 축으로 ±1도
    n = MB @ np.array([cx, cy, 1.]); hs = hh / 782 * math.sqrt(abs(np.linalg.det(cam[:2, :2]))); hd = dim if hdim is None else hdim
    if isinstance(hd, tuple): hd = tuple(hd)
    if bk: hi, hk = hbase(who + "_back", hd), (who, "bk", hd); py = p.get("hpy", 860)
    else:
        pn = "n" if ex in ("sad", "wow", "firm", "ser") else "p"
        if (t + ph * .7) % (2.1 + ph * .2) < .1 and ex != "wow": ex = "blink"
        i = min(NF - 1, int(t * FPS + .01))
        if mouth is None: mouth = MO[i] if mode == "talk" else [2, 3, 3, 2][int(t * 7.5 + ph) % 4] if mode == "cheer" else 0
        if ex == "wow" and not mouth: mouth = 1
        if ex == "blink": pn = "p" if mode == "cheer" else pn
        hi, hk = head(who, ex, pn + str(mouth), hd), (who, ex, pn, mouth, hd); py = 856
    MH = mat(n[0], n[1] + 5.5 * g, rot + ang, hs * sx, hs * sy, 500 + PAD, py + PAD)
    if bk: blit(fr, hk, hi, MH); blit(fr, (bod, dim, sat), img, MB)
    else:
        blit(fr, (bod, dim, sat), img, MB); blit(fr, hk, hi, MH)
        if "front" in p or "box" in p: blit(fr, (bod + "_front", dim, sat), body(bod + "_front", dim, sat), MB)
