# -*- coding: utf-8 -*-
"""넓힌 배경(넓힘\\XX_NN.png) 위에 원본 인물 조각을 위치·색 맞춰 얹는다 → 큰판\\XX.png + sources.json  (CPU, ai-toolkit 파이썬: cv2)
merge.py --use 01=2,04L=1 ...  (안 적으면 1번) [--fake 시험용 가짜 배경] [--only 01,04L]"""
import os, sys, json, glob, argparse
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: os.path.join(HERE, *p); MEASURE = False; M = 1.4   # 큰판 1픽셀 = 원본 1/M
rd = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), 1)
def wr(p, im): cv2.imencode(".png", im, [cv2.IMWRITE_PNG_COMPRESSION, 2])[1].tofile(p)
def fit(ref, out):
    """조각(ref) → 결과(out) 의 크기 s·이동 t 와 맞은 점 수. 특징점(SIFT)으로 찾으므로 모델이 인물 크기를 바꿔도 잡는다"""
    S = cv2.SIFT_create(4000, contrastThreshold=.015); k1, d1 = S.detectAndCompute(cv2.resize(ref, None, fx=2, fy=2), None); k2, d2 = S.detectAndCompute(cv2.resize(out, None, fx=2, fy=2), None)
    g = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < .75 * b.distance]
    if len(g) < 8: return 1, np.zeros(2), 0, 99
    p = np.float32([k1[m.queryIdx].pt for m in g]) / 2; q = np.float32([k2[m.trainIdx].pt for m in g]) / 2; A, inl = cv2.estimateAffinePartial2D(p, q, ransacReprojThreshold=1.5, maxIters=8000)
    if A is None: return 1, np.zeros(2), 0, 99
    z = np.hypot(A[0, 0], A[1, 0]); i = inl[:, 0] > 0; t = np.median(q[i] - z * p[i], 0); return float(z), t, int(i.sum()), float(np.median(np.linalg.norm(z * p[i] + t - q[i], axis=1)))
def merge(k, o, bg):
    W, H = [round(v * M) for v in o["size"]]; cw, ch = o["canvas"]; out = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LANCZOS4 if bg.shape[1] < W else cv2.INTER_AREA).astype(np.float32)
    low = cv2.resize(bg, (cw, ch), interpolation=cv2.INTER_AREA); z = np.array([cw / o["size"][0], ch / o["size"][1]]); done = []; maps = []
    for pc in o["pieces"]:
        x2 = J("넓힘", os.path.basename(pc["file"])[:-4] + "_x2_01.png"); up = 2 if os.path.exists(x2) else 1; src = rd(x2 if up == 2 else J(pc["file"])); c = pc["crop"]
        piece = src[c[1] * up:c[3] * up, c[0] * up:c[2] * up]; pos = np.array([c[0] + pc["at"][0], c[1] + pc["at"][1]])
        # 캔버스 크기에서 어긋남 재기
        w, h = [max(8, round(v)) for v in (piece.shape[1] / up * z[0], piece.shape[0] / up * z[1])]; p0 = pos * z; x0, y0 = int(round(p0[0])), int(round(p0[1])); pad = 0
        ref = cv2.resize(piece, (w, h), interpolation=cv2.INTER_AREA); s, T, n, er = fit(ref, low); d = T - p0; ok = n >= 25 and er < 1.2
        print("  %s 크기 %.3f 이동 %.1f,%.1f px 맞은 점 %d 오차 %.2f %s" % (k, s, d[0], d[1], n, er, "" if ok else "<- 맞춤 실패, 확인 필요"), flush=True)
        if MEASURE: continue
        # 원본 좌표 u → 캔버스: ((u-c0)*z + (x0,y0) - (a,b)) * s + T0 → 큰판
        kx = W / cw, H / ch; S = np.array([w / (piece.shape[1] / up) * s * kx[0], h / (piece.shape[0] / up) * s * kx[1]]); t = np.array([T[i] * kx[i] for i in (0, 1)])
        B = np.array([[S[0] / up, 0, t[0]], [0, S[1] / up, t[1]]], np.float32); fl = cv2.INTER_AREA if S[0] / up < .7 else cv2.INTER_CUBIC
        if S[0] / up < .7: piece = cv2.resize(piece, None, fx=S[0] / up, fy=S[1] / up, interpolation=cv2.INTER_AREA); B = np.array([[1, 0, t[0]], [0, 1, t[1]]], np.float32)
        lay = cv2.warpAffine(piece, B, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); al = cv2.warpAffine(np.full(piece.shape[:2], 255, np.uint8), B, (W, H), flags=cv2.INTER_LINEAR)
        al = cv2.copyMakeBorder((al > 250).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_REPLICATE); dist = cv2.distanceTransform(al, cv2.DIST_L2, 5)[1:-1, 1:-1]; F = 70 * M; al = np.clip((dist - 6) / F, 0, 1); al = al * al * (3 - 2 * al)
        # 색 차이(낮은 주파수)는 원본 조각 가장자리에서 배경 쪽으로 맞춘다
        q = 24; inn = cv2.resize((dist > 6).astype(np.float32), (W // q, H // q), interpolation=cv2.INTER_AREA); df = cv2.resize((out - lay) * (dist > 6)[..., None], (W // q, H // q), interpolation=cv2.INTER_AREA)
        ring = inn * np.clip(1 - cv2.resize(dist, (W // q, H // q)) / F, 0, 1); n = cv2.GaussianBlur(ring, (0, 0), 6) + 1e-4; low_d = np.dstack([cv2.GaussianBlur(df[..., i] * np.clip(1 - cv2.resize(dist, (W // q, H // q)) / F, 0, 1), (0, 0), 6) for i in range(3)]) / n[..., None]
        fade = np.clip(1 - dist / (2.2 * F), 0, 1)[..., None]; lay = lay + np.clip(cv2.resize(low_d, (W, H)), -40, 40) * fade
        out = out * (1 - al[..., None]) + lay * al[..., None]; maps.append(lambda u, S=S, t=t, c=c: [float((u[i] - c[i]) * S[i] + t[i]) for i in (0, 1)])
    return np.clip(out, 0, 255).astype(np.uint8), maps
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--use", default=""); ap.add_argument("--only"); ap.add_argument("--measure", action="store_true"); ap.add_argument("--fake", action="store_true"); a = ap.parse_args(); use = dict(x.split("=") for x in a.use.split(",") if x)
    T = json.load(open(J("plan.json"), encoding="utf-8")); P = json.load(open(J("picks.json"), encoding="utf-8")); D = J("시험", "큰판") if a.fake else J("큰판"); os.makedirs(D, exist_ok=True); sp = J("시험", "sources_초안.json") if a.fake else J("sources.json")
    if a.measure:   # 모든 후보의 인물 크기 변화만 잰다 (1.0 에 가까워야 배경이 넉넉하다)
        MEASURE = True
        for k, o in T.items():
            for f in sorted(glob.glob(J("넓힘", k + "_0?.png"))):
                if not a.only or k in a.only.split(","): print(os.path.basename(f)); M = .3; merge(k, o, rd(f))
        sys.exit()
    B = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    for k, o in T.items():
        if a.only and k not in a.only.split(","): continue
        if a.fake:
            cv = rd(J("넓힘", "캔버스_%s.png" % k)); mk = (np.abs(cv.astype(int) - 128).max(2) < 3).astype(np.uint8); mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); s = cv2.resize(cv, None, fx=.25, fy=.25, interpolation=cv2.INTER_NEAREST); bg = cv2.resize(cv2.inpaint(s, cv2.dilate(cv2.resize(mk, s.shape[1::-1], interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)), 3, cv2.INPAINT_TELEA), cv.shape[1::-1])
            bg = np.where(cv2.dilate(mk, np.ones((5, 5), np.uint8))[..., None] > 0, bg, cv); bg = cv2.warpAffine(bg, np.array([[1.012, 0, -8], [0, 1.012, -5]], np.float32), bg.shape[1::-1], borderMode=cv2.BORDER_REPLICATE); bg = np.clip(bg * 1.04 + 3, 0, 255).astype(np.uint8)
        else: bg = rd(J("넓힘", "%s_%02d.png" % (k, int(use.get(k, 1)))))
        im, mp = merge(k, o, bg); wr(os.path.join(D, k + ".png"), im); rel = os.path.relpath(os.path.join(D, k + ".png"), HERE).replace("\\", "/"); p = P[k[:2]]; e = B.setdefault(p["name"], {}); e["type"] = p["type"]; e["letter_mul"] = p.get("letter_mul", 1)
        for x in ("under", "s", "letter_dy", "letter_w"):
            if x in p: e[x] = p[x]
        h, w = rd(J(o["pieces"][0]["file"])).shape[:2]
        bx = lambda b, m: [round(v) for v in m((b[0] * w, b[1] * h)) + m((b[2] * w, b[3] * h))]
        if p["type"] == "single": e.update(src=rel, L=bx(p["L"], mp[0]), R=bx(p["R"], mp[1]))
        else:
            q = k[2]; e["src" + q] = rel; e[q] = bx(p[q]["box"], mp[0])
            if "cup" in p[q]: e["cup" + q] = mp[0]((p[q]["cup"][0] * w, p[q]["cup"][1] * h))
    json.dump(B, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
