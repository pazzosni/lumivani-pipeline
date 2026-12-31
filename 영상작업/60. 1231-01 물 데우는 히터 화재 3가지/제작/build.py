# -*- coding: utf-8 -*-
"""1231-01 실사판 조립. run.py build.py clips(앵커 30fps) | sheet 이름 t,.. 칸 너비 | make | sound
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
CUT = [("h1", 0), ("h2", 1.1), ("a1", 2.4), ("n1", 5.0), ("n2", 7.0667), ("n3", 9.4), ("n4", 10.2667), ("n5", 11.6667), ("s1", 14.5333), ("a2", 16.0667), ("t1", 17.2), ("t2", 19.2), ("t3", 20.3667), ("t4", 23.0), ("t5", 24.2), ("e1", 25.7667), ("e2", 28.4), ("e3", 29.8667), ("a4", 31.2667)]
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
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *[], "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 1280, 720, 3); assert len(a) >= at + need, (n, len(a), at, need); return a[at:at + need]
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
def nf(z, w="Bold SemiCondensed"):                                       # 방송 자막용 좁은 고딕
    f = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", int(z)); f.set_variation_by_name(w); return f
def nfit(s, mx, z):
    while nf(z).getlength(s) > mx: z -= 1
    return z
NAVY, TX = (10, 26, 58), 926                                             # TX = 글자 오른쪽 끝 (플랫폼 버튼 자리 비움)
Y0, Y1, Y2, Y3, Y4 = 1222, 1284, 1392, 1498, 1548                        # 꼬리표 / 제목 띠 / 말 자막 띠 / 흐르는 줄 / 끝
TICK = ["CPSC: STOP USING THESE HEATERS AND DISPOSE OF THEM", "MORE THAN 212,000 SOLD ONLINE SINCE 2021", "HOTLINE: 800-638-2772", "REPORT A FIRE AT SAFERPRODUCTS.GOV"]
@lru_cache(None)
def tickl():
    f = nf(34, "SemiBold SemiCondensed"); w = sum(int(f.getlength(x)) + 90 for x in TICK); l = Image.new("RGB", (w, Y4 - Y3), (238, 241, 246)); d = ImageDraw.Draw(l); x = 0
    for q in TICK: d.text((x, 26), q, INK, f, "lm"); x += int(f.getlength(q)) + 90; d.rectangle([x - 52, 18, x - 38, 32], RED)
    return l
@lru_cache(None)
def corner():                                                            # 왼쪽 위 고정 표시
    l, d = layer(760, 92); d.rectangle([0, 0, 306, 47], (0, 0, 0, 205)); d.text((16, 25), "AI DRAMATIZATION", WHITE, nf(36), "lm"); f = nf(27, "SemiBold SemiCondensed"); q = "SOURCE: U.S. CPSC ORDER (EFFECTIVE DEC 31, 2026)"; d.rectangle([0, 48, int(f.getlength(q)) + 32, 91], (0, 0, 0, 165)); d.text((16, 71), q, WHITE, f, "lm"); return l
@lru_cache(None)
def headl(n, q):
    l = Image.new("RGB", (W, Y2 - Y1), WHITE); d = ImageDraw.Draw(l); x = 48
    if n: d.rectangle([0, 0, 118, Y2 - Y1], RED); d.text((62, 56), n, WHITE, nf(92), "mm"); x = 146
    d.text((x, 56), q, INK, nf(nfit(q, TX - x, 82)), "lm"); return l
def lower(im, i, t, h, th, q):
    d = ImageDraw.Draw(im); d.rectangle([0, Y0, 346, Y1], RED); d.polygon([(48, Y0 + 47), (72, Y0 + 12), (96, Y0 + 47)], WHITE); d.rectangle([70, Y0 + 24, 74, Y0 + 36], RED); d.rectangle([70, Y0 + 39, 74, Y0 + 43], RED); d.text((114, Y0 + 32), "MUST KNOW", WHITE, nf(46), "lm")
    d.rectangle([0, Y1, W, Y2], WHITE); l = headl(*h); u = ease((t - th) / .2); w = max(1, int(W * u)); im.paste(l.crop((0, 0, w, l.height)), (0, Y1))
    d.rectangle([0, Y2, W, Y3], NAVY); d.rectangle([0, Y2, 14, Y3], RED)
    if q:
        P = [(p, j % 2) for j, p in enumerate(q.split("*")) if p]; f = nf(nfit(q.replace("*", ""), TX - 48, 80)); x = 48
        for p, y in P: d.text((x, Y2 + 55), p, YEL if y else WHITE, f, "lm"); x += f.getlength(p)
    l = tickl(); x = 260 - (i * 4) % l.width
    while x < W: im.paste(l, (x, Y3)); x += l.width
    d.rectangle([0, Y3, 214, Y4], RED); d.text((107, Y3 + 26), "NEWS", WHITE, nf(36), "mm")
@lru_cache(None)
def big(a, b, w=800):
    l, d = layer(w, 270); d.rectangle([0, 0, w - 1, 183], RED); d.text((w / 2, 98), a, WHITE, nf(nfit(a, w - 60, 172)), "mm"); d.rectangle([0, 184, w - 1, 269], WHITE); d.text((w / 2, 230), b, INK, nf(nfit(b, w - 50, 66)), "mm"); return l
def tick(d, x, y, r, ok=True):
    d.ellipse([x - r, y - r, x + r, y + r], MINT if ok else RED); k = r * .42
    if ok: d.line([(x - k, y), (x - k * .2, y + k * .8), (x + k * 1.1, y - k * .8)], WHITE, int(r * .26), "curve")
    else: d.line([(x - k, y - k), (x + k, y + k)], WHITE, int(r * .28)); d.line([(x + k, y - k), (x - k, y + k)], WHITE, int(r * .28))
@lru_cache(None)
def row(s, ok=1, w=780):
    l, d = layer(w, 104); d.rectangle([0, 0, w - 1, 103], WHITE); d.rectangle([0, 0, 103, 103], MINT if ok else RED); k = 24
    d.line([(52 - k, 54), (45, 74), (52 + k, 32)] if ok else [(52 - k, 52 - k), (52 + k, 52 + k)], WHITE, 13, "curve")
    if not ok: d.line([(52 + k, 52 - k), (52 - k, 52 + k)], WHITE, 13)
    d.text((130, 54), s, INK, nf(nfit(s, w - 160, 68)), "lm"); return l
@lru_cache(None)
def card(top, q, x, w=700):                                              # 예시 카드 (상표 없음)
    l, d = layer(w + 60, 250); d.rectangle([0, 30, w - 1, 249], WHITE); d.rectangle([0, 30, w - 1, 98], NAVY); d.text((32, 66), top, WHITE, nf(46), "lm"); d.text((32, 176), q, INK, nf(nfit(q, w - 150, 88)), "lm")
    if x: tick(d, w - 24, 84, 76, False)
    return l
BR = ["GYPNS", "HAIYEATBNB", "HASTER", "HEAVENBIRD", "LABOOMKEY", "LAKKZOOM", "LOYCEGUO", "MELVYFIORE", "NJ FOREVER", "ODAUSI", "YIBEICO"]
@lru_cache(None)
def brands(w=860):                                                       # 상표 11개 목록 (발표문 그대로)
    l, d = layer(w, 410); d.rectangle([0, 0, w - 1, 409], WHITE); d.rectangle([0, 0, w - 1, 75], RED); d.text((w / 2, 40), "CHECK FOR THESE 11 BRANDS", WHITE, nf(56), "mm")
    for j, q in enumerate(BR): x, y = 34 + (j // 6) * 430, 106 + (j % 6) * 53; d.rectangle([x, y - 8, x + 16, y + 8], RED); d.text((x + 34, y + 2), q, INK, nf(52), "lm")
    return l
SUM = ("1. UNPLUG IT. STOP USING IT", "2. CHECK FOR 11 BRANDS", "3. THROW IT AWAY")
HD = {"h1": ("", "HEATER FIRE WARNING"), "h2": ("", "HEATER FIRE WARNING"), "a1": ("", "U.S. FIRE WARNING: BUCKET HEATERS"), "n1": ("", "U.S. FIRE WARNING: BUCKET HEATERS"), "n2": ("", "459 FIRE REPORTS, ONE DEATH"), "n3": ("", "459 FIRE REPORTS, ONE DEATH"), "n4": ("", "11 BRANDS NOW ILLEGAL TO SELL"), "n5": ("", "11 BRANDS NOW ILLEGAL TO SELL"), "s1": ("", "IS ONE IN YOUR HOME?"), "a2": ("", "DO THESE 3 THINGS TODAY"), "t1": ("1", "UNPLUG IT. STOP USING IT"), "t2": ("1", "UNPLUG IT. STOP USING IT"), "t3": ("2", "CHECK YOUR OLD ORDERS"), "t4": ("3", "THROW IT AWAY"), "t5": ("3", "NEVER SELL IT OR GIVE IT AWAY"), "e1": ("", "PROTECT YOUR FAMILY"), "e2": ("", "SAVE THIS BRAND LIST"), "e3": ("", "SHARE WITH YOUR FAMILY"), "a4": ("", "SHARE WITH YOUR FAMILY")}
SAME = ("h1", "h2", "n1", "n3", "n5", "t2", "a4")                         # 제목이 앞 컷과 같아 다시 열지 않는 컷
CY = J.get("cardy", {})
def frame(i):
    k = max(j for j in range(len(CUT)) if F0[j] <= i); n = CUT[k][0]; a = F0[k] / FPS; t = i / FPS; im = Image.fromarray(frames(n)[i - F0[k]]); z = J[n].get("z", 1.) if n in J else 1.
    if z > 1.001: w, h = 720 / z, 1280 / z; x, y = (720 - w) / 2, (1280 - h) * .32; im = im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h))
    else: im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2))
    if n == "h2": put(im, big("FIRE IN MINUTES", "WHEN IT’S OUT OF WATER"), 540, 1083, pop(t, 1.1, .25))
    elif n == "n1": put(im, big("OUT OF WATER", "IT CAN IGNITE WITHIN MINUTES", 760), 540, 1060, pop(t, 5.15, .22))
    elif n == "n2": put(im, big("459", "REPORTS OF FIRES", 620), 540, 430, pop(t, c(2, 1), .25))
    elif n == "n5": put(im, big("ILLEGAL TO SELL", "IN THE U.S. AS OF DEC 31, 2026"), 540, 1060, pop(t, c(3, 2), .25))
    elif n == "t1": put(im, row("UNPLUG IT"), 540, 1130, pop(t, c(5, 1), .22))
    elif n == "t2": put(im, row("DON’T USE IT, EVEN IN WATER", 0), 540, 1130, pop(t, c(5, 2), .22))
    elif n == "t3": put(im, brands(), 540, 1003, pop(t, c(6, 1) + .1, .25))
    elif n == "t5":
        for j, (x, q) in enumerate((("DON’T SELL IT", c(7, 2)), ("DON’T GIVE IT AWAY", c(7, 3)))): put(im, row(x, 0, 640), 540, 330 + j * 118, pop(t, q, .22))
    if n in ("e1", "e2", "e3", "a4"):                                    # 3줄 요약은 마무리 내내. 저장 문장 때는 상표 목록도 함께
        for j, x in enumerate(SUM): put(im, row(x), 540, 922 + j * 116, pop(t, F0[15] / FPS + .12 + j * .12, .22))
        if n == "e2": put(im, brands(), 540, 630, pop(t, F0[16] / FPS + .05, .22))
    h, th = HD[n], a
    if n in SAME: th = -9
    im.paste(corner(), (0, 150), corner()); q = None
    for l in LN:
        for x in l["caps"]:
            if x[1] - .06 <= t < x[2] + .06 and not (x[1] < a - .1 and x[2] < a + .1): q = x
    lower(im, i, t, h, th, q and q[0])
    return im
def sound():
    s = Snd(TOTAL, 11); fire = s.bp(s.nz(2.5), 90, 1400); fire = s.nm(fire * (1 + .6 * np.sin(2 * pi * 5.3 * s.X(2.5)))) * np.minimum(1, (2.5 - s.X(2.5)) / .5)
    for q in s.r.uniform(0, 2.2, 26): s.add(q, s.nm(s.bp(s.nz(.03), 1500, 9000) * np.exp(-s.X(.03) * 160)), s.r.uniform(.03, .09))   # 불꽃 튀는 소리
    s.add(0, fire, .13); s.add(0, s.boom(), .26); s.add(.3, s.riser(.8), .10); s.add(1.1, s.boom(), .32)
    for n, a in CUT[2:]:
        if n not in ("t2", "a4"): s.add(a - .06, s.swish(.26), .10)
    s.add(2.45, s.boom(), .15); s.add(5.15, s.pop(), .14); s.add(c(2, 1), s.boom(), .24); s.add(9.4, s.low(.85), .05); s.add(c(3, 2), s.boom(), .22)
    for q in (c(5, 0), c(6, 0), c(7, 0)): s.add(q, s.ding(), .08)
    for q in (c(5, 1), c(7, 1)): s.add(q, s.good(), .08)
    for q in (c(5, 2), c(7, 2), c(7, 3)): s.add(q, s.buzz(), .09)
    s.add(c(6, 1) + .1, s.pop(), .14); s.add(CUT[16][1] + .05, s.pop(), .13)
    for j in range(3): s.add(CUT[15][1] + .12 + j * .12, s.pop(1 + j * .1), .12)
    s.add(c(9, 2) - .05, s.good(), .10); return s.o
m = sys.argv[1]
if m == "clips":
    for k, (n, _) in enumerate(CUT):                                      # 앵커는 16fps 그대로 제시간에, 나머지는 30fps 로 재생. 둘 다 1배속 + '조금, 많이' 박자 펴기
        if len(sys.argv) > 2 and n not in sys.argv[2].split(","): continue
        need = F0[k + 1] - F0[k]; f = os.path.join(H_, "후보v2", J[n]["file"] + ".mp4"); dst = os.path.join(B, f"k_{n}.mp4")
        if n[0] == "a": S = F0[k] / FPS - SV[n]["t0"] - J[n].get("late", 0)
        else: S = J[n].get("at", 0) / 30; g = os.path.join(B, f"q_{n}.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", "30", "-i", f, "-c:v", "libx264", "-crf", "8", "-r", "30", g], check=True); f = g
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
    finish(H_, T, TOTAL, sound(), r"H:\LUMIVANI\영상작업\mixkit-summers-here-91.mp3", F0[2] / FPS, os.path.join(B, "v.mp4"), os.path.join(ROOT, "final", "1231-01_final.mp4"), os.path.join(ROOT, "final", "1231-01_mobile.mp4"), below=12.)
