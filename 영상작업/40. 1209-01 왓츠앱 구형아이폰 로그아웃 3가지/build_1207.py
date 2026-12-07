# -*- coding: utf-8 -*-
"""
build_1207.py — LUMIVANI 1209-01 「WhatsApp, 구형 iOS 아이폰 로그아웃 — 3가지」 조립 (뉴스 3팁 첫 편)
포맷(오너 12/6): HOOK → NEWS → TIP 1·2·3 → CTA, 약 35초, 9:16
훅(12/7 결정: Seedance 없이 그림 + 강한 연출):
  0.00 k1 빠른 확대 + '띵' → 0.25 화면 찢김·색 갈라짐·흔들림(지지직) → n1(빨간 벌레)
  0.90 강철 자물쇠가 위에서 떨어져 1.20 '쾅'(크게 흔들림·흰 번쩍임·먼지) → 1.30 빨간 도장 "LOCKED OUT?" → 1.60 n2로 넘어가며 천천히 확대
뉴스 구간: 빨간 "TODAY'S NEWS" 알약 + 아래 출처 카드 / 팁: 노란 "TIP n" 알약 + 아이콘 팝업(icon_fx.py) / 끝: 요약 3줄 + 체크
사용법 (편 폴더에서, Git Bash):  python build_1207.py   → final/1209-01_final.mp4
  PREVIEW="0.5,1.25,5,12" python build_1207.py → preview 폴더에 그 시점 PNG만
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
TITLE = [("WHATSAPP LOCKOUT?", False), ("OLD iPHONE = AT RISK", True)]
LABEL = "SECURITY ALERT"
SOURCE = "Source: WhatsApp (Nov 30) · BleepingComputer (Dec 2)"
BGM_BELOW_DB = 12.0         # 5번 summers-here (기본 12)
GAP, SEG_GAP, TAIL, WHIP = 0.18, 0.38, 0.7, 0.25
ICON_LEAD, ICON_SFX_GAIN = 0.35, 0.55

# (구간, 자막(*강조*), 읽는 글(None이면 자막 그대로))
LINES = [
    ("hook", "WhatsApp could *lock you out* —", "WhatsApp could lock you out,"),
    ("hook", "if your iPhone is *out of date.*", None),
    ("news", "WhatsApp warns older iOS versions *have a flaw*", "WhatsApp warns that older versions of iOS have a flaw"),
    ("news", "that lets *malware in* just by visiting *a bad website.*", None),
    ("news", "It's *not a WhatsApp bug.*", None),
    ("news", "But soon, vulnerable iPhones *must update*", None),
    ("news", "to keep *using the app.*", None),
    ("t1", "Number one. *Open Settings.*", None),
    ("t1", "Tap *General,* then *Software Update.*", None),
    ("t1", "Install *the latest version.*", None),
    ("t2", "Number two. Turn on *Automatic Updates,*", None),
    ("t2", "so you *never fall behind.*", None),
    ("t3", "Number three. Check *your parents' iPhones* too.", None),
    ("t3", "WhatsApp's own chief asked people to *help family update.*", None),
    ("cta", "*Don't wait* for the lockout.", None),
    ("cta", "Share this with someone who *never updates.*", None),
    ("cta", "Stay safe. Stay smart *with Lumivani.*", None),
]
# 그림 바뀌는 곳: 대사 번호 → (그림, 세로 중심 0~1, 확대 시작, 확대 끝)
SHOTS = {2: ("n1", .50, 1.00, 1.07), 4: ("k1", .50, 1.04, 1.10), 5: ("n2", .50, 1.00, 1.06),
         7: ("t1a", .48, 1.00, 1.06), 9: ("t1b", .52, 1.00, 1.06),
         10: ("t2a", .50, 1.00, 1.07),
         12: ("t3a", .50, 1.00, 1.06), 13: ("t3b", .50, 1.00, 1.06, 1.2),   # t3b는 13번 대사 1.2초 뒤(아이콘 팝업 뒤에 t3a가 보이게)
         14: ("cta", .52, 1.00, 1.06)}
ICONS = {7: "update", 10: "toggle", 12: "family"}
BADGE = {"news": ("TODAY'S NEWS", RED, (255, 255, 255)), "t1": ("TIP 1", YELLOW, (0, 0, 0)),
         "t2": ("TIP 2", YELLOW, (0, 0, 0)), "t3": ("TIP 3", YELLOW, (0, 0, 0))}
SUMMARY = ["Update iOS today", "Turn on Auto Updates", "Help your parents"]
# 훅 시각(초)
H_GLITCH0, H_GLITCH1, H_DROP0, H_SLAM, H_STAMP, H_N2 = 0.25, 0.90, 0.90, 1.20, 1.30, 1.60
LOCK_X, LOCK_Y = 1080 * 0.40, 1090 * 0.60     # n1에서 폰이 있는 곳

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
_rng = np.random.default_rng(12)
GL_ROWS = [(int(_rng.integers(0, AREA_H - 60)), int(_rng.integers(14, 90)), int(_rng.integers(-140, 140))) for _ in range(40)]
DUST = [(float(_rng.uniform(-1, 1)), float(_rng.uniform(.4, 1.0)), float(_rng.uniform(3, 9))) for _ in range(26)]

def shake(t, t0, amp, dur):
    if t < t0 or t > t0 + dur: return 0, 0
    u = (t - t0) / dur; a = amp * (1 - u) ** 2
    return a * math.sin(t * 97), a * math.cos(t * 71)

def glitch(arr_a, arr_b, t):
    u = (t - H_GLITCH0) / (H_GLITCH1 - H_GLITCH0)
    base = arr_b if (u > 0.55 or int(t * 30) % 3 == 0 and u > 0.2) else arr_a
    out = base.copy()
    fi = int(t * 24)
    for j, (y, h, dx) in enumerate(GL_ROWS):
        if (j + fi) % 3: continue
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    sh = 10 + int(16 * math.sin(u * math.pi))
    out[..., 0] = np.roll(out[..., 0], sh, axis=1); out[..., 2] = np.roll(out[..., 2], -sh, axis=1)
    if fi % 4 == 0:   # 빨간 경고 띠
        out = (out.astype(np.float32) * 0.75 + np.array([255, 30, 30], np.float32) * 0.25).astype(np.uint8)
    return out

def hook_area(t, hook_end):
    if t < H_GLITCH0:
        z = 1.0 + 0.14 * ease(t / H_GLITCH0)
        a = np.asarray(view("k1", .5, z))
    elif t < H_GLITCH1:
        a = glitch(np.asarray(view("k1", .5, 1.14)), np.asarray(view("n1", .5, 1.05)), t)
    elif t < H_N2:
        a = np.asarray(view("n1", .5, 1.05 + 0.03 * (t - H_GLITCH1)))
    else:
        u = (t - H_N2) / max(.1, hook_end - H_N2)
        a = np.asarray(view("n2", .5, 1.0 + 0.08 * ease(u)))
    sx, sy = shake(t, H_GLITCH0, 22, H_GLITCH1 - H_GLITCH0)
    sx2, sy2 = shake(t, H_SLAM, 46, 0.45); sx += sx2; sy += sy2
    if sx or sy: a = np.roll(np.roll(a, int(sy), axis=0), int(sx), axis=1)
    area = Image.fromarray(a).convert("RGBA")
    # 자물쇠 낙하 → 쾅 (N2 넘어가며 위로 사라짐)
    lk = icon_fx.padlock(330)
    if H_DROP0 <= t < H_N2 + 0.25:
        if t < H_SLAM: u = (t - H_DROP0) / (H_SLAM - H_DROP0); y = -lk.height + (LOCK_Y - lk.height / 2 + lk.height) * u ** 2
        else:
            y = LOCK_Y - lk.height / 2 - 26 * math.exp(-(t - H_SLAM) * 18) * abs(math.sin((t - H_SLAM) * 40))
        al = 1 - ease((t - H_N2) / 0.25)
        sq = 1.0 if t < H_SLAM else 1 + 0.08 * math.exp(-(t - H_SLAM) * 25)
        l2 = lk.resize((int(lk.width * sq), int(lk.height / sq)), Image.LANCZOS)
        paste_alpha(area, l2, (LOCK_X - l2.width / 2 + sx * .3, y + (lk.height - l2.height)), al)
        if t >= H_SLAM:                                         # 먼지
            k = (t - H_SLAM) / 0.5
            if k < 1:
                d = ImageDraw.Draw(area)
                for (dx, sp, r) in DUST:
                    px = LOCK_X + dx * 300 * (0.25 + k * sp); py = LOCK_Y + lk.height / 2 + 12 - 160 * k * sp * (1 - k)
                    d.ellipse((px - r, py - r, px + r, py + r), fill=(205, 190, 170, int(150 * (1 - k))))
    # 흰 번쩍임
    if H_SLAM <= t < H_SLAM + 0.16:
        fl = 1 - (t - H_SLAM) / 0.16
        area.alpha_composite(Image.new("RGBA", area.size, (255, 255, 255, int(235 * fl))))
    # 빨간 도장
    if H_STAMP <= t < hook_end:
        u = (t - H_STAMP) / 0.12
        st = icon_fx.stamp("LOCKED OUT?", 92)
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
    for name in ("k1", "n1", "n2") + tuple(s[1] for s in shots): src(name)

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
                if l["i"] in ICONS: area = icon_fx.popup(area, ICONS[l["i"]], t - (l["start"] + ICON_LEAD))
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
    x = tt(.45); add(0.02, (np.sin(2 * np.pi * 1760 * x) * np.exp(-x * 9) * .16 + np.sin(2 * np.pi * 2640 * x) * np.exp(-x * 12) * .08))  # 메시지 '띵'
    gd = H_GLITCH1 - H_GLITCH0; x = tt(gd)                                                                                      # 지지직 + 경고음
    gate = (np.sin(2 * np.pi * 23 * x) > -0.2) * (np.sin(2 * np.pi * 7.5 * x + 1) > -0.6)
    g = (rs.standard_normal(len(x)) * .5 + np.sign(np.sin(2 * np.pi * 58 * x)) * .35) * gate * np.minimum(1, (gd - x) / .05)
    add(H_GLITCH0, g / np.max(np.abs(g)) * .3)
    add(H_GLITCH0, np.sign(np.sin(2 * np.pi * 880 * x)) * (np.sin(2 * np.pi * 4 * x) > 0) * .07)
    x = tt(H_SLAM - H_DROP0); add(H_DROP0, rs.standard_normal(len(x)) * (x / x[-1]) ** 2 * .14)                                 # 떨어지는 바람 소리
    x = tt(.9)                                                                                                                  # 쾅(낮은 울림 + 쇠 소리)
    boom = np.sin(2 * np.pi * (70 * x - 20 * x ** 2)) * np.exp(-x * 5) * .7 + rs.standard_normal(len(x)) * np.exp(-x * 40) * .35
    clank = (np.sin(2 * np.pi * 523 * x) + .6 * np.sin(2 * np.pi * 1307 * x) + .4 * np.sin(2 * np.pi * 2211 * x)) * np.exp(-x * 7) * .12
    add(H_SLAM, boom + clank)
    x = tt(.3); add(H_STAMP, np.sin(2 * np.pi * (140 * x - 60 * x ** 2)) * np.exp(-x * 16) * .45 + rs.standard_normal(len(x)) * np.exp(-x * 120) * .15)  # 도장 '탁'
    for l in lines:
        if l["i"] in ICONS: add(l["start"] + ICON_LEAD, icon_fx.sfx(sr, ICONS[l["i"]]) * ICON_SFX_GAIN)
    track = np.clip(track, -0.97, 0.97); sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk); ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or [None])[0]
    probe = os.path.join(WORK, "bgm_probe.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), probe], check=True)
    b, _ = sf.read(probe); gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
    # 훅 1.6초 동안은 BGM을 넣지 않고(효과음이 잘 들리게) 1.6초부터 들어옴
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV, "-i", bgm, "-filter_complex",
                    f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total - H_N2:.3f},asetpts=PTS-STARTPTS,volume={gain:.2f}dB,"
                    f"afade=t=in:st=0:d=0.4,afade=t=out:st={total - H_N2 - 1.5:.3f}:d=1.5,adelay={int(H_N2 * 1000)}|{int(H_N2 * 1000)}[b];"
                    f"[n][b]amix=inputs=2:normalize=0:duration=first,atrim=0:{total:.3f}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB")
    json.dump({"total": total, "segs": segs, "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()
