# -*- coding: utf-8 -*-
r"""
build_1221v3.py — 1221-01 세 번째 버전 = v2(전 구간 영상) + v1 연출(아이콘 팝업·효과음, 컷 시작 당김 줌). 원래 설명: 두 번째 버전: 대사마다 루미·바니가 그 말대로 움직이는 Wan 영상 한 컷 (나레이션·자막·행동 싱크)
첫 버전(build_1221.py, _build, final\1221-01_final.mp4)은 건드리지 않음. 나레이션·타임라인은 첫 버전 것을 그대로 씀(_build\l*.wav, timeline.json)
컷마다 그 대사 시간에 딱 맞게 재생 속도를 맞춤(±12% 안). 아이콘 팝업 대신 행동에 맞춘 효과음(FOLEY)
사용(편 폴더에서):
  python build_1221.py tts                 나레이션 + 타임라인
  PREVIEW="11,13" python build_1221.py     그 시점 그림만 preview 폴더에
  CHUNK=0/4 python build_1221.py           영상 조각 하나(0~3을 각각)
  python build_1221.py audio               조각 잇기 + 소리 → final
"""
import os, sys, json, math, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import icon_fx as fx
from icon_fx import ease, pop, put, scale, pill
EP = "1221-01"; W, H, FPS = 1080, 1920, 30; SR = 24000
WORK = os.path.join(HERE, "_build_v3"); FRW = os.path.join(HERE, "_build_v2"); WORK1 = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final"); os.makedirs(WORK, exist_ok=True); os.makedirs(FIN, exist_ok=True)
CLIP = os.path.join(HERE, "hook_클립", "hook_wan.mp4")
HOOK_IN, HOOK_OUT = 0.0, 7.0                 # 클립에서 쓰는 구간(초). 1/30초로 나누어떨어지게
HOOK_LEN = HOOK_OUT - HOOK_IN
NOPE_LEN = 1.25
BGM_DB = 12.0                                 # 3번 driving-ambition (기본 12dB)
LUFS = -14.5                                  # 최종 음량 목표(1216은 -21.9로 작았음), 최대 -1dBTP
SOURCE = "Source: FTC Consumer Alert (Dec 17)"
TEAL, YELLOW, RED = fx.TEAL, fx.YELLOW, fx.RED
LINES = [("nope", "", "Nope."),
  ("news", "Nobody official will ask for|your *cash in a shoebox.*", "Nobody official will ask for your cash in a shoebox."),
  ("news", "The FTC warns scammers are posing as its *own chairman,*|telling people to *mail all their money.*", "The F T C warns scammers are posing as its own chairman, telling people to mail all their money."),
  ("t1", "Number one. The FTC will *never* tell you to *mail cash,*", "Number one. The F T C will never tell you to mail cash,"),
  ("t1", "or *hand it to a courier.*", None),
  ("t2", "Number two. A *surprise call* or *pop-up* with a number?", None),
  ("t2", "*Hang up.* Find the real number|on the *official .gov site.*", "Hang up. Find the real number on the official dot gov site."),
  ("t3", "Number three. Search the name|plus the word *\"scam,\"*", "Number three. Search the name, plus the word, scam."),
  ("t3", "and *report it* at|*ReportFraud.ftc.gov*", "And report it at, report fraud dot F T C dot gov."),
  ("cta", "*Share this* with your family now.", None),
  ("cta", "Stay safe. Stay smart *with Lumivani.*", None)]
# 대사 번호 → (그림, 가운데 x, 가운데 y, 확대 시작, 끝)
V2 = os.path.join(HERE, "후보v2")
SHOTS = {1: ("v2_n1_04", .5, .5, 1.0, 1.04), 2: ("v2_n2_02", .5, .5, 1.0, 1.05), 3: ("v2_t1a_01", .5, .5, 1.0, 1.04), 4: ("v2_t1b_03", .5, .5, 1.04, 1.06),
         5: ("v2_t2a_02", .5, .5, 1.0, 1.04), 6: ("v2_t2b_04", .5, .5, 1.0, 1.04), 7: ("v2_t3a_06", .5, .5, 1.0, 1.04), 8: ("v2_t3b_03", .5, .5, 1.0, 1.04), 9: ("v2_cta_04", .5, .5, 1.0, 1.03)}
NOPE_CLIP = "q_x1_01"
ICONS = {3: ("nocash", .5, 540, 420), 5: ("hangup", .3, 540, 412), 7: ("searchscam", .3, 540, 500)}   # v1 아이콘 (대사 → 종류, 몇 초 뒤, x, y)
ICON_K = .62
FOLEY = [(1, .75, "pop"), (2, .55, "coins"), (2, 2.3, "coins"), (2, 4.0, "coins"), (4, .15, "box"), (5, .2, "buzz"), (6, .4, "tap"), (6, .6, "hangup"), (7, .25, "tap"), (7, .5, "tap"), (7, .75, "tap"), (7, 1.0, "tap"), (8, .2, "tap"), (8, .8, "pop"), (9, .35, "pop")]                                    # (대사 번호, 그 컷 시작 뒤 몇 초, 소리) — 영상 속 행동 시점에 맞춤
BADGE = {"news": ("TODAY'S NEWS", RED, (255, 255, 255)), "t1": ("TIP 1", YELLOW, (0, 0, 0)), "t2": ("TIP 2", YELLOW, (0, 0, 0)), "t3": ("TIP 3", YELLOW, (0, 0, 0))}
SUMMARY = ["Never mail cash", "Hang up, find the .gov", "Search + report it"]
CAP_Y = 1395; SPLIT = {1: .45, 2: .55, 6: .42, 7: .55, 8: .35}          # 긴 대사에서 앞부분이 차지하는 비율
FB = os.path.join(UP, "fonts", "Inter-Bold.otf"); FX = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
PHONE = (.30, .56)                            # k1 그림에서 신발상자 가운데 (SCAM 도장 자리)
BANI = (.5, .36)                              # nope 영상에서 바니 얼굴
STAMP_LINE = 1                                # SCAM 도장을 찍는 대사, 그 컷 시작 뒤 몇 초
STAMP_T = 1.75

def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
    st = k.get_voice_style("af_heart") * .5 + k.get_voice_style("af_bella") * .5
    t = HOOK_LEN + .22; L = []
    for i, (seg, cap, say) in enumerate(LINES):
        if seg == "nope": s, sr = k.create("Nope.", voice=k.get_voice_style("af_bella"), speed=.85, lang="en-us")
        else: s, sr = k.create(say or cap.replace("*", ""), voice=st, speed=1.22, lang="en-us")
        ix = np.where(np.abs(s) > .01)[0]; s = s[max(0, ix[0] - int(.03 * sr)):ix[-1] + int(.08 * sr)]
        sf.write(os.path.join(WORK, f"l{i}.wav"), s, sr); d = len(s) / sr
        if i == 1: t = HOOK_LEN + NOPE_LEN + .15
        elif i > 1: t += .38 if seg != LINES[i - 1][0] else .16
        L.append(dict(i=i, seg=seg, cap=cap, start=round(t, 3), dur=round(d, 3))); t += d
    total = t + .45
    S = [dict(id="hook", start=0.0), dict(id="nope", start=HOOK_LEN), dict(id="news", start=HOOK_LEN + NOPE_LEN)]
    for q in ("t1", "t2", "t3", "cta"): S.append(dict(id=q, start=next(l["start"] for l in L if l["seg"] == q) - .2))
    for j, s in enumerate(S): s["end"] = S[j + 1]["start"] if j + 1 < len(S) else total
    json.dump(dict(total=total, segs=S, lines=L), open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for l in L: print(f"{l['seg']:<5}{l['start']:6.2f} +{l['dur']:.2f} {l['cap']}")
    print("total", round(total, 2))

_fr = {}
def frames(n):
    """후보v2/<n>.mp4 → 32fps로 보간한 프레임 jpg들(_build_v2/c_<n>)"""
    d = os.path.join(FRW, "c_" + n)
    if not os.path.isdir(d) or not os.listdir(d):
        os.makedirs(d, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(V2, n + ".mp4"), "-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:vsbmc=1", "-q:v", "2", os.path.join(d, "%04d.jpg")], check=True)
    if n not in _fr: _fr[n] = sorted(glob.glob(os.path.join(d, "*.jpg")))
    return _fr[n]
def cview(n, k, cx, cy, z):
    """영상 n의 k번째 프레임(0~1 비율 k)을 화면 크기로 잘라 확대"""
    fs = frames(n); im = Image.open(fs[min(len(fs) - 1, max(0, int(k * (len(fs) - 1) + .5)))]).convert("RGB")
    b = min(im.width / W, im.height / H); w, h = W * b / z, H * b / z
    x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h)), (x, y, w, h, im.width, im.height)
def rate(n, d):
    """컷 길이 d초에 영상(30fps 재생) 길이를 맞추는 비율 — 0.88~1.25 밖이면 끝 프레임에서 멈추거나 덜 보임"""
    L = len(frames(n)) / FPS; return min(1.25, max(.88, L / d)), L

_im = {}
def src(n):
    if n not in _im:
        if n == "last":
            p = os.path.join(WORK, "last.png")
            if not os.path.exists(p): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(HOOK_OUT - .06), "-i", CLIP, "-frames:v", "1", p], check=True)
        else: p = os.path.join(HERE, f"{EP}_{n}.png")
        im = Image.open(p).convert("RGB"); k = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * k * 1.4), math.ceil(im.height * k * 1.4)), Image.LANCZOS)
        _im[n] = im
    return _im[n]
def view(n, cx, cy, z):
    im = src(n); b = min(im.width / W, im.height / H); w, h = W * b / z, H * b / z
    x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h)), (x, y, w, h, im.width, im.height)
def at(v, p): return (p[0] * v[4] - v[0]) / v[2] * W, (p[1] * v[5] - v[1]) / v[3] * H

def caption(text, size=66):
    f = ImageFont.truetype(FX, size); sp = f.getlength(" "); acc = False; words = []
    for w in text.split(" "):
        runs = []; cur = ""
        for ch in w:
            if ch == "*":
                if cur: runs.append((cur, acc)); cur = ""
                acc = not acc
            else: cur += ch
        if cur: runs.append((cur, acc))
        words.append(runs)
    wl = lambda w: sum(f.getlength(t) for t, _ in w)
    full = sum(map(wl, words)) + sp * (len(words) - 1); lines = [words]
    if full > 880:                                               # 두 줄: 길이가 비슷하게 나뉘는 자리
        best = min(range(1, len(words)), key=lambda i: abs(sum(map(wl, words[:i])) - sum(map(wl, words[i:]))))
        lines = [words[:best], words[best:]]
    if size > 50 and max(sum(map(wl, l)) + sp * (len(l) - 1) for l in lines) > 930: return caption(text, size - 2)   # 넘치면 글자를 조금 줄임
    im = Image.new("RGBA", (W, 86 * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        lw = sum(map(wl, l)) + sp * (len(l) - 1); x = (W - lw) / 2
        if lw > 960: print("자막 너무 넓음:", text)
        for w in l:
            for t, a in w:
                d.text((x, 10 + j * 86), t, font=f, fill=((255, 226, 60) if a else (255, 255, 255)) + (255,), stroke_width=8, stroke_fill=(0, 0, 0, 255)); x += f.getlength(t)
            x += sp
    return im

def rows():
    out = []
    f = ImageFont.truetype(FX, 50)
    for i, t in enumerate(SUMMARY):
        w = 830; im = Image.new("RGBA", (w, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 103), radius=52, fill=(12, 16, 20, 225)); d.ellipse((14, 14, 90, 90), fill=YELLOW + (255,))
        fx.ctext(d, 52, 51, str(i + 1), ImageFont.truetype(FX, 48), (0, 0, 0, 255)); d.text((112, 21), t, font=f, fill=(255, 255, 255, 255))
        if 112 + f.getlength(t) > w - 20: print("요약 넘침", t)
        out.append(im)
    return out

SHOTS_I = sorted(SHOTS)
def setup():
    T = json.load(open(os.path.join(HERE, "timeline.json"))); L, S, total = T["lines"], T["segs"], T["total"]
    caps = {l["i"]: [caption(c) for c in l["cap"].split("|")] for l in L if l["cap"]}; rw = rows()
    f = ImageFont.truetype(FB, 32); w = int(f.getlength(SOURCE) + 48); card = Image.new("RGBA", (w, 62), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w - 1, 61), radius=16, fill=(10, 12, 14, 215)); d.text((24, 11), SOURCE, font=f, fill=(240, 242, 245, 255))
    shots = []
    for i, s in sorted(SHOTS.items()):
        first = i == 0 or L[i]["seg"] != L[i - 1]["seg"]; shots.append([HOOK_LEN + NOPE_LEN if i == 1 else L[i]["start"] - (.2 if first else .08), *s])
    for j, s in enumerate(shots): s.append(shots[j + 1][0] if j + 1 < len(shots) else total)
    cst = next(s for s in S if s["id"] == "cta")["start"]
    for s_ in shots: print(f"컷 {s_[1]:<11} {s_[0]:6.2f}~{s_[6]:6.2f} ({s_[6]-s_[0]:.2f}초) 영상 {len(frames(s_[1]))/FPS:.2f}초 → 속도 {rate(s_[1], s_[6]-s_[0])[0]:.2f}") if os.environ.get("SHOWCUTS") else None

    def render(t):
        seg = next((s for s in reversed(S) if s["start"] <= t + 1e-6), S[0]); u0 = t - seg["start"]
        if seg["id"] == "nope":                                  # 화면 정지 + 진짜 바니로 확 당김
            k = ease(u0 / .16); z = 1.0 + .04 * k + .04 * u0; cx, cy = .5 + (BANI[0] - .5) * k, .5 + (BANI[1] - .5 + .03) * k
            if .16 < u0 < .42: cx += .006 * math.sin(u0 * 90) * (1 - (u0 - .16) / .26)
            im, _ = cview(NOPE_CLIP, min(1, u0 * 1.0 / (len(frames(NOPE_CLIP)) / FPS)), cx, cy, z); im = ImageEnhance.Color(im).enhance(1 - .25 * k); fr = im.convert("RGBA")
            if u0 > .2:
                n = fx.cached("nope", lambda: big("NOPE.", 250)); q = (u0 - .2) / .13; put(fr, scale(n, 1.9 - .9 * ease(q)), W / 2, 1560, min(1, q * 1.6))
            return fr.convert("RGB")
        sh = next(s for s in reversed(shots) if s[0] <= t + 1e-6); u = (t - sh[0]) / max(.1, sh[6] - sh[0])
        r, Ln = rate(sh[1], sh[6] - sh[0]); k = min(1, (t - sh[0]) * r / Ln)
        punch = .05 * math.exp(-(t - sh[0]) * 9)              # v1처럼 컷 시작에 살짝 당김
        im, v = cview(sh[1], k, sh[2], sh[3], sh[4] + (sh[5] - sh[4]) * ease(u) + punch); fr = im.convert("RGBA")
        if seg["id"] == "news":                                  # 상자 위에 SCAM 도장
            q = (t - shots[STAMP_LINE - 1][0] - STAMP_T) / .12 if sh is shots[STAMP_LINE - 1] else -1
            if q > 0: x, y = at(v, PHONE); put(fr, scale(fx.stamp("SCAM", 96), 2 - ease(q)), max(330, min(x, W - 320)), y, min(1, q * 1.5))
            put(fr, card, W / 2, 1600, ease((u0 - .3) / .25) * (1 - ease((t - seg["end"] + .2) / .2)))
        for i, (kind, dt, x, y) in ICONS.items():
            q = t - L[i]["start"] - dt
            if 0 <= q <= fx.DUR[kind]:
                lay = Image.new("RGBA", (round(W / ICON_K), 1000), (0, 0, 0, 0)); fx.popup(lay, kind, q, lay.width / 2, 500); put(fr, scale(lay, ICON_K), x, y)
        if seg["id"] in BADGE:
            b = BADGE[seg["id"]]; put(fr, scale(pill(b[0], 54, b[1], b[2]), .6 + .4 * pop((u0 - .08) / .35)), W / 2, 235, ease((u0 - .08) / .12) * (1 - ease((t - seg["end"] + .15) / .15)))
        if seg["id"] == "cta":
            for i, r in enumerate(rw):
                q = t - (cst + .25 + i * .38)
                if q > 0:
                    put(fr, r, W / 2 - 30 - (1 - ease(q / .22)) * 70, 260 + i * 122, ease(q / .2))
                    if q > .2: put(fr, scale(fx.check(84), .4 + .6 * pop((q - .2) / .3)), W / 2 + 400, 260 + i * 122)
        for j, l in enumerate(L):
            if l["i"] not in caps: continue
            st = l["start"] - .06; en = L[j + 1]["start"] - .06 if j + 1 < len(L) else total + 1
            if st <= t < en:
                cs = caps[l["i"]]; c = cs[0]
                if len(cs) > 1:                                  # 긴 대사: 자막을 둘로 나눠 차례로(SPLIT = 앞부분 비율)
                    m = l["start"] + l["dur"] * SPLIT[l["i"]]
                    if t < m: en = m
                    else: st, c = m, cs[1]
                put(fr, scale(c, .94 + .06 * ease((t - st) / .1)), W / 2, CAP_Y, ease((t - st) / .08) * (1 - ease((t - en + .08) / .08)))
        if 0 <= t - sh[0] < .1 and L[SHOTS_I[shots.index(sh)]]["seg"] != L[SHOTS_I[shots.index(sh)] - 1]["seg"]: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - (t - sh[0]) / .1)))))
        return fr.convert("RGB")
    return render, T

def big(t, s):
    f = ImageFont.truetype(FX, s); w = int(f.getlength(t) + 80); im = Image.new("RGBA", (w, int(s * 1.35)), (0, 0, 0, 0))
    fx.ctext2 = None; d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=f, stroke_width=18)
    d.text(((w - b[0] - b[2]) / 2, (im.height - b[1] - b[3]) / 2), t, font=f, fill=YELLOW + (255,), stroke_width=18, stroke_fill=(0, 0, 0, 255)); return fx.shadowed(im, 16)

def foley(kind, rs):
    """행동에 맞춘 짧은 효과음"""
    T_ = lambda d: np.arange(int(d * SR)) / SR
    def coin(f, a, dec=26): x = T_(.22); return sum(w * np.sin(2 * np.pi * f * k * x + p) for k, w, p in ((1, 1, 0), (1.51, .7, 1), (2.37, .5, 2), (3.12, .3, .5))) / 2.5 * np.exp(-x * dec) * np.minimum(1, x / .0015) * a
    def mix(parts, d):
        o = np.zeros(int(d * SR))
        for t0, s_ in parts: i = int(t0 * SR); s_ = s_[:len(o) - i]; o[i:i + len(s_)] += s_
        return o
    if kind == "coins": t = 0; p = []
    if kind == "coins":
        for _ in range(9): p.append((t, coin(rs.uniform(1700, 3200), rs.uniform(.12, .26), 30))); t += rs.uniform(.03, .08)
        return mix(p, 1.0)
    if kind == "buzz":
        x = T_(.4); b = np.sin(2 * np.pi * 155 * x) * (np.sin(2 * np.pi * 300 * x) > -.2) * np.minimum(1, x / .01) * np.minimum(1, (.4 - x) / .02) * .35
        return mix([(0, b), (.55, b), (1.1, b)], 1.6)
    if kind == "tap":   # 화면 톡
        x = T_(.06); return np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 90) * .5
    if kind == "hangup":   # 전화 끊는 '뚝뚝'
        x = T_(.12); b = np.sin(2 * np.pi * 480 * x) * np.exp(-x * 30) * .3; return mix([(0, b), (.16, b)], .35)
    if kind == "keys":     # 자판
        p = []; t = 0
        for _ in range(int(rs.integers(14, 20))):
            x = T_(.03); p.append((t, np.convolve(rs.standard_normal(len(x)), np.ones(6) / 6, "same") * np.exp(-x * 160) * rs.uniform(.25, .45))); t += rs.uniform(.07, .14)
        return mix(p, t + .1)
    if kind == "enter":
        x = T_(.05); k = np.convolve(rs.standard_normal(len(x)), np.ones(4) / 4, "same") * np.exp(-x * 110) * .7
        x2 = T_(.35); d = (np.sin(2 * np.pi * 880 * x2) + np.sin(2 * np.pi * 1320 * x2) * .6) * np.exp(-x2 * 9) * .25
        return mix([(0, k), (.06, d)], .45)
    if kind == "box":      # 상자 꽉 끌어안기 / 멈춤
        x = T_(.18); return np.convolve(rs.standard_normal(len(x)), np.ones(40) / 40, "same") * np.exp(-x * 25) * 2.2
    if kind == "pop":
        x = T_(.25); return np.sin(2 * np.pi * (500 * x + 900 * x ** 2)) * np.exp(-x * 14) * .35
    raise ValueError(kind)

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", "-video_track_timescale", "30000"]
def bubble(lines, tag=None, think=False, tip=None, w=820, fs=58):
    """말풍선: lines=[(글자, 강조?)], tag=빨간 머리표, think=생각 풍선(꼬리가 동그라미), tip=(꼬리 끝 x, y) 풍선 기준 상대좌표"""
    f = ImageFont.truetype(FX, fs); lh = round(fs * 1.28); th = (pill(tag[0], 40, tag[1]).height - 30) if tag else 0
    h = th + lh * len(lines) + 56; pad = max(160, abs(tip[1]) + 40, abs(tip[0]) + 40) if tip else 160; im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = pad, pad
    if tip:                                                     # 꼬리
        tx, ty = tip; bx = x0 + w * (.5 + .25 * (1 if tx > 0 else -1)); by = y0 + (h if ty > 0 else 0)
        if think:
            for k, r in ((.45, 22), (.75, 13)): cx, cy = bx + tx * k, by + ty * k; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)
        else: d.polygon([(bx - 34, by), (bx + 34, by), (bx + tx, by + ty)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=60 if think else 38, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=6)
    if tip and not think:                                       # 꼬리와 풍선 사이 선 지우기
        tx, ty = tip; bx = x0 + w * (.5 + .25 * (1 if tx > 0 else -1)); by = y0 + (h if ty > 0 else 0)
        d.polygon([(bx - 28, by - 4 * (1 if ty > 0 else -1)), (bx + 28, by - 4 * (1 if ty > 0 else -1)), (bx + tx * .2, by + ty * .2)], fill=(255, 255, 255, 255))
    y = y0 + 28
    if tag:
        t = pill(tag[0], 40, tag[1]); im.alpha_composite(t, (round(x0 + (w - t.width) / 2), round(y - 10))); y += th
    for t, a in lines:
        tw = f.getlength(t); d.text((x0 + (w - tw) / 2, y), t, font=f, fill=((215, 30, 30) if a else (20, 20, 24)) + (255,)); y += lh
    return fx.shadowed(im, 14)

HOOK_BUBBLES = [   # (시작, 끝, 풍선, 가운데 x, y) — 훅이 무슨 상황인지: 사기 전화가 현금을 상자에 담아 보내라고 시킴 → 루미가 들고 나감
    (.25, 2.9, lambda: bubble([("\"This is the FTC.", 0), ("Mail ALL", 1), ("your cash", 1), ("in a box. NOW!\"", 1)], tag=("SCAM CALL", RED), w=470, fs=48, tip=(-10, 215)), 843, 1070),
    (3.25, 6.85, lambda: bubble([("Okay... mailing", 0), ("all my cash now!", 0)], think=True, tip=(-60, 100), w=700), 600, 250)]
HOOK_PHONE = (740, 1551)                       # 훅 첫 컷에서 빨간 휴대폰 — 진동에 맞춰 빨간 고리가 퍼짐(말풍선 소리가 여기서 남)

def hook_video():
    """훅 클립 + 말풍선(나레이션 없는 첫 7초가 무슨 상황인지 보이게)"""
    raw = os.path.join(WORK, "p_hook_raw.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(HOOK_IN), "-i", CLIP, "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5,fps={FPS},setsar=1", "-frames:v", str(round(HOOK_LEN * FPS)), "-an", *ENC, raw], check=True)
    bs = [(a, b, mk(), x, y) for a, b, mk, x, y in HOOK_BUBBLES]
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", raw, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, os.path.join(WORK, "p_hook.mp4")], stdin=subprocess.PIPE)
    n = 0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        t = n / FPS; fr = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
        if t < 2.9:                                             # 휴대폰 진동 고리 (소리 .05 .9 1.75초)
            d = ImageDraw.Draw(fr)
            for t0 in (.05, .9, 1.75):
                q = (t - t0) / .7
                if 0 <= q < 1:
                    r = 150 + 170 * ease(q); al = int(230 * (1 - q)); d.ellipse((HOOK_PHONE[0] - r, HOOK_PHONE[1] - r * .45, HOOK_PHONE[0] + r, HOOK_PHONE[1] + r * .45), outline=RED + (al,), width=9)
        for a, b, im, x, y in bs:
            if a <= t < b: put(fr, scale(im, .55 + .45 * pop((t - a) / .35)), x, y, ease((t - a) / .1) * (1 - ease((t - b + .15) / .15)))
        wr.stdin.write(fr.convert("RGB").tobytes()); n += 1
    wr.stdin.close(); wr.wait(); rd.wait(); print("hook", n)
    if os.environ.get("HOOKPREV"):
        for t in map(float, os.environ["HOOKPREV"].split(",")): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(WORK, "p_hook.mp4"), "-frames:v", "1", os.path.join(HERE, "preview", f"h{t:04.2f}.jpg")])

def chunk(a, n):
    render, T = setup(); f0 = round(HOOK_LEN * FPS); f1 = math.ceil(T["total"] * FPS); e = np.linspace(f0, f1, n + 1).astype(int)
    tmp = os.path.join(WORK, f"tmp{a}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, tmp], stdin=subprocess.PIPE)
    for i in range(e[a], e[a + 1]): p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, os.path.join(WORK, f"p_{a}.mp4")); print("chunk", a, e[a + 1] - e[a])

def audio():
    import soundfile as sf
    T = json.load(open(os.path.join(HERE, "timeline.json"))); total = T["total"]; rs = np.random.default_rng(10); tr = np.zeros(int((total + .5) * SR), np.float32)
    def add(t0, s): i = int(t0 * SR); s = s[:len(tr) - i]; tr[i:i + len(s)] += s.astype(np.float32)
    sp = []
    for l in T["lines"]: s, _ = sf.read(os.path.join(WORK1, f"l{l['i']}.wav"), dtype="float32"); sp.append(s); add(l["start"], s)
    pk = np.abs(tr).max(); tr *= .85 / pk; ndb = 20 * math.log10(np.sqrt(np.mean((np.concatenate(sp) * .85 / pk) ** 2)))
    x = np.arange(int(.2 * SR)) / SR; scr = np.convolve(rs.standard_normal(len(x)), np.ones(4) / 4, "same") * np.sin(np.pi * x / .2) * (.6 + .4 * np.sin(2 * np.pi * 38 * x)) * .22
    add(HOOK_LEN, scr); x = np.arange(int(.4 * SR)) / SR; add(HOOK_LEN + .22, np.sin(2 * np.pi * (110 * x - 60 * x ** 2)) * np.exp(-x * 11) * .4)          # 멈춤 '찍' + '둥'
    sh0 = {i: (HOOK_LEN + NOPE_LEN if i == 1 else T["lines"][i]["start"] - (.2 if T["lines"][i]["seg"] != T["lines"][i - 1]["seg"] else .08)) for i in SHOTS}
    for i, dt, kind in FOLEY: add(sh0[i] + dt, foley(kind, rs) * .5)
    ns = sh0[STAMP_LINE] + STAMP_T; add(ns + .08, np.sin(2 * np.pi * (150 * x - 90 * x ** 2)) * np.exp(-x * 14) * .35)                                       # SCAM 도장
    for i, (kind, dt, _, _) in ICONS.items(): add(T["lines"][i]["start"] + dt, fx.sfx(SR, kind) * .55)
    sf.write(os.path.join(WORK, "voice.wav"), np.clip(tr, -.97, .97), SR)
    def rms(p, ss, d):
        o = os.path.join(WORK, "pr.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-i", p, "-t", str(d), "-ac", "1", "-ar", str(SR), o], check=True)
        b, _ = sf.read(o); return 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9), 20 * math.log10(np.abs(b).max() + 1e-9)
    bgm = glob.glob(os.path.join(HERE, "*bgm.mp3"))[0]; b0 = HOOK_LEN + NOPE_LEN; g = ndb - BGM_DB - rms(bgm, 0, total - b0)[0]
    hr, hp = rms(CLIP, HOOK_IN, HOOK_LEN); hg = min(ndb - 2.5 - hr, 14); print(f"나레이션 {ndb:.1f}dB / 훅 {hr:.1f}dB(최대 {hp:.1f}) → {hg:+.1f} / BGM {g:+.1f}")
    open(os.path.join(WORK, "parts.txt"), "w").write("".join(f"file '{n}'\n" for n in ["p_hook.mp4"] + [f"p_{a}.mp4" for a in range(len(glob.glob(os.path.join(WORK, 'p_[0-9].mp4'))))]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(WORK, "parts.txt"), "-c", "copy", os.path.join(WORK, "v.mp4")], check=True)
    ms = int(b0 * 1000); mix = os.path.join(WORK, "mix.mov"); out = os.path.join(FIN, os.environ.get("OUT", f"{EP}_final_v3.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(WORK, "v.mp4"), "-i", os.path.join(WORK, "voice.wav"), "-ss", str(HOOK_IN), "-t", str(HOOK_LEN), "-i", CLIP, "-i", bgm, "-filter_complex",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[n];[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={hg:.2f}dB,alimiter=limit=0.45:level=false,afade=t=in:d=0.03,afade=t=out:st={HOOK_LEN - .08:.2f}:d=0.08[h];"
        f"[3:a]aresample=48000,atrim=0:{total - b0:.3f},volume={g:.2f}dB,afade=t=in:d=0.4,afade=t=out:st={total - b0 - .8:.3f}:d=0.8,adelay={ms}|{ms}[b];"
        f"[n][h][b]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95:level=false,atrim=0:{total:.3f}[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_f32le", "-t", f"{total:.3f}", mix], check=True)
    def measure(p):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
        return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
    g2 = LUFS - measure(mix)[0]
    for _ in range(4):                                                        # 키운 뒤 제한기를 거치면 조금 작아지므로 몇 번 맞춤
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mix, "-c:v", "copy", "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP (더한 값 {g2:+.1f}dB)"); print("done", out)

if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else ""
    if m == "tts": tts()
    elif m == "hook": hook_video()
    elif m == "audio": audio()
    elif os.environ.get("CHUNK"): chunk(*map(int, os.environ["CHUNK"].split("/")))
    elif os.environ.get("PREVIEW"):
        r, _ = setup(); os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for t in map(float, os.environ["PREVIEW"].split(",")): r(t).save(os.path.join(HERE, "preview", f"t{t:05.2f}.jpg"), quality=88)
