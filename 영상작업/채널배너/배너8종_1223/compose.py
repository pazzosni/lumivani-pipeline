# -*- coding: utf-8 -*-
"""배너 합치기·내보내기 (CPU 만 사용). SNS 크기마다 루미 칸 / 글씨 칸 / 바니 칸을 따로 잡아 그림을 놓는다.
사용: compose.py sources.json 결과폴더 [--only 01,05]
sources.json 상자(L,R)= 얼굴·귀·행동 소품을 모두 감싼 [x0,y0,x1,y1] (원본 그림 좌표).
 type single: src 한 장에 L,R / wall·cups·diag·chase: srcL,srcR 두 장, L 은 srcL 좌표, R 은 srcR 좌표. cups 는 cupL,cupR = 실이 묶일 점.
 선택: letter_w {"유튜브":720}, letter_dy, under ["dark"|"light", 세기], s {"유튜브":0.95} (인물 크기 배율)"""
import os, sys, json, glob, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); CREAM = (255, 246, 226); RED = (206, 60, 52)
# 캔버스, 안전 영역, 루미 칸, 바니 칸, 글씨 가운데, 글씨 폭. 페이스북 avoid = 프로필 사진이 덮는 자리(가정)
F = {
 "유튜브":   dict(size=(2560, 1440), safe=(508, 509, 2052, 931), L=(520, 519, 888, 921), R=(1672, 519, 2040, 921), c=(1280, 720), w=740),
 "페이스북": dict(size=(1640, 720), safe=(180, 48, 1460, 672), L=(192, 60, 512, 530), R=(1128, 60, 1448, 530), c=(820, 300), w=590, avoid=(0, 540, 420, 720)),
 "틱톡":     dict(size=(1920, 1080), safe=(0, 197, 1920, 883), L=(40, 217, 490, 863), R=(1430, 217, 1880, 863), c=(960, 540), w=880),
 "인스타":   dict(size=(3240, 1440), safe=(0, 0, 3240, 1440), L=(80, 230, 1000, 1210), R=(2240, 230, 3160, 1210), c=(1620, 720), w=900, cuts=(1080, 2160))}
WARN = []; KMIN = .85; PLAN = None   # PLAN = {} 이면 그림 없이 필요한 배경 범위만 모은다 (extend.py)
def warn(*a): WARN.append(" ".join(map(str, a))); print("  주의:", WARN[-1], flush=True)
def cen(b): return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
def grow(a, p, need, ax):
    """모자란 쪽을 채운다. 화면에 보이는 모자람이면 가장자리 띠를 조금 늘여 거울 자국을 없애고, 안 보이는 쪽이면 뒤집어 채운다."""
    for i in (0, 1):
        if not p[i]: continue
        q, n = p[i], a.shape[ax]; b = min(4 * q, n // 4); st = 3 < need[i] and q <= need[i] + 3 and q <= 260
        if not st: a = np.pad(a, [((q, 0) if i == 0 else (0, q)) if d == ax else (0, 0) for d in range(3)], mode="reflect"); continue
        cut = lambda u, v: a[:, u:v] if ax else a[u:v]; band, rest = (cut(0, b), cut(b, n)) if i == 0 else (cut(n - b, n), cut(0, n - b))
        im = Image.fromarray(band); w = np.asarray(im.resize((b + q, im.height) if ax else (im.width, b + q), Image.LANCZOS)); a = np.concatenate([w, rest] if i == 0 else [rest, w], ax)
    return a
def sample(src, box, size, tag, see=None):
    """원본의 box 를 size 로. 원본 밖이면 가장자리를 늘여 채우고 알린다 (실제 그림에서는 넓히기를 먼저 해야 한다)."""
    if PLAN is not None: return Image.new("RGB", size)
    x0, y0, x1, y1 = box; p = [max(0, int(np.ceil(v))) + 1 if v > 0 else 0 for v in (-x0, -y0, x1 - src.width, y1 - src.height)]
    if any(p):
        k = (x1 - x0) / size[0]; a, b = see or (0, size[0]); need = [max(0, p[0] - round(a * k)), p[1], max(0, p[2] - round((size[0] - b) * k)), p[3]]   # 화면에 보이는 만큼만
        if max(need) > 260: warn(tag, "배경 모자람 (왼 위 오른 아래, 원본 px)", need)
        src = Image.fromarray(grow(grow(np.asarray(src), (p[0], p[2]), (need[0], need[2]), 1), (p[1], p[3]), (need[1], need[3]), 0))
        x0 += p[0]; x1 += p[0]; y0 += p[1]; y1 += p[1]
    return src.resize(size, Image.LANCZOS, box=(x0, y0, min(x1, src.width), min(y1, src.height)))
def place_one(src, b, cell, size, mul, tag, see=None):
    s = min((cell[2] - cell[0]) / (b[2] - b[0]), (cell[3] - cell[1]) / (b[3] - b[1])) * mul
    (cx, cy), (bx, by) = cen(cell), cen(b); x0, y0 = bx - cx / s, by - cy / s
    if PLAN is not None:
        q = PLAN.setdefault(tag.split()[-1], []); q.append((x0 + (see or (0, 0))[0] / s, y0, x0 + (see or (0, size[0]))[1] / s, y0 + size[1] / s))
    im = sample(src, (x0, y0, x0 + size[0] / s, y0 + size[1] / s), size, tag, see)
    f = lambda x, y: ((x - x0) * s, (y - y0) * s)
    return im, f(b[0], b[1]) + f(b[2], b[3]), f
def place_single(src, L, R, f, mul, tag, keep=None, dx=0):
    """루미·바니를 각자 칸에 맞추고 둘 사이 배경만 가로로 늘이거나 줄인다."""
    W, H = f["size"]; top, bot = min(L[1], R[1]), max(L[3], R[3])
    s = min(min((c[2] - c[0]) / (b[2] - b[0]) for c, b in ((f["L"], L), (f["R"], R))), (f["L"][3] - f["L"][1]) / (bot - top)) * mul
    lc, rc = cen(f["L"])[0] + dx, cen(f["R"])[0]; m = 12; xa, xb = keep or L[2] + m, R[0] - m; gap = xb - xa   # keep: 꼬리까지 늘이지 않을 원본 x, dx: 루미를 옮길 거리
    side = xa - cen(L)[0] + cen(R)[0] - xb; s = min(s, (rc - lc) / (KMIN * gap + side))   # 가운데가 KMIN 보다 눌리면 인물을 조금 줄인다
    a, b = round(lc + (xa - cen(L)[0]) * s), round(rc + (xb - cen(R)[0]) * s)
    k = (b - a) / ((xb - xa) * s); print("  %s 인물 배율 %.2f, 가운데 배경 가로 배율 %.2f" % (tag, s, k))
    if not .75 <= k <= 1.35: warn(tag, "가운데 배경 가로 배율 %.2f (0.75~1.35 밖, 간격이 맞는 후보로 바꾸기)" % k)
    y0 = (top + bot) / 2 - cen(f["L"])[1] / s; y1 = y0 + H / s; o = Image.new("RGB", (W, H))
    o.paste(sample(src, (xa - a / s, y0, xa, y1), (a, H), tag + " 왼쪽"), (0, 0))
    o.paste(sample(src, (xa, y0, xb, y1), (b - a, H), tag + " 가운데"), (a, 0))
    o.paste(sample(src, (xb, y0, xb + (W - b) / s, y1), (W - b, H), tag + " 오른쪽"), (b, 0))
    q = lambda B, c: (c + (B[0] - cen(B)[0]) * s, (B[1] - y0) * s, c + (B[2] - cen(B)[0]) * s, (B[3] - y0) * s)
    return o, q(L, lc), q(R, rc)
def left_mask(size, cx, tan):
    W, H = size; k = 2; m = Image.new("L", (W * k, H * k)); t = tan * H / 2
    ImageDraw.Draw(m).polygon([(0, 0), ((cx + t) * k, 0), ((cx - t) * k, H * k), (0, H * k)], fill=255); return m.resize(size, Image.LANCZOS)
def slash(im, cx, tan, w):
    W, H = im.size; k = 2; l = Image.new("L", (W * k, H * k)); t = tan * (H / 2 + 20)
    ImageDraw.Draw(l).line([((cx + t) * k, -20 * k), ((cx - t) * k, (H + 20) * k)], fill=255, width=round(w * k)); l = l.resize(im.size, Image.LANCZOS)
    im.paste((20, 16, 24), (0, 0), l.filter(ImageFilter.GaussianBlur(w)).point(lambda v: v // 2)); im.paste(CREAM, (0, 0), l); return im
def crumbs(size, seed=8):
    """추격전 가운데 칸: 노랑·청록 비스듬한 바탕 + 쿠키 부스러기"""
    W, H = size; u = H / 1440; r = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W]; d = (x + y * .2) / (150 * u)
    a = np.where((np.floor(d) % 2 == 0)[..., None], (250, 204, 66), (58, 184, 176)).astype("uint8"); im = Image.fromarray(a).filter(ImageFilter.GaussianBlur(1)); g = ImageDraw.Draw(im)
    for _ in range(int(W * H / u / u / 9000)):
        px, py, q = r.uniform(0, W), r.uniform(0, H), r.uniform(4, 17) * u; n = r.integers(5, 8); t = np.sort(r.uniform(0, 6.283, n)); z = r.uniform(.7, 1.1, n) * q
        P = [(px + zz * np.cos(tt), py + zz * np.sin(tt)) for tt, zz in zip(t, z)]
        g.polygon([(X, Y + 3 * u) for X, Y in P], fill=(120, 70, 30)); g.polygon(P, fill=(206, 140, 74) if r.random() < .75 else (92, 54, 30))
    return im
def rope_ends(lt):
    """05 글씨의 빨간 줄 양 끝 (글씨 그림 좌표)"""
    a = np.asarray(lt).astype(int); m = (a[..., 3] > 200) & (a[..., 0] > 170) & (a[..., 1] < 175) & (a[..., 0] - a[..., 1] > 80); xs = np.where(m.any(0))[0]
    return [(int(x), float(np.where(m[:, x])[0].mean())) for x in (xs[0] + 3, xs[-1] - 3)]
def rope_dir(lt):
    """빨간 줄 양 끝의 기울기 (dy/dx): 실이 꺾이지 않고 이어지게"""
    a = np.asarray(lt).astype(int); m = (a[..., 3] > 200) & (a[..., 0] > 170) & (a[..., 1] < 175) & (a[..., 0] - a[..., 1] > 80); xs = np.where(m.any(0))[0]
    y = lambda x: float(np.where(m[:, x])[0].mean()); d = 26; return (y(xs[0] + 3 + d) - y(xs[0] + 3)) / d, (y(xs[-1] - 3) - y(xs[-1] - 3 - d)) / d
def string(im, p, q, w, dp, dq):
    """p 에서 dp 방향으로 나와 q 로 dq 방향으로 들어가는 부드러운 곡선 (에르미트)"""
    k = 4; l = Image.new("L", (im.width * k, im.height * k)); t = np.linspace(0, 1, 60)
    p, q = np.array(p), np.array(q); D = np.hypot(*(q - p)); dp, dq = (np.array(v) / np.hypot(*v) * D for v in (dp, dq))
    P = [tuple(((2*v**3 - 3*v**2 + 1) * p + (v**3 - 2*v**2 + v) * dp + (3*v**2 - 2*v**3) * q + (v**3 - v**2) * dq) * k) for v in t]
    ImageDraw.Draw(l).line(P, fill=255, width=max(2, round(w * k)), joint="curve"); l = l.resize(im.size, Image.LANCZOS); sh = Image.new("L", im.size); sh.paste(l, (0, round(w)))
    im.paste((40, 20, 14), (0, 0), sh.filter(ImageFilter.GaussianBlur(w)).point(lambda v: v // 2)); im.paste(RED, (0, 0), l)
def build(key, S, fn, lt):
    f = F[fn]; W, H = f["size"]; t = S["type"]; mul = S.get("s", {}).get(fn, 1); tag = key[:2] + " " + fn; op = lambda n: None if PLAN is not None else Image.open(os.path.join(HERE, S[n])).convert("RGB")
    lw = S.get("letter_w", {}).get(fn, round(f["w"] * (.9 if t == "chase" else 1) * S.get("letter_mul", 1))); lh = round(lt.height * lw / lt.width); lx, ly = round(f["c"][0] - lw / 2), round(f["c"][1] - lh / 2 + S.get("letter_dy", 0) * H / 1440)
    lb = (lx, ly, lx + lw, ly + lh); regions = None
    # 글씨 폭에 맞춰 두 인물 칸의 안쪽 끝을 넓히거나 좁힌다
    gp = 24 * min(W / 2560, H / 1440); f = dict(f); xl, xr = lx - gp, lx + lw + gp
    if "cuts" in f: xl, xr = f["L"][2], f["R"][0]
    f["L"], f["R"] = (*f["L"][:2], xl, f["L"][3]), (xr, *f["R"][1:])
    if t == "single": im, L, R = place_single(op("src"), S["L"], S["R"], f, mul, tag, S.get("keepL", {}).get(fn), S.get("dxL", {}).get(fn, 0))
    else:
        cx = f["c"][0]; tan = {"chase": .12, "diag": .34}.get(t, 0); cl, cr = f["L"], f["R"]; (ml1, dl, yl), (mr1, dr, yr) = ((*S.get("adj", {}).get(fn, {}).get(n, (1, 0)), 0)[:3] for n in "LR"); e = tan * H / 2 + 20
        u = min(W / 2560, H / 1440) if fn != "인스타" else 1.2; g = lw / 2 + 14 * u + tan * lh / 2 if t == "chase" else 0
        if t == "chase": h = max(abs(cl[1] - H / 2), abs(cl[3] - H / 2)) * tan + 12 * u; cl = (cl[0], cl[1], min(cl[2], cx - g - h), cl[3]); cr = (max(cr[0], cx + g + h), cr[1], cr[2], cr[3])
        cl = (cl[0] + dl, cl[1] + yl, cl[2] + dl, cl[3] + yl); cr = (cr[0] + dr, cr[1] + yr, cr[2] + dr, cr[3] + yr)   # adj [배율, 가로, 세로]: 꼬리·발이 화면 끝에 잘릴 때 한쪽만 줄이고 옮긴다
        a, L, fa = place_one(op("srcL"), S["L"], cl, (W, H), mul * ml1, tag + " 루미", (0, min(W, cx - g + e))); b, R, fb = place_one(op("srcR"), S["R"], cr, (W, H), mul * mr1, tag + " 바니", (max(0, cx + g - e), W))
        if t == "chase":
            im = crumbs((W, H)); ml, mr = left_mask((W, H), cx - g, tan), left_mask((W, H), cx + g, tan)
            im.paste(a, (0, 0), ml); im = Image.composite(im, b, mr); slash(im, cx - g, tan, 12 * u); slash(im, cx + g, tan, 12 * u); regions = (cx - g, cx + g, tan)
        elif t == "diag": im = Image.composite(a, b, left_mask((W, H), cx, tan)); slash(im, cx, tan, 12 * u); regions = (cx, cx, tan)
        else:
            im = Image.composite(a, b, left_mask((W, H), cx, 0)); regions = (cx, cx, 0)
            if t == "wall":   # 집 단면의 벽
                w = 46 * u; d = ImageDraw.Draw(im); sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).rectangle([cx - w, 0, cx + w, H], fill=120)
                im.paste((40, 26, 18), (0, 0), sh.filter(ImageFilter.GaussianBlur(w / 2))); d.rectangle([cx - w / 2, 0, cx + w / 2, H], fill=(196, 150, 108)); d.rectangle([cx - w / 2 + 7 * u, 0, cx + w / 2 - 7 * u, H], fill=(250, 238, 216))
            else:             # 종이컵 전화: 두 배경 경계는 크림색 세로선, 실은 글씨의 빨간 줄로 이어진다
                slash(im, cx, 0, 12 * u); e = [(lx + x * lw / lt.width, ly + y * lw / lt.width) for x, y in rope_ends(lt)]; sw = max(3, 11 * lw / lt.width)
                ga, gb = rope_dir(lt)
                string(im, fa(*S["cupL"]), e[0], sw, (1, .35), (1, ga)); string(im, e[1], fb(*S["cupR"]), sw, (1, gb), (.45, 1))
    if S.get("under"):
        c, o = S["under"]; m = Image.new("L", (W, H)); p = lh * .18; ImageDraw.Draw(m).rounded_rectangle([lx - p, ly - p, lx + lw + p, ly + lh + p], lh * .4, fill=round(255 * o))
        im.paste((14, 12, 24) if c == "dark" else (255, 250, 238), (0, 0), m.filter(ImageFilter.GaussianBlur(lh * .22)))
    im.paste(lt.resize((lw, lh), Image.LANCZOS), (lx, ly), lt.resize((lw, lh), Image.LANCZOS))
    # 자동 검사
    s = f["safe"]; inside = lambda b: b[0] >= s[0] - 1 and b[1] >= s[1] - 1 and b[2] <= s[2] + 1 and b[3] <= s[3] + 1; hit = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
    for n, b in (("루미", L), ("바니", R), ("글씨", lb)):
        if not inside(b): warn(tag, n, "안전 영역 밖", [round(v) for v in b])
        if "avoid" in f and hit(b, f["avoid"]): warn(tag, n, "프로필 사진 자리와 겹침")
        if any(b[0] < c < b[2] for c in f.get("cuts", ())): warn(tag, n, "자르는 선에 걸림")
        if n != "글씨" and hit(b, lb): warn(tag, n, "글씨와 겹침")
    if regions:
        x1, x2, tan = regions
        if max(L[2] - (x1 - tan * (y - H / 2)) for y in (L[1], L[3])) > 0: warn(tag, "루미가 나누는 선에 잘림")
        if min(R[0] - (x2 - tan * (y - H / 2)) for y in (R[1], R[3])) < 0: warn(tag, "바니가 나누는 선에 잘림")
    return im, dict(L=L, R=R, T=lb)
def save(key, fn, im, out):
    d = os.path.join(out, fn); os.makedirs(d, exist_ok=True); W, H = im.size
    if fn == "인스타":
        for i, (n, o) in enumerate((("왼쪽", 3), ("가운데", 2), ("오른쪽", 1))):
            im.crop((i * 1080, 0, i * 1080 + 1080, 1440)).save(os.path.join(d, "%s_인스타_%s_%d번째로올리기_1080x1440.png" % (key, n, o)))
        os.makedirs(os.path.join(out, "인스타_이어붙인모습"), exist_ok=True); im.save(os.path.join(out, "인스타_이어붙인모습", "%s_3240x1440.jpg" % key), quality=92); return
    p = os.path.join(d, "%s_%s_%dx%d.png" % (key, fn, W, H)); im.save(p)
    if fn == "유튜브" and os.path.getsize(p) > 6_000_000:   # 유튜브 한도 6MB
        os.remove(p); p = p[:-4] + ".jpg"; q = 95; im.save(p, quality=q, subsampling=0)
        while os.path.getsize(p) > 6_000_000: q -= 3; im.save(p, quality=q, subsampling=0)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("sources"); ap.add_argument("out"); ap.add_argument("--only"); a = ap.parse_args(); out = os.path.join(HERE, a.out); os.makedirs(out, exist_ok=True)
    bp = os.path.join(out, "상자.json"); B = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {}
    for key, S in json.load(open(os.path.join(HERE, a.sources), encoding="utf-8")).items():
        if a.only and key[:2] not in a.only.split(","): continue
        lt = Image.open(glob.glob(os.path.join(HERE, "글씨", key[:2] + "_*.png"))[0]).convert("RGBA"); B[key] = {}; print(key, S["type"], flush=True)
        for fn in F: im, B[key][fn] = build(key, S, fn, lt); save(key, fn, im, out)
    json.dump(B, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("끝. 주의 %d건" % len(WARN))
