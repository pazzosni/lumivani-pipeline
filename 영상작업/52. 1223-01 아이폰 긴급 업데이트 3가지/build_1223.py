# -*- coding: utf-8 -*-
r"""
build_1223.py — 1223-01 「아이폰 긴급 보안 업데이트」 뉴스편 새 훅 기준 1호. 0초부터 나레이션, 3초에 NEWS, 무대사 구간·말풍선·NOPE 정지 화면 없음
사용(편 폴더에서, python.exe -X utf8 run.py build_1223.py ...):
  tts                  나레이션 + timeline.json
  preview 0,1.1,2,3    그 시점 그림만 preview\t*.jpg
  cuts [hA,hB]         컷 영상(전부 또는 일부) → _build\c_*.mp4
  audio                소리 만들고 이어 붙이기 → final
영상 클립이 아직 없으면 시작 그림(없으면 회색)으로 대신해 미리 볼 수 있음. 컷표는 cuts_1223.py
"""
import os, sys, json, math, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import icon_fx as fx
from icon_fx import ease, pop, put, scale, pill
EP = "1223-01"; W, H, FPS, SR = 1080, 1920, 30, 48000
WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final"); PRE = os.path.join(HERE, "preview"); V2 = os.path.join(HERE, "후보v2")
HOOK = 3.0; LUFS = -14.6; BGM_DB = 12.0        # 1번 bridge-n 기본 12dB (BGM_순서.txt)
SOURCE = "Source: Apple security update (Dec 21) · CISA (Dec 22)"
YELLOW, RED = fx.YELLOW, fx.RED
FB = os.path.join(UP, "fonts", "Inter-Bold.otf"); FX = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
LINES = [("hook", "*Hackers* could break into|*your iPhone!*", "Hackers could break into your iPhone!"),
  ("hook", "Update it *today.*", None),
  ("news", "Apple just patched a flaw it says may have been used|in *real attacks* on specific people.", None),
  ("news", "Until you update, that hole can *stay open.*", None),
  ("news", "Federal agencies must fix it by *Christmas Day.*", None),
  ("t1", "Number one. Settings, General, *Software Update.*", None),
  ("t1", "Install *27.3.1* today.", "Install twenty-seven point three point one today."),
  ("t2", "Number two. Turn on *Automatic Updates,*", None),
  ("t2", "so you don't miss the *next fix.*", None),
  ("t3", "Number three. A pop-up says you're hacked?", None),
  ("t3", "NOPE", "Nope."),
  ("t3", "Close it. Update only in *Settings.*", None),
  ("cta", "Mom's old update could leave *her* phone open, too.", None),
  ("cta", "*Save this,* and share it with your family now.", None),
  ("cta", "Stay safe. Stay smart *with Lumivani.*", None)]
SUMMARY = ["Update to 27.3.1", "Turn on auto updates", 'Ignore "hacked" pop-ups']
BADGE = {"t1": "TIP 1", "t2": "TIP 2", "t3": "TIP 3"}
CAP_Y = 1395
from cuts_1223 import CUTS, ICONS, FOLEY, BURST, TUGS, DRAGS      # 컷표

def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
    be = k.get_voice_style("af_bella"); st = k.get_voice_style("af_heart") * .5 + be * .5
    def say(t, v=st, sp=1.22):
        s, sr = k.create(t, voice=v, speed=sp, lang="en-us"); ix = np.where(np.abs(s) > .01)[0]; return s[max(0, ix[0] - int(.02 * sr)):ix[-1] + int(.07 * sr)], sr
    t = 0; L = []
    for i, (seg, cap, txt) in enumerate(LINES):
        full = txt or cap.replace("*", "").replace("|", " "); s, sr = say(full, be, .9) if cap == "NOPE" else say(full)
        sf.write(os.path.join(WORK, f"l{i}.wav"), s, sr); d = len(s) / sr; sp = 1
        if "|" in cap: a, b = (len(say(q.replace("*", ""))[0]) for q in cap.split("|")); sp = a / (a + b)
        if i == 0: t = .06
        elif seg != LINES[i - 1][0]: t = HOOK + .1 if seg == "news" else t + .34
        else: t += .12
        L.append(dict(i=i, seg=seg, cap=cap, start=round(t, 3), dur=round(d, 3), split=round(sp, 3))); t += d
    total = math.ceil((t + .45) * FPS) / FPS; json.dump(dict(total=total, lines=L), open(os.path.join(HERE, "timeline.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for l in L: print(f"{l['i']:>2} {l['seg']:<5}{l['start']:6.2f} ~{l['start'] + l['dur']:6.2f} {l['cap']}")
    print("훅 끝", round(L[1]["start"] + L[1]["dur"], 2), "/ 전체", round(total, 2))

T = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "timeline.json")) else None
if T:
    L, TOTAL = T["lines"], T["total"]; SEG0 = {}
    for l in L: SEG0.setdefault(l["seg"], l["start"] - .1)
    SEG0["hook"] = 0.0; SEG0["news"] = HOOK; SG = list(SEG0)
    def cst(c):                                  # 컷 시작: 숫자 = 초, (대사 번호, 더할 초), (대사 번호, "split")
        s = c["at"]
        if isinstance(s, (int, float)): return round(s * FPS) / FPS
        l = L[s[0]]; first = s[0] == 0 or L[s[0] - 1]["seg"] != l["seg"]
        v = l["start"] + l["dur"] * l["split"] if s[1] == "split" else (SEG0[l["seg"]] if first else l["start"] - .05) + s[1]
        return round(v * FPS) / FPS
    ST = [cst(c) for c in CUTS]; NF = [round(((ST[i + 1] if i + 1 < len(ST) else TOTAL) - s) * FPS) for i, s in enumerate(ST)]

def caption(text, size=66, wrap=880):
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
    if full > wrap:                                               # 두 줄: 길이가 비슷하게 나뉘는 자리
        best = min(range(1, len(words)), key=lambda i: abs(sum(map(wl, words[:i])) - sum(map(wl, words[i:]))))
        lines = [words[:best], words[best:]]
    if size > 50 and max(sum(map(wl, l)) + sp * (len(l) - 1) for l in lines) > 930: return caption(text, size - 2, wrap)   # 넘치면 글자를 조금 줄임
    lh = round(size * 1.22); im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        lw = sum(map(wl, l)) + sp * (len(l) - 1); x = (W - lw) / 2
        if lw > 960: print("자막 너무 넓음:", text)
        for w in l:
            for t, a in w:
                d.text((x, 14 + j * lh), t, font=f, fill=((255, 226, 60) if a else (255, 255, 255)) + (255,), stroke_width=max(8, size // 9), stroke_fill=(0, 0, 0, 255)); x += f.getlength(t)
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


# ───────── 속보 띠: 화면 맨 위, 화면 폭 전체 ─────────
BAND_H = 268
def band(text, col):
    def mk():
        im = Image.new("RGBA", (W, BAND_H + 34), (0, 0, 0, 0)); a = np.zeros((BAND_H, W, 4), np.uint8); y = np.linspace(1.12, .72, BAND_H)[:, None]
        for c in range(3): a[..., c] = np.clip(col[c] * y, 0, 255)
        a[..., 3] = 255; im.paste(Image.fromarray(a), (0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((0, BAND_H - 12, W, BAND_H), fill=(255, 255, 255, 255))
        for x in range(-60, W + 60, 72): d.polygon([(x, BAND_H + 34), (x + 36, BAND_H + 34), (x + 66, BAND_H), (x + 30, BAND_H)], fill=YELLOW + (255,))
        base = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(base).rectangle((0, BAND_H, W, BAND_H + 34), fill=(16, 16, 18, 255)); base.alpha_composite(im); im = base; d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FX, 112); z = 112
        while f.getlength(text) > W - 190: z -= 2; f = ImageFont.truetype(FX, z)
        tw = f.getlength(text); x0 = (W - tw - 118) / 2; cy = 172
        d.polygon([(x0 + 48, cy - 48), (x0 + 98, cy + 42), (x0 - 2, cy + 42)], fill=YELLOW + (255,)); fx.ctext(d, x0 + 48, cy + 12, "!", ImageFont.truetype(FX, 66), (20, 20, 20, 255))
        d.text((x0 + 118 + tw / 2, cy), text, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(90, 0, 0, 255)); return im
    return fx.cached(("band", text), mk)

# ───────── 클립 읽기: 1.0배(실제 속도), 빠른 구간은 원본 프레임, 느린 구간만 보간 ─────────
def clip_frames(c, n):
    p = os.path.join(V2, c["file"] + ".mp4")
    if not os.path.exists(p):
        q = os.path.join(HERE, f"{EP}_{c['img']}.png"); im = Image.open(q).convert("RGB") if os.path.exists(q) else Image.new("RGB", (W, H), (70, 74, 82))
        k = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2; return [im.crop((x, 0, x + W, H))] * n
    end = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.4"
    def rd(vf):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", vf + end, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        z = W * H * 3; return [raw[i:i + z] for i in range(0, len(raw) - z + 1, z)]
    ci = f"trim=start={max(0, c.get('in', 0) - .001):.4f},setpts=PTS-STARTPTS,"; src = rd(ci); mid = rd(ci + f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,")
    g = [np.frombuffer(f, np.uint8).reshape(H, W, 3)[::8, ::8].mean(2) for f in src]; mv = [float(np.sort(np.abs(b - a).ravel())[-a.size // 20:].mean()) for a, b in zip(g, g[1:])]
    out = []; kept = 0
    if c.get("jerk"):                              # 끌려가는 컷: 클립 시간을 '홱, 홱, 홱'에 맞춰 앞으로 감음(조금씩 가다가 당길 때 확)
        t0 = ST[CUTS.index(c)]; J = lambda t: sum(ease((t - q) / .15) for q in DRAGS) / len(DRAGS); e = c["jerk"] / 16 * FPS
        return [Image.frombytes("RGB", (W, H), mid[min(len(mid) - 1, round(e * (.4 * k / (n - 1) + .6 * J(t0 + k / FPS))))]) for k in range(n)]
    for k in range(n):
        q = k / FPS * 16 * c.get('sp', 1); i = int(q + 1e-6); near = min(len(src) - 1, int(q + .5)); kept += q > len(src) - .5
        fast = c.get('sp', 1) != 1 or i >= len(mv) or max(mv[max(0, i - 1):i + 2]) > c.get("fast", 38) or k >= len(mid); out.append(src[near] if fast else mid[k])
    if kept: print("  컷", c["id"], "끝 프레임 멈춤", kept, "장", flush=True)
    return [Image.frombytes("RGB", (W, H), f) for f in out]

def jerks(t):                                    # 끌려가는 정도 0~1: 홱, 홱, 홱
    return sum(ease((t - q) / .13) for q in DRAGS) / len(DRAGS)
def hook_view(im, c, dt, dur, t):
    """훅 화면: 계속 거칠게 흔들리고(손으로 든 카메라), 당길 때마다·유리가 터질 때 크게 튐"""
    S = lambda f, p: math.sin(2 * math.pi * f * t + p)
    x = 9 * S(5.3, 0) + 7 * S(8.7, 1.3) + 4 * S(12.1, 2); y = 9 * S(6.1, .7) + 7 * S(9.3, 2.1) + 4 * S(11.3, .4); r = .45 * S(4.7, 1) + .3 * S(7.9, 0); z = 0
    for t0, a, d in [(BURST, 72, 5)] + [(q, 34, 9) for q in TUGS] + [(q, 36, 8) for q in DRAGS]:
        if t >= t0 - 1e-6: u = t - t0; k = a * math.exp(-u * d); x += k * math.cos(u * 74); y += k * math.sin(u * 61 + .8); r += k / 26 * math.cos(u * 57); z += a / 700 * math.exp(-u * d)
    a, b = c["z"]; p = jerks(t) if c["id"] == "h4" else ease(dt / dur) if c["id"] != "h2" else min(1, dt / dur)
    z += a + (b - a) * p + c["punch"] * math.exp(-dt * 11) + .035
    w = math.radians(r); co, si = math.cos(w) / z, math.sin(w) / z; cx, cy = c["c"][0] * W, c["c"][1] * H; ox, oy = cx + x, cy + y + c["dy"]
    return im.transform((W, H), Image.AFFINE, (co, si, cx - co * ox - si * oy, -si, co, cy + si * ox - co * oy), Image.BICUBIC, fillcolor=(2, 0, 1))
def view(im, c, dt, dur, t):
    if c["id"][0] == "h": return hook_view(im, c, dt, dur, t)
    a, b = c.get("z", (1.0, 1.04)); z = a + (b - a) * ease(dt / dur) + c.get("punch", .05) * math.exp(-dt * 9)
    if t < HOOK + .2: z += .03
    w, h = W / z, H / z; cx, cy = c.get("c", (.5, .5)); x = min(max(cx * W - w / 2, 0), W - w); y = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))

_vg = None
def vignette():
    global _vg
    if _vg is None: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; r = np.clip((np.hypot(x * .9, y * .95) - .62) / .7, 0, 1) ** 1.3; _vg = Image.fromarray((r * 255).astype(np.uint8))
    return _vg
CAPS = {}
def capimg(txt, size, wrap=0):
    if (txt, size) not in CAPS: CAPS[(txt, size)] = caption(txt, size, wrap or 880)
    return CAPS[(txt, size)]
_card = None
def card():
    global _card
    if _card is None:
        f = ImageFont.truetype(FB, 31); w = int(f.getlength(SOURCE) + 48); _card = Image.new("RGBA", (w, 62), (0, 0, 0, 0)); d = ImageDraw.Draw(_card)
        d.rounded_rectangle((0, 0, w - 1, 61), radius=16, fill=(10, 12, 14, 225)); d.text((24, 11), SOURCE, font=f, fill=(240, 242, 245, 255))
    return _card
ROWS = None
def overlay(fr, t):
    global ROWS
    seg = next(s for s in reversed(SG) if SEG0[s] <= t + 1e-6); u0 = t - SEG0[seg]; nx = SG.index(seg) + 1; end = SEG0[SG[nx]] if nx < len(SG) else TOTAL + 1
    if seg == "hook":
        ph = 2 * math.pi * 1.25 * t                                                # 경고등이 도는 느낌: 초당 1.25번, 부드러운 밝기 변화만(번쩍임 아님)
        g = np.linspace(-1, 1, W // 8)[None, :]; sw = np.exp(-((g - 1.5 * math.sin(ph)) / .75) ** 2) * (.55 + .45 * math.cos(ph)); vg = np.asarray(vignette().resize((W // 8, H // 8))).astype(float) / 255
        al = Image.fromarray(np.clip((vg * .42 + sw * .20 * (.35 + vg)) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        v = Image.new("RGBA", (W, H), (205, 0, 6, 255)); v.putalpha(al); fr.alpha_composite(v)
        k = round((t - BURST) * FPS)
        if k in (0, 1): fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, (185, 60)[k])))       # 흰빛은 딱 2프레임, 한 번만
        fr.alpha_composite(band("SECURITY ALERT", (226, 20, 24)), (0, 0))
    if seg == "news":
        b = band("TODAY'S NEWS", (226, 20, 24)); fr.alpha_composite(b, (0, 0))
        if u0 < .12: fr.alpha_composite(Image.new("RGBA", (W, BAND_H - 12), (255, 255, 255, int(150 * (1 - u0 / .12)))), (0, 0))
        put(fr, card(), W / 2, 1600, ease((u0 - .3) / .25) * (1 - ease((t - end + .15) / .15)))
    for li, kind, dt, x, y, ik in ICONS:
        q = t - L[li]["start"] - dt
        if 0 <= q <= fx.DUR[kind] and t < end:
            lay = Image.new("RGBA", (round(W / ik), 1100), (0, 0, 0, 0)); fx.popup(lay, kind, q, lay.width / 2, 550); put(fr, scale(lay, ik), x, y, 1 - ease((t - end + .12) / .12))
    if seg in BADGE: put(fr, scale(pill(BADGE[seg], 62, YELLOW, (0, 0, 0)), .6 + .4 * pop((u0 - .04) / .35)), W / 2, 215, ease((u0 - .04) / .1) * (1 - ease((t - end + .12) / .12)))
    if seg == "cta":
        ROWS = ROWS or rows()
        for i, r in enumerate(ROWS):
            q = u0 - .2 - i * .32
            if q > 0:
                put(fr, r, W / 2 - 30 - (1 - ease(q / .2)) * 70, 235 + i * 116, ease(q / .18))
                if q > .2: put(fr, scale(fx.check(84), .4 + .6 * pop((q - .2) / .3)), W / 2 + 400, 235 + i * 116)
    for j, l in enumerate(L):
        a = max(0, l["start"] - .06) if j else 0; e = L[j + 1]["start"] - .06 if j + 1 < len(L) else TOTAL + 1
        if j == 0: e = ST[3]
        if j == 1: a = ST[3]
        if j + 1 < len(L) and L[j + 1]["seg"] == "news" and l["seg"] == "hook": e = HOOK
        if not a <= t < e: continue
        if l["cap"] == "NOPE":
            q = (t - l["start"]) / .11; put(fr, scale(fx.cached("nope", lambda: big("NOPE.", 250)), 1.9 - .9 * ease(q)), W / 2, 1420, min(1, max(0, q * 2))); continue
        cs = l["cap"].split("|"); m = l["start"] + l["dur"] * l["split"] if j else BURST          # 훅은 컷이 바뀌는 순간 자막도 바뀜
        if len(cs) > 1:
            if t < m: e = m; tx = cs[0]
            else: a, tx = m, cs[1]
        else: tx = cs[0]
        hk = l["seg"] == "hook"; sz, px, py, wr = HOOKCAP[(j, 0 if t < m or len(cs) < 2 else 1)] if hk else (74, W / 2, CAP_Y, 0); im = capimg(tx, sz, wr)
        put(fr, scale(im, (.8 if hk else .94) + (.2 if hk else .06) * (1 if t < .3 else pop((t - a) / .2) if hk else ease((t - a) / .1))), px, py, (1 if t < .1 else ease((t - a) / .06)) * (1 - ease((t - e + .05) / .05)))
HOOKCAP = {(0, 0): (108, 540, 1500, 985), (0, 1): (134, 735, 1440, 300), (1, 0): (116, 540, 1575, 985)}    # 훅 자막: 크기, 가운데 x, y, 줄바꿈 폭(얼굴·눈·발톱을 피한 자리)
def frames(i, want=None):
    c = CUTS[i]; n = NF[i]; seg = next(s for s in reversed(SG) if SEG0[s] <= ST[i] + .02)
    for k, im in enumerate(clip_frames(c, n)):
        t = ST[i] + k / FPS
        if want is not None and not any(abs(t - q) < .5 / FPS for q in want): continue
        o = view(im, c, k / FPS, n / FPS, t).convert("RGBA"); overlay(o, t); dt = k / FPS
        if dt < .1 and i > 2 and abs(SEG0[seg] - ST[i]) < .06: o.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(80 * (1 - dt / .1)))))
        yield t, o.convert("RGB")
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-profile:v", "high", "-video_track_timescale", "30000"]
def cut_video(i):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, os.path.join(WORK, f"c_{CUTS[i]['id']}.mp4")], stdin=subprocess.PIPE)
    for _, o in frames(i): p.stdin.write(o.tobytes())
    p.stdin.close(); return p.wait()
def prev(a):
    for t, o in frames(a[0], a[1]): o.save(os.path.join(PRE, f"t{t:05.2f}.jpg"), quality=88)

# ───────── 소리 ─────────
def hook_sound():
    """훅 소리(나레이션 rms .11 기준 절대 크기): 불길한 저음 + 사이렌(-10dB) + 빨라지는 심장 + 휙 + 유리·쿵 + 바닥 긁기, 3초 직전에 뚝"""
    r = np.random.default_rng(1223); n = int((HOOK + .1) * SR); o = np.zeros(n); t = np.arange(n) / SR
    def add(q, s, a=1.): i = int(q * SR); s = s[:n - i]; o[i:i + len(s)] += s * a
    X = lambda d: np.arange(int(d * SR)) / SR
    def bp(x, lo, hi): F_ = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F_[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F_, len(x))
    nz = lambda d: r.standard_normal(int(d * SR)); nm = lambda x: x / (np.abs(x).max() + 1e-9); gl = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); rm = lambda x: x / np.sqrt(np.mean(x ** 2))
    def heart(a): x = X(.22); return nm(gl(75 * np.exp(-x * 20) + 52) * np.exp(-x * 17) * np.minimum(1, x / .004) + .35 * gl(150 * np.exp(-x * 25) + 105) * np.exp(-x * 26)) * a
    def boom(): x = X(.7); return nm(np.tanh(2.4 * gl(130 * np.exp(-x * 9) + 42) * np.exp(-x * 9)) + bp(nz(.7), 40, 600) * np.exp(-x * 12) * .6)
    def glass():
        d = 1.0; x = X(d); s = nm(bp(nz(d), 1800, 15000) * np.exp(-x * 20) * 1.4 + bp(nz(d), 3500, 12000) * np.exp(-x * 7) * .25)
        for _ in range(60):
            t0 = r.exponential(.17); L_ = .14
            if t0 > d - L_: continue
            y = X(L_); f = r.uniform(2600, 8800); q = (np.sin(2 * np.pi * f * y) + .6 * np.sin(2 * np.pi * f * 1.47 * y)) * np.exp(-y * r.uniform(28, 65)); i = int(t0 * SR); s[i:i + len(q)] += q * r.uniform(.05, .22) * math.exp(-t0 * 2.4)
        return nm(s)
    # 저음: 반음 부딪히는 낮은 소리, 점점 커짐
    dr = np.tanh(1.6 * (np.sin(2 * np.pi * 49 * t) + .8 * np.sin(2 * np.pi * 51.9 * t) + .5 * np.sin(2 * np.pi * 98 * t) + .45 * np.sin(2 * np.pi * 103.8 * t) + .22 * np.sin(2 * np.pi * 147 * t)))
    add(0, rm(dr) * (.65 + .5 * t / HOOK), .062)
    # 사이렌: 0.8초마다 오르내림
    f = 620 + 430 * (.5 - .5 * np.cos(2 * np.pi * t / .8)); ph = 2 * np.pi * np.cumsum(f) / SR; add(0, rm(np.sin(ph) + .38 * np.sin(2 * ph) + .22 * np.sin(3 * ph)), .11 * 10 ** (-10 / 20))
    q = 0.02; gap = .50
    while q < 2.85: add(q, heart(.34)); add(q + min(.15, gap * .38), heart(.22)); q += gap; gap = max(.24, gap * .87)
    for q in TUGS + DRAGS:
        x = X(.2); add(max(0, q - .03), nm(bp(nz(.2), 500, 5000) * np.sin(np.pi * x / .2) ** 1.6), .22)
        x = X(.16); add(q, nm(gl(120 * np.exp(-x * 18) + 60) * np.exp(-x * 20)), .20)
    x = X(.2); add(BURST - .2, nm(bp(nz(.2), 800, 7000)) * (x / .2) ** 2.5, .25)
    add(BURST - .02, glass(), .50); add(BURST - .02, boom(), .58)
    # 바닥 긁는 소리: 끌려갈 때마다 세짐
    d = .97; x = X(d); e = .35 + sum(np.where(x + 2 >= q, np.exp(-(x + 2 - q) * 7), 0) for q in DRAGS); s = bp(nz(d), 900, 4200) * (.55 + .45 * np.sign(np.sin(2 * np.pi * (46 * x + 2 * np.sin(x * 21))))) + .5 * bp(nz(d), 2400, 3000)
    add(2.0, rm(np.convolve(s * e, np.ones(4) / 4, "same") * np.minimum(1, x / .02)), .042)
    i = int((HOOK - .035) * SR); k = int(.012 * SR); o[i:i + k] *= np.linspace(1, 0, k); o[i + k:] = 0
    return o
def rs24(s, sr): m = int(len(s) * SR / sr); return np.fft.irfft(np.pad(np.fft.rfft(s), (0, m // 2 + 1 - (len(s) // 2 + 1))), m) * m / len(s)
def dec(p, ss=0, d=None):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ss), *(["-t", str(d)] if d else []), "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f64le", "-"], capture_output=True, check=True).stdout, np.float64).copy()
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def audio():
    import soundfile as sf
    n = int(TOTAL * SR); rms = lambda x: np.sqrt(np.mean(x ** 2)); vo = np.zeros(n); fxs = np.zeros(n); rg = np.random.default_rng(10); sp = []
    def add(b, t, s): i = int(max(0, t) * SR); s = s[:max(0, n - i)]; b[i:i + len(s)] += s
    for l in L: s, sr = sf.read(os.path.join(WORK, f"l{l['i']}.wav")); s = rs24(s, sr); sp.append(s); add(vo, l["start"], s)
    ref = rms(np.concatenate(sp)); vo *= .11 / ref
    hk = hook_sound(); env = np.convolve(np.abs(vo[:len(hk)]), np.ones(2400) / 2400, "same"); duck = 1 - .42 * np.clip(env / .06, 0, 1); b = int(BURST * SR); duck[b:b + int(.06 * SR)] = 1.0; duck = np.convolve(np.pad(duck, 240, "edge"), np.ones(481) / 481, "valid")
    add(fxs, 0, hk * duck); sf.write(os.path.join(WORK, "hook_fx.wav"), hk * duck, SR)
    x = np.arange(int(.5 * SR)) / SR; add(fxs, HOOK - .02, np.sin(2 * np.pi * (180 * x - 120 * x ** 2)) * np.exp(-x * 9) * .3 + np.sin(2 * np.pi * 740 * x) * np.exp(-x * 12) * .1)      # NEWS '둥'
    g0 = {c["id"]: s for c, s in zip(CUTS, ST)}
    for cid, dt, kind in FOLEY: add(fxs, g0[cid] + dt, foley(kind, rg) * .3)
    for li, kind, dt, *_ in ICONS: add(fxs, L[li]["start"] + dt, fx.sfx(SR, kind).astype(float) * .32)
    q = next(l for l in L if l["cap"] == "NOPE")["start"]; add(fxs, q - .02, np.sin(2 * np.pi * (150 * x - 90 * x ** 2)) * np.exp(-x * 14) * .4)
    for i in range(3): add(fxs, SEG0["cta"] + .4 + i * .32, foley("pop", rg) * .22)
    bg = dec(glob.glob(os.path.join(HERE, "*bgm.mp3"))[0], 0, TOTAL - HOOK); bg *= .11 / rms(bg) * 10 ** (-BGM_DB / 20); k = int(.15 * SR); bg[:k] *= np.linspace(0, 1, k); k = int(.8 * SR); bg[-k:] *= np.linspace(1, 0, k)
    o = vo + fxs; add(o, HOOK, bg); wav = os.path.join(WORK, "mix.wav"); sf.write(wav, np.stack([o, o], 1), SR, subtype="FLOAT")
    print(f"나레이션 최대 {np.abs(vo).max():.2f} / 훅 효과음 최대 {np.abs(fxs[:int(3 * SR)]).max():.2f}")
    open(os.path.join(WORK, "l.txt"), "w").write("".join(f"file 'c_{c['id']}.mp4'\n" for c in CUTS)); vid = os.path.join(WORK, "v.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(WORK, "l.txt"), "-c", "copy", vid], check=True)
    out = os.path.join(FIN, os.environ.get("OUT", f"{EP}_final_v2.mp4")); old = dec(os.path.join(FIN, "이전_v1", f"{EP}_final.mp4")); p, q = int(3.5 * SR), int((TOTAL - 1) * SR); g = 0.
    for _ in range(5):                                # 본편(3.5초 뒤) 소리 크기를 v1과 똑같이 맞춤
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.3f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        e = 20 * math.log10(rms(old[p:q]) / rms(dec(out)[p:q]))
        if abs(e) < .03: break
        g += e
    I, P = measure(out); now = dec(out); print("본편 소리 v1과 상관", round(float(np.corrcoef(old[p:q], now[p:q])[0, 1]), 4), "크기 차이 dB", round(e, 3))
    print(f"길이 {TOTAL:.2f}초 / 음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP / {os.path.getsize(out) / 1e6:.1f}MB"); print("done", out)

if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    m = sys.argv[1] if len(sys.argv) > 1 else ""
    if m == "tts": tts()
    elif m == "show": [print(f"{c['id']:<5}{s:6.2f} {k / FPS:.2f}초 {c['file']}") for c, s, k in zip(CUTS, ST, NF)]
    elif m == "preview":
        w = sorted(map(float, sys.argv[2].split(",")))
        for i in range(len(CUTS)):
            q = [t for t in w if ST[i] - .017 <= t < ST[i] + NF[i] / FPS - .017]
            if q: prev((i, q))
    elif m == "cuts":
        only = sys.argv[2].split(",") if len(sys.argv) > 2 else [c["id"] for c in CUTS]; ix = [i for i, c in enumerate(CUTS) if c["id"] in only]
        ps = []
        if len(ix) == 1: sys.exit(cut_video(ix[0]))
        for i in ix:                                                          # 컷마다 따로 실행(5개씩)
            while sum(p.poll() is None for p in ps) >= 5: ps[0].wait() if ps[0].poll() is None else __import__("time").sleep(.3)
            ps.append(subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(HERE, "run.py"), "build_1223.py", "cuts", CUTS[i]["id"]]))
        assert not any(p.wait() for p in ps); print("cuts ok")
    elif m == "audio": audio()
