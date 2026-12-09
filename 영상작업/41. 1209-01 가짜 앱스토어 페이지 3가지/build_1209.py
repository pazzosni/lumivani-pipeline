# -*- coding: utf-8 -*-
"""
build_1209.py — LUMIVANI 1209-01 「가짜 구글플레이·앱스토어 페이지 — 3가지」 조립 (뉴스 3팁)
포맷(오너 12/6): HOOK → NEWS → TIP 1·2·3 → CTA, 약 35초, 9:16
훅(Seedance 없이 그림 + 강한 연출, 1208-01 '자물쇠 낙하'와 다르게 '설치 버튼 박살'):
  0.00 k1 확대 + 초록 INSTALL 버튼이 폰 앞에 떠올라 1초 가까이 또렷이 보임 → 0.65 탭 '톡' → 0.72 금이 쩍쩍 → 1.00 유리처럼 산산조각 + 흰 번쩍임
  + 금화·체리가 쏟아짐 → 1.40 빨간 도장 "FAKE STORE?" → 1.70 n1(카지노 화면)로 넘어가며 천천히 확대. 훅 동안 BGM 없이 효과음만 (12/9 수정: 처음엔 0.55초에 깨져 너무 빨랐음)
뉴스: 빨간 "TODAY'S NEWS" 알약 + 출처 카드 / 팁: 노란 "TIP n" 알약 + 아이콘 팝업(icon_fx.py: ad_x·address·cleanup) / 끝: 요약 3줄 + 체크
사용법 (편 폴더에서):  python build_1209.py   → final/1209-01_final.mp4
  PREVIEW="0.5,1.0,5,12" python build_1209.py → preview 폴더에 그 시점 PNG만
"""
import os, sys, glob, math, json, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
sys.path.insert(0, HERE); import icon_fx
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
PREVIEW = os.environ.get("PREVIEW")
EP = "1209-01"
FINAL_DIR = os.path.join(HERE, "final"); os.makedirs(FINAL_DIR, exist_ok=True)
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build"); os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4"); NARR_WAV = os.path.join(WORK, "narration.wav")

W, H, FPS = 1080, 1920, 24
TOP, AREA_H = 410, 1090
SUB_TOP, SUB_BOT = TOP + AREA_H, 1670
TEAL, YELLOW, RED, GREEN = (64, 205, 190), (255, 214, 0), (232, 52, 52), (46, 190, 100)
TITLE = [("FAKE APP STORE?", False), ("36,000 TRAP PAGES", True)]
LABEL = "SECURITY ALERT"
SOURCE = "Source: CTM360 report · BleepingComputer (Dec 5)"
BGM_BELOW_DB = 12.0         # 1번 bridge-n (기본 12)
GAP, SEG_GAP, TAIL, WHIP = 0.18, 0.38, 0.7, 0.25
ICON_LEAD, ICON_SFX_GAIN = 0.35, 0.55

# (구간, 자막(*강조*), 읽는 글(None이면 자막 그대로))
LINES = [
    ("hook", "That *Install* button?", None),
    ("hook", "It might not be *a real app store.*", None),
    ("news", "A security firm found over *36,000 fake*", "A security firm found over thirty-six thousand fake"),
    ("news", "*Google Play* and *App Store* pages.", "Google Play and App Store pages."),
    ("news", "Ads with *AI-made celebrity faces* send you there.", "Ads with A.I. made celebrity faces send you there."),
    ("news", "Tap Install, and you get *a web app*", None),
    ("news", "that *spams you with casino alerts.*", None),
    ("t1", "Number one. *Never install from an ad.*", None),
    ("t1", "Open *the real store app* yourself and search there.", None),
    ("t2", "Number two. *Check the address.*", None),
    ("t2", "A store page sitting on *some random website* is fake.", None),
    ("t3", "Number three. *Already added one?*", None),
    ("t3", "Delete the icon, then *turn off its notifications*", None),
    ("t3", "in your *browser's site settings.*", None),
    ("cta", "Share this with someone who *taps every ad.*", None),
    ("cta", "Stay safe. Stay smart *with Lumivani.*", None),
]
# 그림 바뀌는 곳: 대사 번호 → (그림, 세로 중심 0~1, 확대 시작, 확대 끝[, 그 대사 시작에서 몇 초 뒤])
SHOTS = {2: ("n1", .52, 1.04, 1.10), 5: ("n2", .50, 1.00, 1.07),
         7: ("t1a", .50, 1.00, 1.06), 8: ("t1b", .50, 1.00, 1.06, 1.15),   # t1b는 아이콘 팝업이 끝날 즈음
         9: ("t2a", .48, 1.00, 1.07),
         11: ("t3a", .50, 1.00, 1.06), 13: ("t3b", .50, 1.00, 1.06),
         14: ("cta", .52, 1.00, 1.06)}
ICONS = {7: "ad_x", 9: "address", 12: "cleanup"}
ICON_AT = {7: 1.0, 9: 0.9, 12: 0.05}    # 대사 시작 몇 초 뒤에 팝업(그림을 먼저 보여 주고). TIP3은 "Delete the icon, then turn off…"에 맞춰 휴지통→종
BADGE = {"news": ("TODAY'S NEWS", RED, (255, 255, 255)), "t1": ("TIP 1", YELLOW, (0, 0, 0)),
         "t2": ("TIP 2", YELLOW, (0, 0, 0)), "t3": ("TIP 3", YELLOW, (0, 0, 0))}
SUMMARY = ["Never install from an ad", "Check the address", "Delete it + alerts off"]
# 훅 시각(초)
H_RISE, H_TAP, H_CRACK, H_SHATTER, H_STAMP, H_N1 = 0.00, 0.65, 0.72, 1.00, 1.40, 1.70   # 12/9 지적: 버튼이 1초 동안 또렷이 보이다 깨지게
BTN_W = 520
K1_PHONE = (0.355, 0.585)      # k1 원본 그림에서 폰 화면 가운데(가로·세로 비율)

def find_file(*names, dirs=None):
    dirs = dirs or [HERE, UP, os.path.join(UP, "fonts"), os.path.join(UP, "kokoro")]
    for n in names:
        for d in dirs:
            p = os.path.join(d, n)
            if os.path.exists(p): return p
    return None
FONT_B = find_file("Inter-Bold.otf"); FONT_XB = find_file("Inter-ExtraBold.otf")
def font(p, s): return ImageFont.truetype(p, int(s))
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def plain(t): return t.replace("*", "")

# ---------------- 나레이션 (af_heart + af_bella 반반, 속도 1.0) ----------------
VOICE_MIX, SPEED = {"af_heart": 0.5, "af_bella": 0.5}, 1.12   # 35초 안팎에 맞추려 1.08
def tts_all():
    import soundfile as sf
    ndir = os.path.join(WORK, "narr"); os.makedirs(ndir, exist_ok=True)
    k = None; out = {}
    for i, (_, cap, say) in enumerate(LINES):
        p = os.path.join(ndir, f"l{i}.wav")
        if not os.path.exists(p) or not PREVIEW:
            if k is None:
                from kokoro_onnx import Kokoro
                mp = find_file("kokoro-v1.0.onnx", "kokoro-v1_0.onnx")
                vp = find_file("voices-v1.0.bin", "voices-v1_0.bin")
                k = Kokoro(mp, vp)
            style = sum(k.get_voice_style(v) * w for v, w in VOICE_MIX.items())
            s, sr = k.create(say or plain(cap).replace(" —", ","), voice=style, speed=SPEED, lang="en-us")
            sf.write(p, s, sr)
        s, sr = sf.read(p, dtype="float32")
        idx = np.where(np.abs(s) > 0.01)[0]
        out[i] = (s[max(0, idx[0] - int(.03 * sr)): idx[-1] + int(.08 * sr)], sr)
    return out

def build_timeline(narr):
    lines, t = [], 0.2
    for i, (seg, cap, _) in enumerate(LINES):
        s, sr = narr[i]
        if i > 0: t += SEG_GAP if seg != LINES[i - 1][0] else GAP
        lines.append(dict(i=i, seg=seg, start=t, dur=len(s) / sr, cap=cap)); t += len(s) / sr
    total = t + TAIL
    segs = []
    for seg in dict.fromkeys(l["seg"] for l in lines):
        ls = [l for l in lines if l["seg"] == seg]
        segs.append(dict(id=seg, start=0.0 if seg == "hook" else ls[0]["start"] - 0.2))
    for j, s in enumerate(segs): s["end"] = segs[j + 1]["start"] if j + 1 < len(segs) else total
    # 훅 끝은 최소 3초(연출이 다 보이게)
    return segs, lines, total

# ---------------- 그림 ----------------
_img = {}
def src(name):
    if name not in _img:
        p = find_file(f"{EP}_{name}.jpg", f"{EP}_{name}.png")
        if not p: raise FileNotFoundError(f"{EP}_{name}.jpg 없음")
        im = Image.open(p).convert("RGB")
        _img[name] = im.resize((W * 2, round(im.height * W * 2 / im.width)), Image.LANCZOS)   # 2배로 들고 있다가 잘라 씀
    return _img[name]

def view(name, cy, z, dx=0.0, dy=0.0):
    im = src(name); S = W * 2
    cw, ch = S / z, AREA_H * 2 / z
    cxp = S / 2 + dx * 2; cyp = im.height * cy + dy * 2
    cyp = min(max(cyp, ch / 2), im.height - ch / 2)
    box = (cxp - cw / 2, cyp - ch / 2, cxp + cw / 2, cyp + ch / 2)
    return im.resize((W, AREA_H), Image.BILINEAR, box=box)

def pill(text, size, fill, fg):
    f = font(FONT_XB, size * 3); tw = f.getlength(text); bw, bh = int(tw + size * 3 * 1.3), int(size * 3 * 1.75)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=9)
    b = d.textbbox((0, 0), text, font=f); d.text(((bw - b[0] - b[2]) / 2, (bh - b[1] - b[3]) / 2), text, font=f, fill=fg + (255,))
    return im.resize((bw // 3, bh // 3), Image.LANCZOS)

def parse_marked(text):
    words, acc = [], False
    for part in text.split(" "):
        runs, run = [], ""
        for ch in part:
            if ch == "*":
                if run: runs.append((run, acc)); run = ""
                acc = not acc
            else: run += ch
        if run: runs.append((run, acc))
        if runs: words.append(runs)
    return words

CAP_SIZE, CAP_MAXW = 50, 960
def caption_img(text):
    f = font(FONT_B, CAP_SIZE); sp = f.getlength(" ")
    words = parse_marked(text); ww = lambda w: sum(f.getlength(t) for t, _ in w)
    lines, cur, cw = [], [], 0
    for w in words:
        add = ww(w) + (sp if cur else 0)
        if cur and cw + add > CAP_MAXW: lines.append((cur, cw)); cur, cw = [w], ww(w)
        else: cur.append(w); cw += add
    if cur: lines.append((cur, cw))
    if len(lines) > 2: print(f"⚠ 자막 3줄 이상: {text}")
    lh = int(CAP_SIZE * 1.3)
    im = Image.new("RGBA", (W, lh * len(lines) + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, (l, lw) in enumerate(lines):
        x = (W - lw) / 2
        for w in l:
            for t, acc in w:
                d.text((x, li * lh), t, font=f, fill=(TEAL if acc else (255, 255, 255)) + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 255))
                x += f.getlength(t)
            x += sp
    return im

def make_bars():
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    lab = pill(LABEL, 34, RED, (255, 255, 255)); fr.alpha_composite(lab, ((W - lab.width) // 2, 150))
    size = 74; f = font(FONT_XB, size)
    while max(f.getlength(t) for t, _ in TITLE) > W - 90: size -= 1; f = font(FONT_XB, size)
    y = 240
    for t, acc in TITLE:
        d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=(YELLOW if acc else (255, 255, 255)) + (255,)); y += int(size * 1.22)
    lp = find_file("LUMIVANI_background.png"); bh = H - SUB_BOT
    if lp:
        logo = Image.open(lp).convert("RGB"); lw, lh2 = logo.size
        ch = lw * bh / W; cy = lh2 * 0.517
        fr.paste(logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.LANCZOS), (0, SUB_BOT))
    return fr

def source_card():
    f = font(FONT_B, 28); tw = f.getlength(SOURCE)
    im = Image.new("RGBA", (int(tw + 44), 54), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 53), radius=14, fill=(10, 12, 14, 200))
    d.text((22, 10), SOURCE, font=f, fill=(235, 238, 242, 255)); return im

def check_img(size=52):
    return icon_fx.check_badge(size)

def summary_rows():
    f = font(FONT_B, 42); fn = font(FONT_XB, 36)
    w = int(max(f.getlength(t) for t in SUMMARY) + 170); rows = []
    for i, txt in enumerate(SUMMARY):
        im = Image.new("RGBA", (w, 82), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 81), radius=41, fill=(10, 12, 14, 210))
        d.ellipse((13, 13, 69, 69), fill=TEAL + (255,))
        n = str(i + 1); d.text((41 - fn.getlength(n) / 2, 19), n, font=fn, fill=(12, 20, 22, 255))
        d.text((90, 16), txt, font=f, fill=(255, 255, 255, 255)); rows.append(im)
    return rows

def paste_alpha(dst, im, xy, a):
    if a <= 0.003: return
    if a < 1: im = icon_fx._alpha(im, a)
    dst.alpha_composite(im, (int(round(xy[0])), int(round(xy[1]))))

def whip(arr, k, direction):
    if direction < 0: off, spd = -ease(k) ** 1.6 * W * 0.55, k
    else: off, spd = (1 - ease(k)) ** 1.6 * W * 0.55, 1 - k
    blur = int(10 + 90 * min(1, spd * 2)); n = 7
    acc = np.zeros(arr.shape, np.float32)
    for j in range(n): acc += np.roll(arr, int(off + (j / (n - 1) - 0.5) * blur), axis=1)
    return (acc / n).astype(np.uint8)

# ---------------- 훅 ----------------
_rng = np.random.default_rng(9)
def img_to_area(name, cy, z, fx, fy):
    """원본 그림의 (가로·세로 비율) 지점이 화면 영역 어디에 오는지"""
    im = src(name); S = W * 2; cw, ch = S / z, AREA_H * 2 / z
    cyp = min(max(im.height * cy, ch / 2), im.height - ch / 2)
    return ((fx * S - (S / 2 - cw / 2)) / cw * W, (fy * im.height - (cyp - ch / 2)) / ch * AREA_H)

# 버튼 조각(유리처럼): 버튼을 불규칙한 삼각형으로 나눔
def make_shards(bw, bh):
    xs = [0] + sorted(_rng.uniform(0.08, 0.92, 5) * bw) + [bw]; ys = [0, bh * float(_rng.uniform(.35, .65)), bh]
    pts = [[(x + (float(_rng.uniform(-18, 18)) if 0 < i < len(xs) - 1 else 0), y + (float(_rng.uniform(-10, 10)) if j == 1 else 0))
            for i, x in enumerate(xs)] for j, y in enumerate(ys)]
    tris = []
    for j in range(2):
        for i in range(len(xs) - 1):
            a, b_, c, d = pts[j][i], pts[j][i + 1], pts[j + 1][i], pts[j + 1][i + 1]
            tris += [(a, b_, d), (a, d, c)] if (i + j) % 2 else [(a, b_, c), (b_, d, c)]
    return tris
SHARDS = None
CRACKS = [[(0, 0)] + [(math.cos(a0) * r * (1 + float(_rng.uniform(-.15, .15))), math.sin(a0) * r * .55 + float(_rng.uniform(-14, 14)))
          for r in (60, 130, 210, 290)] for a0 in np.linspace(0, 2 * math.pi, 7, endpoint=False) + 0.3]
DEBRIS = [(float(_rng.uniform(-1, 1)), float(_rng.uniform(-1.25, -0.55)), float(_rng.uniform(0, 1)), int(_rng.integers(0, 3))) for _ in range(20)]

def shake(t, t0, amp, dur):
    if t < t0 or t > t0 + dur: return 0, 0
    u = (t - t0) / dur; a = amp * (1 - u) ** 2
    return a * math.sin(t * 97), a * math.cos(t * 71)

def hook_area(t, hook_end):
    global SHARDS
    if t < H_N1:
        z = 1.0 + 0.16 * ease(t / H_SHATTER) if t < H_SHATTER else 1.16 + 0.04 * (t - H_SHATTER)
        a = np.asarray(view("k1", .5, z)); name, zz = "k1", z
    else:
        u = (t - H_N1) / max(.1, hook_end - H_N1); zz = 1.0 + 0.08 * ease(u)
        a = np.asarray(view("n1", .52, zz)); name = "n1"
    sx, sy = shake(t, H_CRACK, 10, 0.25)
    sx2, sy2 = shake(t, H_SHATTER, 40, 0.45); sx += sx2; sy += sy2
    sx3, sy3 = shake(t, H_STAMP, 18, 0.25); sx += sx3; sy += sy3
    if sx or sy: a = np.roll(np.roll(a, int(sy), axis=0), int(sx), axis=1)
    area = Image.fromarray(a).convert("RGBA")
    px, py = img_to_area("k1", .5, min(zz, 1.18) if t < H_N1 else 1.18, *K1_PHONE)
    btn = icon_fx.install_button(BTN_W); bx, by = px - btn.width / 2, py - btn.height / 2 - 20
    if t < H_SHATTER:                                                   # 버튼: 떠오름 → 탭(눌림) → 금
        rise = icon_fx._pop(t / 0.22); press = 1 - 0.08 * math.exp(-((t - H_TAP) / 0.04) ** 2) if t > H_TAP - .1 else 1
        b2 = btn.copy()
        if t >= H_CRACK:
            d = ImageDraw.Draw(b2); k = ease((t - H_CRACK) / 0.24)
            cx0, cy0 = b2.width * .62, b2.height * .45
            for ln in CRACKS:
                n = max(2, int(1 + k * (len(ln) - 1) + .999))
                seg = [(cx0 + x, cy0 + y) for x, y in ln[:n]]
                d.line(seg, fill=(255, 255, 255, 235), width=5); d.line(seg, fill=(20, 60, 35, 255), width=2)
        sc = (0.3 + 0.7 * rise) * press
        b3 = b2.resize((max(2, int(b2.width * sc)), max(2, int(b2.height * sc))), Image.LANCZOS)
        paste_alpha(area, b3, (px - b3.width / 2 + sx * .3, by + (btn.height - b3.height) / 2), min(1, t / 0.08))
        # 탭하는 앞발 대신 '톡' 물결
        if H_TAP <= t < H_TAP + 0.25:
            k = (t - H_TAP) / 0.25; d = ImageDraw.Draw(area); r = 20 + 90 * k
            tx, ty = px + BTN_W * .12, py - 20
            d.ellipse((tx - r, ty - r * .6, tx + r, ty + r * .6), outline=(255, 255, 255, int(220 * (1 - k))), width=6)
    else:                                                               # 산산조각
        if SHARDS is None:
            SHARDS = []
            for tri in make_shards(btn.width, btn.height):
                m = Image.new("L", btn.size, 0); ImageDraw.Draw(m).polygon(tri, fill=255)
                piece = Image.new("RGBA", btn.size, (0, 0, 0, 0)); piece.paste(btn, (0, 0), m)
                bb = m.getbbox(); piece = piece.crop(bb)
                ccx, ccy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
                vx = (ccx - btn.width * .62) * 6 + float(_rng.uniform(-200, 200)); vy = (ccy - btn.height * .5) * 8 - float(_rng.uniform(300, 700))
                SHARDS.append((piece, bb[0], bb[1], vx, vy, float(_rng.uniform(-720, 720))))
        u = t - H_SHATTER
        for piece, ox, oy, vx, vy, vr in SHARDS:
            x = bx + ox + vx * u; y = by + oy + vy * u + 2600 * u * u
            p2 = piece.rotate(vr * u, resample=Image.BICUBIC, expand=True)
            paste_alpha(area, p2, (x - (p2.width - piece.width) / 2, y - (p2.height - piece.height) / 2), 1 - ease((u - 0.35) / 0.3))
        for (dx, dvy, dl, kind) in DEBRIS:                               # 금화·체리가 튀어나옴
            uu = u - dl * 0.25
            if uu <= 0: continue
            x = px + dx * 520 * uu; y = py + dvy * 1500 * uu + 2300 * uu * uu
            im_ = icon_fx.cherry(92) if kind == 2 else icon_fx.coin(84)
            im_ = im_.rotate(dx * 400 * uu, resample=Image.BICUBIC, expand=True)
            paste_alpha(area, im_, (x - im_.width / 2, y - im_.height / 2), 1 - ease((t - (H_N1 + 0.25)) / 0.3))
    if H_SHATTER <= t < H_SHATTER + 0.14:                               # 흰 번쩍임
        fl = 1 - (t - H_SHATTER) / 0.14
        area.alpha_composite(Image.new("RGBA", area.size, (255, 255, 255, int(225 * fl))))
    if H_STAMP <= t < hook_end:                                         # 빨간 도장
        u = (t - H_STAMP) / 0.12
        st = icon_fx.stamp("FAKE STORE?", 92)
        sc = 1.9 - 0.9 * ease(u) if u < 1 else 1.0
        st2 = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS)
        al = min(1, u * 1.5) * (1 - ease((t - (hook_end - 0.2)) / 0.2))
        paste_alpha(area, st2, ((W - st2.width) / 2, AREA_H * .17 - st2.height / 2 + 20), al)
    return area

# ---------------- 렌더 ----------------
def main():
    narr = tts_all()
    segs, lines, total = build_timeline(narr)
    hook_end = next(s for s in segs if s["id"] == "hook")["end"]
    print(f"total {total:.2f}s  (hook ~{hook_end:.2f})")
    for l in lines: print(f"  {l['seg']:<4} {l['start']:6.2f}+{l['dur']:.2f}  {plain(l['cap'])}")
    shots = []   # (시작, 그림, cy, z0, z1)
    for i, sh in sorted(SHOTS.items()):
        st = lines[i]["start"] - (0.2 if lines[i]["seg"] != lines[i - 1]["seg"] else 0.12) + (sh[4] if len(sh) > 4 else 0)
        shots.append([st] + list(sh[:4]))
    for j, s in enumerate(shots): s.append(shots[j + 1][0] if j + 1 < len(shots) else total)
    bars = make_bars(); caps = {l["cap"]: caption_img(l["cap"]) for l in lines}
    badges = {k: pill(*v[:1], 44, v[1], v[2]) for k, v in BADGE.items()}
    srcc = source_card(); srows = summary_rows(); chk = check_img()
    sum_start = next(s for s in segs if s["id"] == "cta")["start"] + 0.3
    for name in ("k1", "n1") + tuple(s[1] for s in shots): src(name)

    def render(t):
        si = next((i for i, s in enumerate(segs) if s["start"] <= t < s["end"]), len(segs) - 1)
        seg = segs[si]
        if seg["id"] == "hook":
            area = hook_area(t, hook_end)
        else:
            sh = next(s for s in reversed(shots) if s[0] <= t + 1e-6)
            u = (t - sh[0]) / max(.1, sh[5] - sh[0])
            punch = 0.04 * math.exp(-(t - sh[0]) * 10)                      # 그림 바뀔 때 살짝 '툭'
            arr = np.asarray(view(sh[1], sh[2], sh[3] + (sh[4] - sh[3]) * ease(u) + punch))
            hw = WHIP / 2
            if si + 1 < len(segs) and t > seg["end"] - hw: arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if t < seg["start"] + hw: arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            for l in lines:
                if l["i"] in ICONS: area = icon_fx.popup(area, ICONS[l["i"]], t - (l["start"] + ICON_AT[l["i"]]))
            if seg["id"] in badges:
                bi = badges[seg["id"]]
                a = ease((t - (seg["start"] + 0.12)) / 0.22) * (1 - ease((t - (seg["end"] - 0.3)) / 0.2))
                sc = 0.7 + 0.3 * icon_fx._pop((t - (seg["start"] + 0.12)) / 0.35)
                b2 = bi.resize((max(2, int(bi.width * sc)), max(2, int(bi.height * sc))), Image.LANCZOS)
                paste_alpha(area, b2, ((W - b2.width) / 2, 30 + (bi.height - b2.height) / 2), a)
            if seg["id"] == "news":
                a = ease((t - (seg["start"] + 0.4)) / 0.3) * (1 - ease((t - (seg["end"] - 0.3)) / 0.2))
                paste_alpha(area, srcc, ((W - srcc.width) / 2, AREA_H - srcc.height - 26), a)
            if seg["id"] == "cta" and t >= sum_start - 0.1:
                for i, row in enumerate(srows):
                    on = ease((t - (sum_start + i * 0.45)) / 0.3)
                    if on <= 0: continue
                    y = 40 + i * 100; rx = 36
                    paste_alpha(area, row, (rx + (1 - on) * 40, y), on)
                    ck = ease((t - (sum_start + i * 0.45 + 0.3)) / 0.25)
                    if ck > 0:
                        sc_ = 0.6 + 0.4 * min(1, ck * 1.15) + 0.08 * math.sin(min(1, ck) * math.pi)
                        cs = chk.resize((max(2, int(52 * sc_)),) * 2, Image.LANCZOS)
                        paste_alpha(area, cs, (rx + row.width + 40 - cs.width / 2, y + 41 - cs.height / 2), ck)
        frame = bars.copy(); frame.paste(area.convert("RGB"), (0, TOP))
        for j, l in enumerate(lines):
            st = l["start"] - 0.08
            en = lines[j + 1]["start"] - 0.08 if j + 1 < len(lines) else total + 1
            if st <= t < en:
                a = ease((t - st) / 0.1) * (1 - ease((t - (en - 0.1)) / 0.1))
                ci = caps[l["cap"]]
                paste_alpha(frame, ci, (0, SUB_TOP + (SUB_BOT - SUB_TOP - ci.height) / 2 + 4), a)
        return frame.convert("RGB")

    if PREVIEW:
        pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
        for ts in sorted(float(x) for x in PREVIEW.split(",")): render(ts).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
        print("preview saved"); return
    nf = int(math.ceil(total * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-b:v", "10M", "-maxrate", "14M",
                           "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", RAW], stdin=subprocess.PIPE)
    t0_ = time.time()
    for fi in range(nf):
        ff.stdin.write(render(fi / FPS).tobytes())
        if fi % 96 == 0 or fi == nf - 1:
            el = time.time() - t0_; print(f"  렌더 {fi + 1}/{nf} — 남은 약 {el / (fi + 1) * (nf - fi - 1) / 60:.1f}분", flush=True)
    ff.stdin.close(); ff.wait()

    # ---------------- 소리 ----------------
    import soundfile as sf
    sr = 24000; rs = np.random.default_rng(7)
    track = np.zeros(int((total + 0.5) * sr), np.float32); speech = []
    for l in lines:
        s, _ = narr[l["i"]]; i0 = int(l["start"] * sr); track[i0:i0 + len(s)] += s; speech.append(s)
    pk = np.max(np.abs(track)); track *= 0.89 / pk
    def add(t0, s): i = int(t0 * sr); s = s[:len(track) - i]; track[i:i + len(s)] += s.astype(np.float32)
    tt = lambda d: np.arange(int(d * sr)) / sr
    x = tt(.25); add(0.0, rs.standard_normal(len(x)) * np.sin(np.pi * x / x[-1]) ** 2 * .06)                                    # 버튼 떠오르는 '슉'
    x = tt(.12); add(H_TAP, np.sin(2 * np.pi * 900 * x) * np.exp(-x * 60) * .22 + rs.standard_normal(len(x)) * np.exp(-x * 300) * .2)  # 탭 '톡'
    for tc in (H_CRACK, H_CRACK + 0.1, H_CRACK + 0.17):                                                                         # 금 가는 '쩍'
        x = tt(.08); add(tc, rs.standard_normal(len(x)) * np.exp(-x * 90) * .32 + np.sin(2 * np.pi * 3100 * x) * np.exp(-x * 70) * .08)
    x = tt(.7)                                                                                                                   # 유리 박살
    crash = rs.standard_normal(len(x)) * np.exp(-x * 9) * .45
    crash = np.convolve(crash, [1, -0.9], mode="same")                                                                           # 높은 소리 쪽으로
    add(H_SHATTER, crash + np.sin(2 * np.pi * (90 * x - 30 * x ** 2)) * np.exp(-x * 7) * .5)
    for j in range(14):                                                                                                          # 유리 조각 '찰랑'
        f = float(rs.uniform(2500, 6000)); x = tt(.2); add(H_SHATTER + 0.03 + j * 0.035, np.sin(2 * np.pi * f * x) * np.exp(-x * 30) * .05)
    for j in range(10):                                                                                                          # 동전 '짤랑'
        f = float(rs.uniform(1700, 2600)); x = tt(.25)
        add(H_SHATTER + 0.12 + j * 0.06, (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 2.7 * x)) * np.exp(-x * 22) * .06)
    x = tt(.3); add(H_STAMP, np.sin(2 * np.pi * (140 * x - 60 * x ** 2)) * np.exp(-x * 16) * .45 + rs.standard_normal(len(x)) * np.exp(-x * 120) * .15)  # 도장 '탁'
    for l in lines:
        if l["i"] in ICONS: add(l["start"] + ICON_AT[l["i"]], icon_fx.sfx(sr, ICONS[l["i"]]) * ICON_SFX_GAIN)
    track = np.clip(track, -0.97, 0.97); sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk); ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or [None])[0]
    probe = os.path.join(WORK, "bgm_probe.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), probe], check=True)
    b, _ = sf.read(probe); gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
    # 훅 1.25초 동안은 BGM을 넣지 않고(효과음이 잘 들리게) n1 장면부터 들어옴
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV, "-i", bgm, "-filter_complex",
                    f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total - H_N1:.3f},asetpts=PTS-STARTPTS,volume={gain:.2f}dB,"
                    f"afade=t=in:st=0:d=0.4,afade=t=out:st={total - H_N1 - 1.5:.3f}:d=1.5,adelay={int(H_N1 * 1000)}|{int(H_N1 * 1000)}[b];"
                    f"[n][b]amix=inputs=2:normalize=0:duration=first,atrim=0:{total:.3f}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB")
    json.dump({"total": total, "segs": segs, "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()
