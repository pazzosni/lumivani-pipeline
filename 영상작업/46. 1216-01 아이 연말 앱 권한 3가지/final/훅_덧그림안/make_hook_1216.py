# -*- coding: utf-8 -*-
r"""1216-01 훅 v2 — Wan 클립 A+B를 잇고, 무슨 상황인지 읽히게 그림을 덧그림 → hook_클립\hook_wan.mp4 (1080x1920, 소리 포함)
 0~2초  산타 모자 앱이 태블릿에서 떠오름 → 루미가 '톡' 누름(파문) → 설치 막대가 차고 체크
 2초~끝 "Allow camera?" 같은 권한 카드가 하나씩 튀어나와 쌓임 → 마지막엔 루미 얼굴만 남기고 화면을 덮음
 hook_클립\last_clean.png = 카드 없는 마지막 장면(NEWS에서 씀)
사용: python.exe -X utf8 run.py make_hook_1216.py   (미리보기만: PREVIEW=1)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import icon_fx as fx
from icon_fx import SS, ease, pop, put, scale, shadowed
C = os.path.join(H, "후보"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
A, B = "1216-01_hA_02.mp4", "1216-01_hB_01.mp4"
LA, LB = 4.6, 2.8; SR = 48000; TAP = .45; W, HH, FPS = 1080, 1920, 30   # A·B 쓰는 길이(초), 버튼 누르는 순간
FB = os.path.join(H, "..", "fonts", "Inter-Bold.otf")
BTN, TAB_A, TAB_B = (285, 1290), (246, 1170), (275, 1290)               # 초록 버튼, A·B의 태블릿 가운데
# (시각, 종류, x, y, 기울기) — 얼굴 자리(x 500~1000, y 440~900)는 비워 둠
CARDS = [(2.0, "camera", 258, 330, -4), (2.9, "contacts", 252, 605, 3), (3.7, "location", 256, 880, -3), (4.72, "microphone", 285, 1300, 4),
         (5.2, "camera", 800, 1330, -5), (5.6, "contacts", 300, 1600, -3), (5.95, "location", 805, 1610, 4), (6.25, "microphone", 800, 285, 3),
         (6.5, "camera", 540, 1790, 2), (6.7, "location", 545, 1180, -2), (6.85, "contacts", 530, 110, -2), (6.98, "microphone", 540, 1465, 5), (7.1, "camera", 830, 1060, 3)]

def glyph(d, kind, x, y, s):
    if kind == "microphone":
        c = fx.INK + (255,); w = int(s * .09)
        d.rounded_rectangle((x - s * .17, y - s * .5, x + s * .17, y + s * .12), radius=int(s * .17), fill=c); d.arc((x - s * .32, y - s * .34, x + s * .32, y + s * .3), 0, 180, fill=c, width=w)
        d.line([(x, y + s * .28), (x, y + s * .48)], fill=c, width=w); d.line([(x - s * .2, y + s * .48), (x + s * .2, y + s * .48)], fill=c, width=w)
    else: fx.glyph(d, {"camera": "cam", "contacts": "person", "location": "pin"}[kind], x, y, s, fx.INK)

def card(kind, ang, lit):
    def mk():
        w, h = 480, 264; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=36 * SS, fill=(255, 255, 255, 255), outline=fx.RED + (255,), width=9 * SS)
        glyph(d, kind, 78 * SS, 92 * SS, 92 * SS); f = ImageFont.truetype(FB, 52 * SS)
        d.text((142 * SS, 24 * SS), "Allow", font=f, fill=fx.INK + (255,)); d.text((142 * SS, 82 * SS), kind + "?", font=f, fill=fx.RED + (255,))
        d.rounded_rectangle((34 * SS, 168 * SS, (w - 34) * SS, 236 * SS), radius=34 * SS, fill=((70, 225, 125) if lit else (30, 150, 80)) + (255,))
        fx.ctext(d, w * SS / 2, 202 * SS, "ALLOW", ImageFont.truetype(FB, 42 * SS), (255, 255, 255, 255))
        return shadowed(scale(im.rotate(ang, resample=Image.BICUBIC, expand=True), 1 / SS), 12)
    return fx.cached(("hcard", kind, ang, lit), mk)

def overlay(fr, t):
    if t < 2.12:                                                                    # 산타 앱: 떠오름 → 톡 → 설치 막대 → 체크
        k = pop(t / .3) if t < .3 else 1; hit = math.exp(-(t - TAP) * 9) * math.sin((t - TAP) * 30) * .10 if t > TAP else 0
        out = 1 - ease((t - 1.92) / .2); cx, cy = 196, 770
        put(fr, scale(fx.cached("santa_big", lambda: shadowed(fx.santa_icon(300), 14)), max(.05, (.3 + .7 * k) * (1 - hit))), cx, cy, out * ease((t + .05) / .1))
        if t > TAP + .1:
            q = ease((t - TAP - .1) / 1.05); bar = Image.new("RGBA", (300 * SS, 44 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
            d.rounded_rectangle((0, 0, 300 * SS - 1, 44 * SS - 1), radius=22 * SS, fill=(255, 255, 255, 255), outline=fx.INK + (255,), width=5 * SS)
            if q > .06: d.rounded_rectangle((9 * SS, 9 * SS, (9 + 282 * q) * SS, 35 * SS), radius=13 * SS, fill=fx.GREEN + (255,))
            put(fr, shadowed(scale(bar, 1 / SS), 6), cx, cy + 186, out)
        if t > 1.6: put(fr, scale(fx.check(116), .4 + .6 * pop((t - 1.6) / .25)), cx + 140, cy - 140, out)
        for j in range(2):                                                          # 발이 닿는 순간 파문
            u = (t - TAP - j * .12) / .5
            if 0 < u < 1:
                r = 40 + 170 * u; S = 460; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), outline=(255, 255, 255, int(255 * (1 - u))), width=14)
                put(fr, im, *BTN)
    for i, (t0, kind, x, y, ang) in enumerate(CARDS):
        u = t - t0
        if u < 0: continue
        k = ease(u / .16); ox, oy = TAB_A if t0 < LA else TAB_B; c = card(kind, ang, int(t * 5 + i) % 2 == 0)
        z = .15 + .85 * (pop(u / .32) if u < .32 else 1)
        put(fr, c if z == 1 else scale(c, z), ox + (x - ox) * k, oy + (y - oy) * k, ease(u / .05))
    return fr

def sound():
    rng = np.random.default_rng(1216); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); return np.convolve(rng.standard_normal(len(x)), np.ones(14) / 14, "same") * np.sin(np.pi * x / d) ** 2 * a
    def bell(a):                                                                    # 썰매 방울 '짤랑'
        x = T(.28); return sum(np.sin(2 * np.pi * f * x + p) for f, p in ((4200, 0), (5310, 1), (6470, 2), (7350, .5))) / 4 * np.exp(-x * 17) * np.minimum(1, x / .002) * a
    for i in range(int(LA / .23)): add(.02 + i * .23, bell((.16 if i % 4 == 0 else .10 if i % 2 == 0 else .065)))
    x = T(.1); add(TAP, np.sin(2 * np.pi * (900 * x - 2500 * x ** 2)) * np.exp(-x * 45) * .5)                     # 톡
    for i in range(6): add(TAP + .2 + i * .16, tone(520 + i * 70, .09, 30, .10))                                  # 설치 막대가 참
    for i, f in enumerate((988, 1319, 1976)): add(1.6 + i * .07, tone(f, .4, 8, .17))                             # 설치 끝 차임
    x = T(.45); add(LA, np.sin(2 * np.pi * (130 * x - 70 * x ** 2)) * np.exp(-x * 9) * .45)                       # 장면 바뀜 '둥'
    for n, c in enumerate(CARDS):                                                                                 # 카드마다 알림 '띵'
        f = 1180 * 2 ** (n / 24); add(c[0], swish(.12, .3)); add(c[0] + .03, tone(f, .35, 12, .22)); add(c[0] + .085, tone(f * 1.335, .35, 12, .16))
    for k in (1.1, .55): x = T(.42); add(LA + LB - k, np.tanh(2.5 * np.sin(2 * np.pi * 185 * x)) * np.sin(np.pi * x / .42) ** .5 * .2)   # 낮은 경고음 2번
    o *= .8 / np.abs(o).max(); p = os.path.join(O, "hook_sfx.wav")
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
    return p

if __name__ == "__main__":
    f = ";".join(f"[{i}:v]setpts={K}*PTS,fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=0:{L},setpts=PTS-STARTPTS,scale={W}:{HH}:flags=lanczos,setsar=1[v{i}]" for i, L, K in ((0, LA, 1), (1, LB, 1.17)))   # B는 살짝 느리게
    src = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", os.path.join(C, A), "-i", os.path.join(C, B), "-filter_complex", f + ";[v0][v1]concat=n=2:v=1[v]", "-map", "[v]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = os.path.join(O, "hook_wan.mp4"); pv = os.environ.get("PREVIEW"); n = round((LA + LB) * FPS); dst = None
    if pv: os.makedirs(os.path.join(H, "preview", "hook"), exist_ok=True)
    else: dst = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", sound(), "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", str(LA + LB), out], stdin=subprocess.PIPE)
    for i in range(n):
        b = src.stdout.read(W * HH * 3); assert len(b) == W * HH * 3, i
        im = Image.frombytes("RGB", (W, HH), b)
        if i == n - 1 and not pv: im.save(os.path.join(O, "last_clean.png"))
        if pv and i % 15 and i != n - 1: continue
        im = overlay(im.convert("RGBA"), i / FPS).convert("RGB")
        if pv: im.save(os.path.join(H, "preview", "hook", "h%03d.jpg" % i), quality=90)
        else: dst.stdin.write(im.tobytes())
    src.stdout.close(); src.wait()
    if dst: dst.stdin.close(); assert dst.wait() == 0
    print("OK", "preview" if pv else out)
