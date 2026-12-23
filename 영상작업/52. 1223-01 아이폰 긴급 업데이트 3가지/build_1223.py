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
from cuts_1223 import CUTS, ICONS, FOLEY, BURST, TUGS, HITS      # 컷표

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

# ───────── 유리 파편 (카메라 쪽으로 날아옴) ─────────
def shards():
    r = np.random.default_rng(23); o = []
    for i in range(46):
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(500, 2100); n = r.integers(3, 5); s = r.uniform(16, 74); w = np.sort(r.uniform(0, 2 * math.pi, n))
        o.append(dict(a=a, sp=sp, p=[(s * r.uniform(.5, 1.2) * math.cos(q), s * r.uniform(.5, 1.2) * math.sin(q)) for q in w], w=r.uniform(-9, 9), g=r.uniform(1.2, 3.2), red=r.random() < .35))
    return o
SH = shards()
def draw_shards(fr, u, ox, oy):
    if not 0 <= u < .75: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); al = int(215 * (1 - ease((u - .4) / .35)))
    for s in SH:
        k = 1 + s["g"] * u * 2; r = 330 + s["sp"] * u * (1 + u); x, y = ox + r * math.cos(s["a"]), oy + r * math.sin(s["a"]) + 900 * u * u; c, n = math.cos(s["w"] * u), math.sin(s["w"] * u)
        if math.hypot(x - FACE_[0], y - FACE_[1]) < FACE_[2]: continue            # 루미 얼굴 위로는 지나가지 않게
        q = [(x + k * (a * c - b * n), y + k * (a * n + b * c)) for a, b in s["p"]]
        d.polygon(q, fill=((255, 120, 110) if s["red"] else (225, 240, 250)) + (int(al * .55),)); d.line(q + q[:1], fill=(255, 255, 255, al), width=4)
    fr.alpha_composite(lay)
from cuts_1223 import SHARD_AT, FACE_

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
    for k in range(n):
        q = k / FPS * 16; i = int(q + 1e-6); near = min(len(src) - 1, int(q + .5)); kept += q > len(src) - .5
        fast = i >= len(mv) or max(mv[max(0, i - 1):i + 2]) > c.get("fast", 38) or k >= len(mid); out.append(src[near] if fast else mid[k])
    if kept: print("  컷", c["id"], "끝 프레임 멈춤", kept, "장", flush=True)
    return [Image.frombytes("RGB", (W, H), f) for f in out]

def shake_at(t):
    x = y = z = 0.
    for t0, a, d in [(BURST, 46, 6)] + [(h, 16, 13) for h in HITS] + [(q, 15, 12) for q in TUGS]:
        if t >= t0: u = t - t0; k = a * math.exp(-u * d); x += k * math.sin(u * 78); y += k * math.cos(u * 64); z += a / 900 * math.exp(-u * d)
    return x, y, z
def view(im, c, dt, dur, t):
    a, b = c.get("z", (1.0, 1.04)); z = a + (b - a) * ease(dt / dur) + c.get("punch", .05) * math.exp(-dt * 9); sx = sy = 0
    if t < HOOK + .2: sx, sy, zz = shake_at(t); z += zz + .03
    w, h = W / z, H / z; cx, cy = c.get("c", (.5, .5)); x = min(max(cx * W - w / 2 + sx, 0), W - w); y = min(max(cy * H - h / 2 + sy, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))

_vg = None
def vignette():
    global _vg
    if _vg is None: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; r = np.clip((np.hypot(x * .9, y * .95) - .62) / .7, 0, 1) ** 1.3; _vg = Image.fromarray((r * 255).astype(np.uint8))
    return _vg
CAPS = {}
def capimg(txt, size):
    if (txt, size) not in CAPS: CAPS[(txt, size)] = caption(txt, size, 985 if size > 100 else 880)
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
        v = Image.new("RGBA", (W, H), (190, 0, 0, 255)); k = .42 + .2 * math.sin(t * 16); v.putalpha(vignette().point(lambda p: int(p * k))); fr.alpha_composite(v)
        draw_shards(fr, t - BURST, *SHARD_AT)
        f = t - BURST
        if 0 <= f < .17: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(205 * (1 - f / .17) ** 1.4))))
        b = band("SECURITY ALERT", (226, 20, 24)); fr.alpha_composite(b, (0, 0))
        if int(t * 6) % 2 and t < .9: fr.alpha_composite(Image.new("RGBA", (W, BAND_H - 12), (255, 255, 255, 38)), (0, 0))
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
        if j + 1 < len(L) and L[j + 1]["seg"] == "news" and l["seg"] == "hook": e = HOOK
        if not a <= t < e: continue
        if l["cap"] == "NOPE":
            q = (t - l["start"]) / .11; put(fr, scale(fx.cached("nope", lambda: big("NOPE.", 250)), 1.9 - .9 * ease(q)), W / 2, 1420, min(1, max(0, q * 2))); continue
        cs = l["cap"].split("|"); m = l["start"] + l["dur"] * l["split"]
        if len(cs) > 1:
            if t < m: e = m; tx = cs[0]
            else: a, tx = m, cs[1]
        else: tx = cs[0]
        hk = l["seg"] == "hook"; im = capimg(tx, HOOKSZ[j][0 if t < m or len(cs) < 2 else 1]) if hk else capimg(tx, 74)
        put(fr, scale(im, (.8 if hk else .94) + (.2 if hk else .06) * (1 if t < .3 else pop((t - a) / .2) if hk else ease((t - a) / .1))), W / 2, CAP_Y, (1 if t < .1 else ease((t - a) / .06)) * (1 - ease((t - e + .05) / .05)))
HOOKSZ = {0: (124, 146), 1: (116,)}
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
    r = np.random.default_rng(1223); n = int((HOOK + 1.2) * SR); o = np.zeros(n)
    def add(t, s, a=1.): i = int(t * SR); s = s[:n - i]; o[i:i + len(s)] += s * a
    X = lambda d: np.arange(int(d * SR)) / SR
    def bp(x, lo, hi): F_ = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F_[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F_, len(x))
    nz = lambda d: r.standard_normal(int(d * SR)); nm = lambda x: x / (np.abs(x).max() + 1e-9); gl = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
    def thump(d=.4, f0=130): x = X(d); return nm(gl(f0 * np.exp(-x * 14) + 48) * np.exp(-x * 11) + bp(nz(d), 100, 1500) * np.exp(-x * 45) * .5)
    def boom(d=1.3): x = X(d); return nm(np.tanh(2.2 * gl(120 * np.exp(-x * 6) + 38) * np.exp(-x * 3.2)) + bp(nz(d), 40, 500) * np.exp(-x * 9) * .5)
    def crack(): x = X(.09); return nm(bp(nz(.09), 2500, 11000) * np.exp(-x * 70))
    def glass():                                                     # 와장창: 첫 터짐 + 조각 수십 개가 떨어지는 소리
        d = 1.3; x = X(d); s = bp(nz(d), 1800, 15000) * np.exp(-x * 17) * 1.4 + bp(nz(d), 3500, 12000) * np.exp(-x * 5) * .28; s = s / np.abs(s).max()
        for _ in range(70):
            t0 = r.exponential(.22); L_ = .16
            if t0 > d - L_: continue
            y = X(L_); f = r.uniform(2300, 8800); q = (np.sin(2 * np.pi * f * y) + .6 * np.sin(2 * np.pi * f * 1.47 * y)) * np.exp(-y * r.uniform(25, 60)); i = int(t0 * SR); s[i:i + len(q)] += q * r.uniform(.05, .26) * math.exp(-t0 * 1.6)
        return nm(s)
    add(0, thump(), .8); x = X(BURST); add(0, nm(np.tanh(1.5 * np.sin(2 * np.pi * 52 * x) + np.sin(2 * np.pi * 55.5 * x))) * (.25 + .75 * x / BURST), .3)   # 0초 '쿵' + 점점 커지는 낮은 웅웅
    for h in HITS: add(h, thump(.35, 170), .75); add(h + .01, crack(), .45)
    for t in np.linspace(.2, BURST - .06, 9): add(t, crack(), r.uniform(.1, .25))
    add(BURST - .22, nm(bp(nz(.22), 600, 6000)) * np.linspace(0, 1, int(.22 * SR)) ** 2, .4)
    add(BURST, glass(), 1.0); add(BURST, boom(), 1.0)
    for q in TUGS: x = X(.17); add(q, nm(bp(nz(.17), 500, 4500) * np.sin(np.pi * x / .17) ** 1.5), .35); add(q, thump(.2, 110), .4)
    x = X(1.0); add(1.95, nm(np.sin(2 * np.pi * 58 * x) + .7 * np.sin(2 * np.pi * 61.5 * x)) * np.minimum(1, x / .1) * np.linspace(.6, 1, len(x)), .28)
    i = int((HOOK - .02) * SR); o[i:] *= np.exp(-np.arange(n - i) / SR * 30)
    return o * .8 / np.abs(o).max()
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
    hk = hook_sound(); env = np.convolve(np.abs(vo[:len(hk)]), np.ones(2400) / 2400, "same"); duck = 1 - .35 * np.clip(env / .06, 0, 1); b = int(BURST * SR); duck[b:b + int(.18 * SR)] = 1.0
    add(fxs, 0, hk * duck * .92)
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
    out = os.path.join(FIN, os.environ.get("OUT", f"{EP}_final.mp4")); g = LUFS - measure(wav)[0]
    for _ in range(6):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .2: break
        g += LUFS - I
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
