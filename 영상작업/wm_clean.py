# -*- coding: utf-8 -*-
"""wm_clean.py — Flow 그림 오른쪽 아래 반짝이(✦)·'AI' 알약 표시 지우기 (2026-11-24, AI 알약 2026-12-07 추가)
  작은 표시: 오른쪽·아래 끝에서 (113.5, 113.5)px 중심, 지름 48px — 모든 그림
  큰 표시  : (194.5, 194.5)px 중심, 지름 96px — 수정 편집을 거친 그림에만(있을 때만 지움)
  기준 그림 크기 1536x2752. 다른 크기면 가로 비율로 맞춤. 별 모양 마스크를 만들어 주변 배경으로 메움(cv2.inpaint)
사용: from wm_clean import clean  →  clean(PIL 그림) / 파일 일괄: python3 wm_clean.py 그림.jpg ... (원본은 그대로, _clean 그림을 따로 만들지 않고 미리보기만)
"""
import numpy as np, cv2, math, os
from PIL import Image

MARKS = [(113.5, 26.0, False), (194.5, 51.0, True), (254.5, 60.0, True)]   # (끝에서 중심까지, 반지름, 있을 때만) — 254.5는 2026-12-03 Flow 2K 다운로드에서 새로 확인된 위치

def _star(h, w, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = np.abs((xx - cx) / r) ** (2 / 3) + np.abs((yy - cy) / r) ** (2 / 3)
    return (u <= 1.0).astype(np.uint8)

def clean(pil):
    im = np.asarray(pil.convert("RGB")).copy(); h, w = im.shape[:2]; s = w / 1536.0
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)
    mask = np.zeros((h, w), np.uint8)
    for off, r, opt in MARKS:
        cx, cy, rr = w - off * s, h - off * s, r * s
        star = _star(h, w, cx, cy, rr)
        if opt:                                               # 큰 표시는 실제로 밝게 떠 있을 때만
            x0, y0 = int(cx - rr * 1.8), int(cy - rr * 1.8)
            box = g[y0:int(cy + rr * 1.8), x0:int(cx + rr * 1.8)]; bg = cv2.GaussianBlur(box, (0, 0), 25 * s)
            sb = star[y0:int(cy + rr * 1.8), x0:int(cx + rr * 1.8)].astype(bool)
            if (box - bg)[sb].mean() < 6: continue
        mask |= cv2.dilate(star, np.ones((int(7 * s) | 1, int(7 * s) | 1), np.uint8))
    # 2026-12-07: Flow 새 표시 — 오른쪽 아래 'AI' 글자 알약(둥근 사각형). 1536x2752 기준 x 1456~1503, y 2685~2719 → 끝에서 중심 (56.5, 50), 반폭 24·반높이 17.5
    pm = _pill(h, w, w - 56.5 * s, h - 50.0 * s, 24.0 * s, 17.5 * s)
    x0, y0, x1, y1 = int(w - 100 * s), int(h - 95 * s), w, h
    inside = g[y0:y1, x0:x1][pm[y0:y1, x0:x1].astype(bool)]
    ring = cv2.dilate(pm, np.ones((int(15 * s) | 1, int(15 * s) | 1), np.uint8)) - cv2.dilate(pm, np.ones((int(7 * s) | 1, int(7 * s) | 1), np.uint8))
    around = g[y0:y1, x0:x1][ring[y0:y1, x0:x1].astype(bool)]
    if inside.size and around.size and abs(inside.mean() - around.mean()) > 8:   # 표시가 실제로 있을 때만
        mask |= cv2.dilate(pm, np.ones((int(9 * s) | 1, int(9 * s) | 1), np.uint8))
    if mask.any(): im = cv2.inpaint(im, mask * 255, int(9 * s), cv2.INPAINT_TELEA)
    return Image.fromarray(im)

def _pill(h, w, cx, cy, hw, hh):
    m = np.zeros((h, w), np.uint8); r = int(round(hh))
    x0, x1, y0, y1 = int(round(cx - hw)), int(round(cx + hw)), int(round(cy - hh)), int(round(cy + hh))
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1)
    cv2.circle(m, (x0 + r, int(round(cy))), r, 1, -1); cv2.circle(m, (x1 - r, int(round(cy))), r, 1, -1)
    return m

if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        clean(Image.open(p)).save(p.rsplit(".", 1)[0] + "_wmtest.jpg", quality=92); print("OK", p)

# ---------------------------------------------------------------- Seedance 클립용: 움직이는 표시를 따라가며 지움
def _tmpl(r):
    n = int(r * 2 + 9); t = _star(n, n, n / 2, n / 2, r).astype(np.float32)
    return cv2.GaussianBlur(t, (0, 0), 1.0)

def clean_clip(src, dst, min_score=0.4):
    """첫 프레임의 표시 위치(그림과 같은 자리)에서 시작해, 매 프레임 근처(±18px)·크기(-3~+6%)를 찾아 지움. 점수가 낮으면 사라진 것으로 보고 멈춤"""
    import subprocess
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1]); fps = pr[2]; s = w / 1536.0
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    import os, tempfile; tmp = os.path.join(tempfile.gettempdir(), "wmclean_" + os.path.basename(dst))
    wr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                           "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    tracks = None
    log = []; fi = 0
    while True:
        buf = rd.stdout.read(w * h * 3)
        if len(buf) < w * h * 3: break
        im = np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32); d = g - cv2.GaussianBlur(g, (0, 0), 12 * s + 4)
        mask = np.zeros((h, w), np.uint8)
        if tracks is None:                                    # 첫 프레임: 오른쪽 아래 구석(가로 40%)에서 크기별로 찾음 — 클립은 그림보다 살짝 잘려 위치가 다름
            tracks = []; Z = int(w * 0.4); sub = d[h - Z:, w - Z:]
            for off, r, opt in MARKS:
                T = _tmpl(r * s); res = cv2.matchTemplate(sub, T, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(res)
                cx, cy = w - Z + loc[0] + T.shape[1] / 2, h - Z + loc[1] + T.shape[0] / 2
                near = any(abs(cx - t["cx"]) < r * s and abs(cy - t["cy"]) < r * s for t in tracks)
                if sc >= (0.6 if not opt else 0.55) and not near: tracks.append({"cx": cx, "cy": cy, "r": r * s, "on": True, "opt": opt, "first": False})
            log.append((0, "found", [(round(t["cx"]), round(t["cy"]), round(t["r"])) for t in tracks]))
        P = 48; dp = cv2.copyMakeBorder(d, P, P, P, P, cv2.BORDER_CONSTANT, value=0)     # 화면 밖으로 반쯤 나간 표시도 찾도록 가장자리를 비워 둠
        for tr in tracks:
            if not tr["on"]: continue
            best = None
            for k in (0.97, 1.0, 1.03, 1.06):
                r = tr["r"] * k; T = _tmpl(r); m = 22 + T.shape[0] // 2
                x0, y0 = max(0, int(tr["cx"] + P - m)), max(0, int(tr["cy"] + P - m)); x1, y1 = min(w + 2 * P, int(tr["cx"] + P + m)), min(h + 2 * P, int(tr["cy"] + P + m))
                win = dp[y0:y1, x0:x1]
                if win.shape[0] < T.shape[0] or win.shape[1] < T.shape[1]: continue
                res = cv2.matchTemplate(win, T, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(res)
                if best is None or sc > best[0]: best = (sc, x0 - P + loc[0] + T.shape[1] / 2, y0 - P + loc[1] + T.shape[0] / 2, r)
            if best is not None and (best[2] - best[3] > h or best[1] - best[3] > w): best = None   # 완전히 화면 밖
            hs = tr.get("hist", [])
            if best is not None and len(hs) >= 6:                 # 갑자기 엉뚱한 곳으로 튀면(다른 밝은 점에 붙음) 놓친 것으로 봄
                vx, vy = (hs[-1][0] - hs[-6][0]) / 5, (hs[-1][1] - hs[-6][1]) / 5
                px, py = tr["cx"] + vx, tr["cy"] + vy
                if math.hypot(best[1] - px, best[2] - py) > max(6, 2.5 * math.hypot(vx, vy) + 4): best = None
            if tr.get("coast") or best is None or best[0] < min_score:
                hist = tr.get("hist", [])
                near = tr["cy"] + tr["r"] * 1.6 > h or tr["cx"] + tr["r"] * 1.6 > w
                if (tr.get("coast") or near) and len(hist) >= 6:              # 화면 끝으로 빠져나가는 중: 움직이던 대로 계속 따라가며 지움
                    n = len(hist) - 1; a, b = hist[max(0, n - 8)], hist[n]; k = max(1, n - max(0, n - 8))
                    if not tr.get("coast"): tr["coast"] = ((b[0] - a[0]) / k, (b[1] - a[1]) / k, (b[2] - a[2]) / k)
                    vx, vy, vr = tr["coast"]; tr["cx"] += vx; tr["cy"] += vy; tr["r"] += max(0, vr)
                    if tr["cy"] - tr["r"] * 1.3 > h or tr["cx"] - tr["r"] * 1.3 > w or fi > tr.get("coast_end", fi + 90):
                        tr["on"] = False; log.append((fi, "out", round(tr["r"] / s))); continue
                    tr.setdefault("coast_end", fi + 90)
                    mask |= cv2.dilate(_star(h, w, tr["cx"], tr["cy"], tr["r"] * 1.25), np.ones((9, 9), np.uint8)); continue
                tr["on"] = False; log.append((fi, "end", round(tr["r"] / s))); continue
            tr["first"] = False; _, tr["cx"], tr["cy"], tr["r"] = best; tr.setdefault("hist", []).append((tr["cx"], tr["cy"], tr["r"]))
            if os.environ.get("WMDBG"): print(fi, tracks.index(tr), round(best[0], 2), round(tr["cx"]), round(tr["cy"]), round(tr["r"], 1))
            mask |= cv2.dilate(_star(h, w, tr["cx"], tr["cy"], tr["r"] * 1.15), np.ones((7, 7), np.uint8))   # 움직임 번짐까지 덮게 조금 넉넉히
        if mask.any(): im = cv2.inpaint(im, mask * 255, 5, cv2.INPAINT_TELEA)
        wr.stdin.write(im.tobytes()); fi += 1
    wr.stdin.close(); wr.wait(); rd.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "copy", dst], check=True)
    os.remove(tmp)
    return log
