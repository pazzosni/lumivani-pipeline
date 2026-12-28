# -*- coding: utf-8 -*-
"""1228-01 실사판 조립. run.py build.py clips(앵커 30fps) | sheet 이름 t,.. 칸 너비 | make | sound
모든 클립은 프레임을 차례로 한 장씩 쓴다(배속·되감기 없음)."""
import os, sys, json, subprocess, time
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); from mixer import *
B = os.path.join(H_, "_build"); ROOT = os.path.dirname(H_); W, H, FPS = 1080, 1920, 30
T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); LN = T["lines"]; TOTAL = T["total"]; NF = round(TOTAL * FPS); c = lambda l, k, e=1: LN[l]["caps"][k][e]
J = json.load(open(os.path.join(H_, "shots.json"), encoding="utf-8")); SV = json.load(open(os.path.join(H_, "s2v.json")))
# (이름, 시작초). 끝 = 다음 컷 시작
CUT = [("h1", 0), ("h2", 1.0), ("a1", 2.2), ("w1", 5.0), ("c1", 7.25), ("c2", 8.7), ("c3", 9.6333), ("a2", 10.6333), ("s1", 15.3333), ("s2", 17.3333), ("t1", 18.4), ("t2", 20.7333), ("t3", 23.1), ("a3", 25.7667), ("e1", 27.5), ("e2", 30.0667), ("e3", 32.0), ("a4", 33.4)]
F0 = [round(a * FPS) for _, a in CUT] + [NF]; RED, YEL, INK, WHITE, MINT = (214, 20, 30), (255, 214, 40), (14, 18, 30), (255, 255, 255), (22, 160, 120)
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
def pop(t, t0, d=.3):
    u = (t - t0) / d; return 0 if u <= 0 else 1 if u >= 1 else 1 - 2 ** (-9 * u) * np.cos(u * np.pi * 2.1)
@lru_cache(None)
def font(s): return ImageFont.truetype(r"H:\LUMIVANI\영상작업\fonts\Inter-ExtraBold.otf", int(s))
def src(n):                                                              # (파일, 시작 프레임)
    s = J[n]; i = [x for x, _ in CUT].index(n); need = F0[i + 1] - F0[i]
    return os.path.join(B, f"k_{n}.mp4"), 0, need
@lru_cache(4)
def frames(n):
    p, at, need = src(n)
    if not os.path.exists(p): return [np.full((1280, 720, 3), 70, np.uint8)] * need
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 1280, 720, 3); assert len(a) >= at + need, (n, len(a), at, need); return a[at:at + need]
def fit(s, mx, z):
    while font(z).getlength(s) > mx: z -= 2
    return z
def ct(d, x, y, s, z, col=WHITE, an="mm", **k): d.text((x, y), s, col, font(z), an, **k)
def layer(w, h): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def put(im, l, cx, cy, s=1.):
    if s <= .02: return
    if abs(s - 1) > .004: l = l.resize((max(1, int(l.width * s)), max(1, int(l.height * s))), Image.BICUBIC)
    im.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)
@lru_cache(None)
def banner():
    l, d = layer(900, 112); d.rounded_rectangle([0, 0, 899, 111], 22, RED); d.polygon([(66, 88), (108, 20), (150, 88)], WHITE); d.rounded_rectangle([103, 42, 113, 67], 5, RED); d.ellipse([102, 71, 114, 83], RED); ct(d, 522, 57, "SECURITY ALERT", fit("SECURITY ALERT", 690, 96)); return l
@lru_cache(None)
def foot():
    s = "AI DRAMATIZATION  |  Sources: Yazio notice, Malwarebytes, Dec 2026"; z = 26; w = int(font(z).getlength(s)) + 40; l, d = layer(w, 46); d.rounded_rectangle([0, 0, w - 1, 45], 12, (0, 0, 0, 165)); ct(d, w / 2, 23, s, z); return l
@lru_cache(None)
def head(n, s, bg=WHITE, fg=INK):
    l, d = layer(900, 112); d.rounded_rectangle([0, 0, 899, 111], 22, bg)
    if n: d.rounded_rectangle([0, 0, 130, 111], 22, RED); d.rectangle([100, 0, 130, 111], RED); ct(d, 65, 57, n, 90); ct(d, 515, 57, s, fit(s, 730, 82), fg)
    else: ct(d, 450, 57, s, fit(s, 830, 88), fg)
    return l
@lru_cache(None)
def big(s):
    l, d = layer(1080, 260); ct(d, 540, 100, s, fit(s, 960, 170), YEL, stroke_width=10, stroke_fill=(0, 0, 0)); ct(d, 540, 218, "USERS AFFECTED", 66, WHITE, stroke_width=7, stroke_fill=(0, 0, 0)); return l
@lru_cache(None)
def subim(s):
    z = 88; P = [(p, j % 2) for j, p in enumerate(s.split("*")) if p]; full = s.replace("*", ""); z = fit(full, 930, z); f = font(z); l, d = layer(W, 170); sh, ds = layer(W, 170); x0 = (W - f.getlength(full)) / 2
    for q, dy, k in ((ds, 6, 0), (d, 0, 1)):
        x = x0
        for p, y in P: q.text((x, 85 + dy), p, (YEL if y else WHITE) if k else (0, 0, 0), f, "lm", stroke_width=8 if k else 12, stroke_fill=(0, 0, 0)); x += f.getlength(p)
    sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(l); return sh
def tick(d, x, y, r, ok=True):
    d.ellipse([x - r, y - r, x + r, y + r], MINT if ok else RED); k = r * .42
    if ok: d.line([(x - k, y), (x - k * .2, y + k * .8), (x + k * 1.1, y - k * .8)], WHITE, int(r * .26), "curve")
    else: d.line([(x - k, y - k), (x + k, y + k)], WHITE, int(r * .28)); d.line([(x + k, y - k), (x - k, y + k)], WHITE, int(r * .28))
@lru_cache(None)
def row(s, ok=1):
    l, d = layer(780, 112); d.rounded_rectangle([0, 0, 779, 111], 22, WHITE); tick(d, 62, 56, 38, ok); ct(d, 120, 57, s, fit(s, 630, 54), INK, "lm"); return l
@lru_cache(None)
def half(s):
    l, d = layer(444, 108); d.rounded_rectangle([0, 0, 443, 107], 22, WHITE); tick(d, 54, 54, 34, False); ct(d, 102, 55, s, fit(s, 325, 50), INK, "lm"); return l
@lru_cache(None)
def billc(x):                                                            # 가짜 청구 알림 (상표 없음)
    l, d = layer(660, 300); d.rounded_rectangle([0, 30, 599, 299], 30, WHITE); ct(d, 40, 82, "NEW EMAIL", 36, (110, 118, 135), "lm"); ct(d, 40, 146, "Your bill is due", 62, INK, "lm"); d.rounded_rectangle([40, 198, 380, 274], 38, (40, 90, 220)); ct(d, 210, 237, "PAY NOW", 48)
    if x: tick(d, 570, 88, 84, False)
    return l
@lru_cache(None)
def planc():
    l, d = layer(600, 230); d.rounded_rectangle([0, 0, 599, 229], 30, WHITE); d.rounded_rectangle([0, 0, 599, 84], 30, MINT); d.rectangle([0, 50, 599, 84], MINT); ct(d, 300, 43, "MY PLAN", 52); tick(d, 100, 158, 46); ct(d, 170, 158, "No new bill", 62, INK, "lm"); return l
CY = J.get("cardy", {})
def frame(i):
    k = max(j for j in range(len(CUT)) if F0[j] <= i); n = CUT[k][0]; a = F0[k] / FPS; t = i / FPS; im = Image.fromarray(frames(n)[i - F0[k]]); z = 1.07 if n == "a2" and t >= c(3, 3) - .06 else J[n].get("z", 1.) if n in J else 1.
    if z > 1.001: w, h = 720 / z, 1280 / z; x, y = (720 - w) / 2, (1280 - h) * .32; im = im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h))
    else: im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2)); y0 = 260
    if t < 2.2: put(im, head("", "WEIGHT + BIRTHDAY" if t >= 1.0 else "YOUR WEIGHT?", YEL), 540, y0)
    elif n == "a1": put(im, head("", "YAZIO APP HACKED"), 540, y0, pop(t, a + .02))
    elif n == "w1": put(im, big("26.5 MILLION"), 540, 350, pop(t, a + .02, .35))
    elif n in ("c1", "c2", "c3"): put(im, head("", {"c1": "NAME + BIRTHDAY", "c2": "WEIGHT", "c3": "SOME BILLING INFO"}[n]), 540, y0, pop(t, a, .26))
    elif n == "a2":
        put(im, head("", "NOT TAKEN", (22, 160, 120), WHITE), 540, y0, pop(t, a, .26)) if t < c(3, 3) else put(im, head("", "NO MISUSE REPORTED", (22, 160, 120), WHITE), 540, y0, pop(t, c(3, 3) - .1, .26))
        for j, (s, q) in enumerate((("PASSWORDS", c(3, 0)), ("FULL CARD NUMBERS", c(3, 1)))): put(im, row(s), 540, CY.get("a2", 1030) + j * 126, pop(t, q) if t < c(3, 3) else 0)
    elif n == "s1": put(im, head("", "WATCH FOR FAKE BILLS"), 540, y0, pop(t, a, .26))
    elif n == "s2": put(im, head("", "DO THESE 3 THINGS", YEL), 540, y0, pop(t, a, .26))
    elif n == "t1":
        put(im, head("1", "DON’T TAP THE LINK"), 540, y0, pop(t, a, .26)); put(im, billc(t >= c(5, 2)), CY.get("t1x", 570), CY.get("t1", 1200), pop(t, c(5, 1)) if t < c(5, 2) else 1 + .08 * (1 - pop(t, c(5, 2))))
    elif n == "t2": put(im, head("2", "OPEN THE APP YOURSELF"), 540, y0, pop(t, a, .26)); put(im, planc(), 540, CY.get("t2", 1235), pop(t, c(6, 2)))
    elif n == "t3" or n == "a3":
        put(im, head("3", "NEVER EMAIL THESE"), 540, y0, pop(t, a, .26) if n == "t3" else 1)
        for j, (s, q) in enumerate((("PASSWORD", c(7, 1) + .7), ("CARD NUMBER", c(7, 2)))): put(im, half(s), 310 + j * 460, CY.get(n, 1300), pop(t, q))
    elif n == "e1": put(im, head("", "PROTECT YOUR FAMILY"), 540, y0, pop(t, a, .26))
    elif n == "e2":
        put(im, head("", "SAVE THIS", YEL), 540, y0, pop(t, a, .26))
        for j, s in enumerate(("1. DON’T TAP THE LINK", "2. OPEN THE APP YOURSELF", "3. NEVER EMAIL PASSWORDS")): put(im, row(s), 540, 400 + j * 126, pop(t, a + .12 + j * .12))
    elif n in ("e3", "a4"): put(im, head("", "SHARE WITH FAMILY", YEL), 540, y0, pop(t, a, .26) if n == "e3" else 1)
    im.paste(banner(), (90, 84), banner()); f = foot(); im.paste(f, ((W - f.width) // 2, 1530), f); q = None
    for l in LN:
        for x in l["caps"]:
            if x[1] - .02 <= t < x[2] + .06 and not (x[1] < a - .1 and x[2] < a + .1): q = x
    if q: u = .9 + .1 * ease((t - q[1] + .02) / .09); put(im, subim(q[0]), 540, 1430, u)
    return im
def sound():
    s = Snd(TOTAL, 11); s.add(0, s.boom(), .30); s.add(0, s.low(2.1), .07); s.add(.2, s.riser(.8), .10); s.add(1.0, s.boom(), .30); s.add(1.0, s.swish(.2), .12)
    for n, a in CUT[2:]:
        if n not in ("a3", "a4"): s.add(a - .06, s.swish(.26), .11)
    s.add(2.24, s.boom(), .16); s.add(5.02, s.boom(), .24)
    for n, a in CUT[4:7]: s.add(a, s.pop(), .15)
    for q in (c(3, 0), c(3, 1), c(3, 3)): s.add(q, s.good(), .08)
    s.add(15.36, s.low(1.9), .05)
    for q in (c(5, 0), c(6, 0), c(7, 0)): s.add(q, s.ding(), .08)
    s.add(c(5, 1), s.pop(1.2), .14); s.add(c(5, 2), s.buzz(), .11); s.add(c(6, 2), s.good(), .09); s.add(c(7, 1) + .7, s.buzz(.2), .08); s.add(c(7, 2), s.buzz(.2), .08); s.add(27.5, s.boom(), .13)
    for j in range(3): s.add(30.07 + .12 + j * .12, s.pop(1 + j * .1), .12)
    s.add(c(9, 2) - .05, s.good(), .11); return s.o
m = sys.argv[1]
if m == "clips":
    for k, (n, _) in enumerate(CUT):                                      # 앵커는 16fps 그대로 제시간에, 나머지는 30fps 로 재생. 둘 다 1배속 + '조금, 많이' 박자 펴기
        if len(sys.argv) > 2 and n not in sys.argv[2].split(","): continue
        need = F0[k + 1] - F0[k]; f = os.path.join(H_, "후보v2", J[n]["file"] + ".mp4"); dst = os.path.join(B, f"k_{n}.mp4")
        if n[0] == "a": S = F0[k] / FPS - SV[n]["t0"] - J[n].get("late", 0)
        else: S = J[n].get("at", 0) / 30; g = os.path.join(B, "q.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", "30", "-i", f, "-c:v", "libx264", "-crf", "8", "-r", "30", g], check=True); f = g
        subprocess.run([r"D:\AI\ai-toolkit\env\python.exe", "-X", "utf8", r"H:\LUMIVANI\tools\떨림방지\컷길이맞추기.py", f, dst, "--sec", f"{need / FPS:.4f}", "--in", f"{S:.4f}", "--speed", "1.0"], check=True); subprocess.run([r"D:\AI\ai-toolkit\env\python.exe", "-X", "utf8", r"H:\LUMIVANI\tools\떨림방지\떨림검사.py", dst, "--cuts", "0"])
elif m == "sheet":
    ts = [float(x) for x in sys.argv[3].split(",")]; cc = int(sys.argv[4]); w = int(sys.argv[5]); h = round(w * 16 / 9); o = Image.new("RGB", (cc * w, -(-len(ts) // cc) * h))
    for j, t in enumerate(ts): o.paste(frame(min(NF - 1, round(t * FPS))).resize((w, h), Image.LANCZOS), (j % cc * w, j // cc * h))
    o.save(os.path.join(H_, "preview", sys.argv[2]), quality=88)
elif m == "part":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", os.path.join(B, f"p{sys.argv[2]}.mp4")], stdin=subprocess.PIPE)
    for i in range(int(sys.argv[3]), int(sys.argv[4])): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
else:
    if m == "make":
        N = 10; ed = [round(NF * j / N) for j in range(N + 1)]; ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]; assert not any([p.wait() for p in ps])
        open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", os.path.join(B, "v.mp4")], check=True)
    finish(H_, T, TOTAL, sound(), r"H:\LUMIVANI\영상작업\mixkit-driving-ambition-32_bgm.mp3", F0[2] / FPS, os.path.join(B, "v.mp4"), os.path.join(ROOT, "final", "1228-01_final_v3.mp4"), os.path.join(ROOT, "final", "1228-01_mobile_v3.mp4"))
