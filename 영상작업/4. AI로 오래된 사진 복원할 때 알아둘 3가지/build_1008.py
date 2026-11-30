# -*- coding: utf-8 -*-
"""
build_1008.py — LUMIVANI 숏폼 1008-01 「AI로 오래된 사진 복원할 때 알아둘 3가지」 조립 스크립트
(build_1007.py 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: '주의사항(팁)형 + 비포/애프터'
  - 사진 한 장(같은 위치의 4장: base 손상 / restore 복원 / color 컬러 / color_alt 차 색만 다름)을 고정
  - 훅: 손상된 흑백 → 컬러 복원본(결과 먼저, 0~2초)
  - STEP1: 자동차로 확대 이동하며 저해상도 스캔(픽셀 뭉개짐, LOW-RES) → 600 DPI 선명한 원본으로 전환
  - STEP2: 원본은 작은 'ORIGINAL' 카드(자물쇠)로 남기고, 큰 화면 'COPY'에서 손상 제거본으로 디졸브
  - STEP3: 컬러본 자동차 확대(AI GUESS #1 파랑) → 디졸브로 AI GUESS #2 빨강 — 'AI 색은 추정'
  - 전환은 카메라가 움직이는 중에 디졸브 (정지 화면에서 갑자기 바뀌지 않음)
  - 요약 카드 체크리스트 → 엔딩(손상본 → 컬러본) → 저장 유도
레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
  — 그래픽 수치는 720 기준으로 적고 P()로 환산, 이미지 좌표는 1024 기준으로 적고 K로 환산
오디오: 나레이션(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python3 build_1008.py  (같은 폴더에 1008-01_base/restore/color/color_alt.png, *bgm.mp3, LUMIVANI_background.png,
        Inter-Bold.otf·Inter-ExtraBold.otf(윈도우), kokoro-v1.0.onnx·voices-v1.0.bin 또는 TTS=edge)
미리보기: PREVIEW="1.0,6.3" python3 build_1008.py → preview 폴더에 그 시점 프레임만 저장
"""
import os, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1008-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)    # 영상 영역 y=450~1608
AREA_W = W
FPS = 30
TITLE = "RESTORE OLD PHOTOS WITH AI"
ACCENT = (64, 205, 190)         # 루미바니 로고 청록 계열
def _find_font(name):
    for d in [HERE, "/usr/share/fonts/opentype/inter", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 스크립트와 같은 폴더에 두세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
TTS = os.environ.get("TTS", "kokoro")
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65
BGM_BELOW_DB = 12.0
BGM_START = 0.0   # 2026-10-12 새 BGM(Driving Ambition)은 0초부터

# ---------------- 이미지 로드 + Gemini 표시 제거 ----------------
def _inpaint_small_mark(a):
    """배경(어두운 회색) 위 작은 ✦ — 우측 하단 창에서 밝은 작은 덩어리를 찾아 주변 색으로 메움."""
    import cv2
    n = a.shape[0]
    x0, y0, x1, y1 = int(n * 0.90), int(n * 0.90), n, n
    win = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(win, (0, 0), 12)
    m = ((win - bg) > 10).astype(np.uint8)
    cnt, lab, stats, cents = cv2.connectedComponentsWithStats(m)
    best = None
    q = n / 1024
    for i in range(1, cnt):
        x, y, w, h, area = stats[i]
        if 12 * q <= w <= 70 * q and 12 * q <= h <= 70 * q and 0.6 < w / h < 1.6:
            if best is None or area > stats[best][4]: best = i
    if best is None: return a
    x, y, w, h, _ = stats[best]
    cx, cy = x0 + x + w // 2, y0 + y + h // 2
    r = int(max(w, h) * 0.62 + 6 * q)
    mask = np.zeros(a.shape[:2], np.uint8)
    cv2.circle(mask, (cx, cy), r, 255, -1)
    out = cv2.inpaint(a, mask, int(9 * q), cv2.INPAINT_TELEA)
    blur = cv2.GaussianBlur(out, (0, 0), 2.0)
    soft = cv2.GaussianBlur(mask, (0, 0), 3.0).astype(np.float32)[..., None] / 255
    return (out * (1 - soft) + blur * soft).astype(np.uint8)

def _patch_corner(a, ref):
    """사진 모서리에 굳은 큰 ✦ — 위치가 같은 깨끗한 이미지(ref)의 모서리로 덮음(차이 나는 곳만, 경계는 부드럽게)."""
    import cv2
    n = a.shape[0]; q = n / 1024
    x0, y0, x1, y1 = int(885 * q), int(885 * q), int(965 * q), int(965 * q)
    d = np.abs(a[y0:y1, x0:x1].astype(np.int16) - ref[y0:y1, x0:x1].astype(np.int16)).max(2)
    m = (d > 18).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((int(9 * q), int(9 * q)), np.uint8))
    mask = np.zeros(a.shape[:2], np.uint8); mask[y0:y1, x0:x1] = m
    soft = cv2.GaussianBlur(mask, (0, 0), 2.5 * q).astype(np.float32)[..., None] / 255
    return (a * (1 - soft) + ref * soft).astype(np.uint8)

def load_images():
    raw = {k: np.asarray(Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB")).copy()
           for k in ["base", "restore", "color", "color_alt"]}
    clean = {k: _inpaint_small_mark(v) for k, v in raw.items()}
    for k in ("color", "color_alt"):
        clean[k] = _patch_corner(clean[k], clean["restore"])
    return {k: Image.fromarray(v) for k, v in clean.items()}

IMG = load_images()
SRC = IMG["base"].size[0]
K = SRC / 1024
def KR(t): return tuple(v * K for v in t)
# 저해상도 스캔 흉내: 원본을 220px로 줄인 뒤 확대할 때 NEAREST(픽셀 블록이 보이게)
LOWRES = IMG["base"].resize((220, 220), Image.Resampling.BOX)

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("Restoring old photos with AI?", "Restoring old photos with *AI*?"),
              ("Know these 3 things first.", "Know these *3 things* first.")],
    "s1":    [("Step one. Scan it at 600 dpi or higher.", "Scan at *600 DPI* or higher."),
              ("Small details stay sharp when you zoom in.", "Small details stay *sharp* when you zoom in.")],
    "s2":    [("Step two. Keep the original scan.", "Keep the *original* scan."),
              ("Restore a copy, not the original.", "Restore a *copy*, not the original.")],
    "s3":    [("Step three. AI colors are only a best guess.", "AI colors are only a *best guess*."),
              ("Check them with family before you share.", "*Check* them with family before you share.")],
    "sum":   [("Scan high.", None), ("Keep the original.", None), ("Check the colors.", None)],
    "end":   [("Keep these 3 in mind, and your restored photos stay true to the past.",
               "Keep these *3* in mind, and your restored photos stay *true to the past*.")],
    "cta":   [("Save this for later.", "*Save this* for later.")],
}
ORDER = ["hook", "s1", "s2", "s3", "sum", "end", "cta"]
SEG_LEAD = {"hook": 0.0, "s1": 0.15, "s2": 0.15, "s3": 0.15, "sum": 0.45, "end": 0.4, "cta": 0.0}
SEG_PAUSE = {"sum": 0.4}
TAIL = 1.6

def _edge_say(txt, path_wav):
    import asyncio, edge_tts
    mp3 = path_wav[:-4] + ".mp3"
    async def go(): await edge_tts.Communicate(txt, EDGE_VOICE).save(mp3)
    asyncio.run(go())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", path_wav], check=True)

def tts_all():
    import soundfile as sf
    if TTS == "kokoro":
        from kokoro_onnx import Kokoro
        kdir = os.environ.get("KOKORO_DIR", HERE)
        if not os.path.exists(os.path.join(kdir, "kokoro-v1.0.onnx")):
            kdir = os.path.join(HERE, "..", "kokoro")
        k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    clips = {}
    os.makedirs(os.path.join(HERE, "narr"), exist_ok=True)
    for seg in ORDER:
        for i, (txt, _) in enumerate(SCRIPT[seg]):
            if TTS == "kokoro":
                s, sr = k.create(txt, voice=VOICE, speed=1.0, lang="en-us")
            else:
                tmpw = os.path.join(HERE, "narr", f"_{seg}_{i}.wav")
                _edge_say(txt, tmpw)
                s, sr = sf.read(tmpw, dtype="float32")
            s = np.asarray(s, dtype=np.float32)
            idx = np.where(np.abs(s) > 0.01)[0]
            s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            sf.write(os.path.join(HERE, "narr", f"{seg}_{i}.wav"), s, sr)
            clips[(seg, i)] = (s, sr)
    return clips

def load_clips():
    """PREVIEW 반복용: narr 폴더에 이미 만든 wav가 있으면 재사용."""
    import soundfile as sf
    clips = {}
    for seg in ORDER:
        for i in range(len(SCRIPT[seg])):
            p = os.path.join(HERE, "narr", f"{seg}_{i}.wav")
            if not os.path.exists(p): return None
            s, sr = sf.read(p, dtype="float32"); clips[(seg, i)] = (s, sr)
    return clips

# ---------------- 타임라인 ----------------
def build_timeline(clips):
    t = LEAD
    segs, lines = {}, []
    for seg in ORDER:
        t += SEG_LEAD[seg]
        seg_start = 0.0 if seg == "hook" else t - SEG_LEAD[seg]
        L = []
        for i, (txt, cap) in enumerate(SCRIPT[seg]):
            s, sr = clips[(seg, i)]
            d = len(s) / sr
            L.append({"seg": seg, "i": i, "start": t, "dur": d, "cap": cap, "txt": txt})
            t += d + SEG_PAUSE.get(seg, PAUSE)
        segs[seg] = {"start": seg_start, "lines": L}
        lines += L
    total = lines[-1]["start"] + lines[-1]["dur"] + TAIL
    for a, b in zip(ORDER, ORDER[1:]):
        segs[a]["end"] = segs[b]["start"]
    segs[ORDER[-1]]["end"] = total
    return segs, lines, total

# ---------------- 카메라 ----------------
ASP = AREA_W / AREA_H
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def rect_of(cam):
    cx, cy, h = cam
    w = h * ASP
    x0, y0 = cx - w / 2, cy - h / 2
    x0 = min(max(0, x0), SRC - w); y0 = min(max(0, y0), SRC - h)
    return (x0, y0, x0 + w, y0 + h)

def lerp_cam(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k))

FULL = KR((512, 516, 1024))
PUSH = KR((512, 516, 960))
CAR_HL = KR((402, 594, 888, 790))          # 자동차 하이라이트 테두리
CAR_CAM = KR((652, 712, 560))              # 자동차를 크게 보여주는 카메라
PRINT = KR((108, 114, 915, 917))           # 사진 종이 전체

def view(img_key, cam):
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=rect_of(cam))

def view_lowres(cam):
    x0, y0, x1, y1 = rect_of(cam)
    f = LOWRES.size[0] / SRC
    return LOWRES.resize((AREA_W, AREA_H), Image.Resampling.NEAREST, box=(x0 * f, y0 * f, x1 * f, y1 * f))

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

# ---------------- 그래픽 요소 ----------------
def font(path, size): return ImageFont.truetype(path, size)

def parse_marked(text):
    words, cur, run, acc = [], [], "", False
    for ch in text:
        if ch == "*":
            if run: cur.append((run, acc)); run = ""
            acc = not acc
        elif ch == " ":
            if run: cur.append((run, acc)); run = ""
            if cur: words.append(cur); cur = []
        else:
            run += ch
    if run: cur.append((run, acc))
    if cur: words.append(cur)
    return words

def word_w(wd, f): return sum(f.getlength(t) for t, _ in wd)
def line_w(ws, f): return sum(word_w(w, f) for w in ws) + f.getlength(" ") * (len(ws) - 1)

def layout_lines(text, f, maxw):
    lines, cur = [], []
    for wd in parse_marked(text):
        trial = cur + [wd]
        if cur and line_w(trial, f) > maxw:
            lines.append(cur); cur = [wd]
        else:
            cur = trial
    if cur: lines.append(cur)
    return lines

def caption_img(lines_text, size=P(42), maxw=P(620)):
    f = font(FONT_B, size)
    all_lines = []
    for t in lines_text:
        all_lines += layout_lines(t, f, maxw)
    lh = int(size * 1.28)
    padx, pady = P(26), P(16)
    tw = max(line_w(l, f) for l in all_lines)
    bw, bh = int(tw + padx * 2), lh * len(all_lines) + pady * 2
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(18), fill=(10, 12, 14, 185))
    sp = f.getlength(" ")
    for li, l in enumerate(all_lines):
        x = (bw - line_w(l, f)) / 2
        y = pady + li * lh + (lh - size) / 2 - size * 0.12
        for wd in l:
            for t, acc in wd:
                d.text((x, y), t, font=f, fill=ACCENT + (255,) if acc else (255, 255, 255, 255))
                x += f.getlength(t)
            x += sp
    return im

def badge_img(n):
    f = font(FONT_XB, P(30)); txt = f"STEP {n}"; tw = f.getlength(txt)
    f2 = font(FONT_B, P(26)); t2 = " / 3"; tw2 = f2.getlength(t2)
    bw, bh = int(tw + tw2 + P(40)), P(54)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(27), fill=ACCENT + (255,))
    d.text((P(20), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    d.text((P(20) + tw, P(13)), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def tag_img(txt, accent):
    """우측 상단 상태 표시(LOW-RES / 600 DPI / COPY / AI GUESS #n). accent=True면 청록, 아니면 어두운 회색."""
    f = font(FONT_XB, P(28))
    tw = f.getlength(txt)
    bw, bh = int(tw + P(36)), P(50)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if accent:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=ACCENT + (255,))
        d.text((P(18), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    else:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=(20, 22, 24, 215),
                            outline=(255, 255, 255, 150), width=P(2))
        d.text((P(18), P(9)), txt, font=f, fill=(255, 255, 255, 255))
    return im

def lock_icon(size, color):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = int(s * 0.12)
    d.arc((s * 0.24, s * 0.06, s * 0.76, s * 0.62), 180, 360, fill=color, width=lw)
    d.line([(s * 0.24 + lw / 2, s * 0.34), (s * 0.24 + lw / 2, s * 0.48)], fill=color, width=lw)
    d.line([(s * 0.76 - lw / 2, s * 0.34), (s * 0.76 - lw / 2, s * 0.48)], fill=color, width=lw)
    d.rounded_rectangle((s * 0.12, s * 0.44, s * 0.88, s * 0.96), radius=int(s * 0.1), fill=color)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def original_card():
    """STEP2: 원본 스캔을 잠가 둔 작은 카드 (썸네일 + 자물쇠 ORIGINAL)."""
    cw, th = P(206), P(172)
    ch = th + P(64)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=P(18), fill=(14, 16, 18, 235),
                        outline=ACCENT + (255,), width=P(3))
    thumb = IMG["base"].crop(tuple(int(v) for v in PRINT)).resize((cw - P(24), th - P(12)), Image.Resampling.LANCZOS)
    m = Image.new("L", thumb.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, thumb.size[0] - 1, thumb.size[1] - 1), P(10), fill=255)
    im.paste(thumb, (P(12), P(12)), m)
    f = font(FONT_XB, P(24)); txt = "ORIGINAL"
    li = lock_icon(P(26), ACCENT + (255,))
    total_w = li.size[0] + P(8) + f.getlength(txt)
    x = (cw - total_w) / 2; y = th + P(16)
    im.alpha_composite(li, (int(x), int(y + P(1))))
    d.text((x + li.size[0] + P(8), y), txt, font=f, fill=(255, 255, 255, 255))
    return im

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

def draw_highlight(canvas, hl, cam, alpha):
    if alpha <= 0: return
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    r = ((hl[0] - x0) * s, (hl[1] - y0) * s, (hl[2] - x0) * s, (hl[3] - y0) * s)
    SS = 1.5
    ov = Image.new("RGBA", (int(AREA_W * SS), int(AREA_H * SS)), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    R = tuple(v * SS for v in r)
    rad, w1, w2 = int(P(18) * SS), int(P(11) * SS), int(P(4.5) * SS)
    a = int(255 * alpha)
    dim = Image.new("RGBA", ov.size, (0, 0, 0, int(95 * alpha)))
    m = Image.new("L", ov.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(R, radius=rad, fill=255)
    dim.putalpha(Image.fromarray(np.minimum(np.array(dim.getchannel("A")), 255 - np.array(m)).astype(np.uint8)))
    ov.alpha_composite(dim)
    d.rounded_rectangle(R, radius=rad, outline=ACCENT + (int(a * 0.35),), width=w1)
    d.rounded_rectangle(R, radius=rad, outline=ACCENT + (a,), width=w2)
    canvas.alpha_composite(ov.resize((AREA_W, AREA_H), Image.Resampling.LANCZOS))

# ---------------- 고정 바 ----------------
def make_bars():
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(frame)
    f = font(FONT_XB, P(66))
    lines, cur = [], ""
    for w in TITLE.split(" "):
        t = (cur + " " + w).strip()
        if f.getlength(t) > P(640) and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = P(78)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l in lines:
        d.text(((W - f.getlength(l)) / 2, y), l, font=f, fill=(255, 255, 255, 255)); y += lh
    logo = Image.open(os.path.join(HERE, "LUMIVANI_background.png")).convert("RGB")
    lw, lh2 = logo.size
    bh = H - (TOP + AREA_H)
    ch = lw * bh / W
    cy = lh2 * 0.517
    crop = logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS)
    frame.paste(crop, (0, TOP + AREA_H))
    return frame

# ---------------- 요약 카드 ----------------
SUM_ROWS = ["Scan at 600 DPI or higher", "Keep the original, restore a copy", "Check AI colors before sharing"]

def cover_crop(img, r, aspect):
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    w, h = r[2] - r[0], r[3] - r[1]
    if w / h > aspect: h = w / aspect
    else: w = h * aspect
    w, h = w * 1.04, h * 1.04
    x0 = min(max(0, cx - w / 2), SRC - w); y0 = min(max(0, cy - h / 2), SRC - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))

def sum_thumbs(size):
    t1 = cover_crop(IMG["base"], CAR_HL, 4 / 3).resize(size, Image.Resampling.LANCZOS)
    t2 = cover_crop(IMG["restore"], KR((190, 330, 870, 800)), 4 / 3).resize(size, Image.Resampling.LANCZOS)
    a = cover_crop(IMG["color"], CAR_HL, 4 / 3).resize(size, Image.Resampling.LANCZOS)
    b = cover_crop(IMG["color_alt"], CAR_HL, 4 / 3).resize(size, Image.Resampling.LANCZOS)
    t3 = a.copy(); t3.paste(b.crop((size[0] // 2, 0, size[0], size[1])), (size[0] // 2, 0))
    ImageDraw.Draw(t3).line([(size[0] // 2, 0), (size[0] // 2, size[1])], fill=(255, 255, 255), width=P(3))
    return [t1, t2, t3]

def make_card():
    bg = view("color", FULL).filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "3 things to know", "before you restore"
    d.text(((AREA_W - ft.getlength(t1)) / 2, P(54)), t1, font=ft, fill=(255, 255, 255, 255))
    d.text(((AREA_W - ft.getlength(t2)) / 2, P(106)), t2, font=ft, fill=ACCENT + (255,))
    rows = []
    fr = font(FONT_B, P(32))
    for i, (txt, th) in enumerate(zip(SUM_ROWS, sum_thumbs((P(184), P(138))))):
        row = Image.new("RGBA", (P(660), P(168)), (0, 0, 0, 0))
        rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, P(660) - 1, P(168) - 1), radius=P(22), fill=(255, 255, 255, 22))
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.size[0] - 1, th.size[1] - 1), P(16), fill=255)
        row.paste(th, (P(15), P(15)), m)
        rd.ellipse((P(216), P(64), P(256), P(104)), fill=ACCENT + (255,))
        num = f"{i + 1}"; fnum = font(FONT_XB, P(30))
        rd.text((P(236) - fnum.getlength(num) / 2, P(64)), num, font=fnum, fill=(12, 20, 22, 255))
        words, lines, cur = txt.split(" "), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if fr.getlength(t) > P(290) and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
        yy = P(84 - len(lines) * 21 - 4)
        for l in lines:
            rd.text((P(272), yy), l, font=fr, fill=(255, 255, 255, 255)); yy += P(42)
        rows.append(row)
    return bg, rows

def check_img(size=P(58)):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ACCENT + (255,))
    d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)],
           fill=(12, 20, 22, 255), width=int(s * 0.11), joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)

# ---------------- 렌더 ----------------
def main():
    clips = load_clips() if os.environ.get("PREVIEW") else None
    if clips is None: clips = tts_all()
    segs, lines, total = build_timeline(clips)
    print(f"total {total:.2f}s (TTS={TTS})")
    bars = make_bars()
    card_bg, card_rows = make_card()
    chk = check_img()
    badges = {s: badge_img(n) for n, s in [(1, "s1"), (2, "s2"), (3, "s3")]}
    tags = {k: tag_img(t, a) for k, t, a in [("low", "LOW-RES", False), ("dpi", "600 DPI", True),
                                              ("copy", "COPY", True), ("g1", "AI GUESS #1", False),
                                              ("g2", "AI GUESS #2", False)]}
    ocard = original_card()
    cap_cache = {}
    MV = 1.1

    def l2(seg): return segs[seg]["lines"][1]["start"]

    def cam_at(seg, t):
        Sg = segs[seg]; t0, t1 = Sg["start"], Sg["end"]
        if seg == "hook":
            return lerp_cam(FULL, PUSH, (t - t0) / (t1 - t0))
        if seg == "s1":     # 훅 끝 → 자동차로 확대 이동 후 천천히 더 다가감('확대해도 선명')
            a = cam_at("hook", segs["hook"]["end"])
            if t < t0 + MV: return lerp_cam(a, CAR_CAM, ease((t - t0) / MV))
            return lerp_cam(CAR_CAM, (CAR_CAM[0], CAR_CAM[1], CAR_CAM[2] * 0.92), (t - t0 - MV) / max(0.01, t1 - t0 - MV))
        if seg == "s2":     # 자동차 → 사진 전체로 빠짐
            a = cam_at("s1", segs["s1"]["end"])
            if t < t0 + MV: return lerp_cam(a, FULL, ease((t - t0) / MV))
            return lerp_cam(FULL, PUSH, (t - t0 - MV) / max(0.01, t1 - t0 - MV) * 0.5)
        if seg == "s3":     # 전체 → 자동차로 다시 확대
            a = cam_at("s2", segs["s2"]["end"])
            mv = 1.3
            if t < t0 + mv: return lerp_cam(a, CAR_CAM, ease((t - t0) / mv))
            return lerp_cam(CAR_CAM, (CAR_CAM[0], CAR_CAM[1], CAR_CAM[2] * 0.95), (t - t0 - mv) / max(0.01, t1 - t0 - mv))
        if seg in ("end", "cta"):
            t0e, t1e = segs["end"]["start"], segs["cta"]["end"]
            return lerp_cam(FULL, PUSH, (t - t0e) / (t1e - t0e))
        return FULL

    def scene(seg, t):
        """세그먼트별 영상 영역(배지·태그·카드 포함, 자막 제외)."""
        Sg = segs[seg]; t0 = Sg["start"]; cam = cam_at(seg, t)
        over = []   # (이미지, xy, alpha)
        if seg == "hook":
            fr = blend(view("base", cam), view("color", cam), ease((t - 0.9) / 0.7))
        elif seg == "s1":
            # 이동 중 컬러 → 저해상도 스캔, 둘째 문장 직전 저해상도 → 600 DPI 선명
            k1 = ease((t - t0 - 0.05) / 0.85)
            low = view_lowres(cam)
            fr = blend(view("color", cam), low, k1)
            k2 = ease((t - (l2(seg) - 0.35)) / 0.6)
            if k2 > 0: fr = blend(fr, view("base", cam), k2)
            a_low = ease((t - (t0 + MV - 0.2)) / 0.25) * (1 - ease((t - (l2(seg) - 0.35)) / 0.3))
            a_dpi = ease((t - (l2(seg) - 0.1)) / 0.25) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3))
            over += [(tags["low"], "tr", a_low), (tags["dpi"], "tr", a_dpi)]
        elif seg == "s2":
            k = ease((t - (l2(seg) - 0.1)) / 0.8)
            fr = blend(view("base", cam), view("restore", cam), k)
            fade = 1 - ease((t - (Sg["end"] - 0.4)) / 0.35)
            a_card = ease((t - (t0 + MV - 0.2)) / 0.35) * fade
            over.append((ocard, "tr_card", a_card))
            a_copy = ease((t - (l2(seg) - 0.45)) / 0.25) * fade
            over.append((tags["copy"], "copy", a_copy))
        elif seg == "s3":
            fr = blend(view("restore", cam), view("color", cam), ease((t - t0 - 0.1) / 0.8))
            kalt = ease((t - (l2(seg) - 0.35)) / 0.7)
            fr = blend(fr, view("color_alt", cam), kalt)
            fr = fr.convert("RGBA")
            hl_a = ease((t - (t0 + 1.3)) / 0.35)
            draw_highlight(fr, CAR_HL, cam, hl_a)
            a1 = ease((t - (t0 + 1.2)) / 0.25) * (1 - ease((t - (l2(seg) - 0.35)) / 0.3))
            a2 = ease((t - (l2(seg) - 0.05)) / 0.25)
            over += [(tags["g1"], "tr", a1), (tags["g2"], "tr", a2)]
        else:
            fr = view("color", cam)
        fr = fr.convert("RGBA")
        for im, pos, a in over:
            if pos == "tr":
                xy = (AREA_W - P(26) - im.size[0], P(28))
            elif pos == "tr_card":
                xy = (AREA_W - P(26) - im.size[0], P(26))
            else:  # COPY: 카드 왼쪽, 배지 오른쪽 사이
                xy = (AREA_W - P(26) - ocard.size[0] - P(18) - im.size[0], P(28))
            paste_alpha(fr, im, xy, a)
        return fr

    def caption_for(t):
        out = []
        for seg in ORDER:
            Sg = segs[seg]
            if not (Sg["start"] <= t < Sg["end"]) or seg == "sum": continue
            L = Sg["lines"]
            if seg == "hook":
                shown = [l["cap"] for l in L if t >= l["start"] - 0.08]
                if shown:
                    out.append((tuple(shown), ease((t - (L[0]["start"] - 0.08)) / 0.15), "hook"))
            else:
                for j, l in enumerate(L):
                    st = l["start"] - 0.08
                    en = L[j + 1]["start"] - 0.08 if j + 1 < len(L) else Sg["end"]
                    if st <= t < en:
                        a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15) if j + 1 < len(L) else 1.0)
                        out.append(((l["cap"],), a, seg))
        return out

    def sum_frame(t):
        Sg = segs["sum"]
        k = ease((t - Sg["start"]) / 0.5)
        under = scene("s3", min(t, segs["s3"]["end"] + 0.5))
        area = Image.blend(under, card_bg, k) if k < 1 else card_bg.copy()
        for i, row in enumerate(card_rows):
            on = ease((t - (Sg["lines"][i]["start"] - 0.05)) / 0.25)
            y = P(196 + i * 186)
            paste_alpha(area, row, (P(30), y), (0.5 + 0.5 * on) * k)
            if on > 0:
                sc = 0.6 + 0.4 * min(1, on * 1.15) + (0.08 * math.sin(min(1, on) * math.pi))
                cs = chk.resize((max(2, int(P(58) * sc)), max(2, int(P(58) * sc))), Image.Resampling.LANCZOS)
                paste_alpha(area, cs, (P(30 + 660 - 40 - 10) - cs.size[0] / 2, y + P(84) - cs.size[1] / 2), on * k)
        return area

    raw = os.path.join(HERE, "video_noaudio.mp4")
    def render(t):
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        if seg in ("hook", "s1", "s2", "s3"):
            area = scene(seg, t)
        elif seg == "sum":
            area = sum_frame(t)
        else:  # end, cta: 손상본 → 컬러본
            Sg = segs["end"]; cam = cam_at("end", t)
            dk = ease((t - (Sg["lines"][0]["start"] + 0.3)) / 1.0)
            area = blend(view("base", cam), view("color", cam), dk).convert("RGBA")
            ck = ease((t - Sg["start"]) / 0.5)
            if ck < 1:
                if "card_end" not in cap_cache: cap_cache["card_end"] = sum_frame(segs["sum"]["end"] - 1e-3)
                area = Image.blend(cap_cache["card_end"], area, ck)
        for s in ("s1", "s2", "s3"):
            Sg = segs[s]
            if Sg["start"] <= t < Sg["end"] + 0.3:
                a = ease((t - Sg["start"]) / 0.3) * (1 - ease((t - Sg["end"]) / 0.3))
                paste_alpha(area, badges[s], (P(26), P(26)), a)
        for texts, a, sg in caption_for(t):
            if texts not in cap_cache: cap_cache[texts] = caption_img(list(texts))
            ci = cap_cache[texts]
            if sg == "hook":
                if "hookH" not in cap_cache:
                    cap_cache["hookH"] = caption_img([l["cap"] for l in segs["hook"]["lines"]]).size[1]
                y = AREA_H - P(40) - cap_cache["hookH"]
            else:
                y = AREA_H - P(40) - ci.size[1]
            paste_alpha(area, ci, ((AREA_W - ci.size[0]) / 2, y), a)
        frame = bars.copy()
        frame.paste(area.convert("RGB"), (0, TOP))
        return frame.convert("RGB")

    if os.environ.get("PREVIEW"):
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for ts in os.environ["PREVIEW"].split(","):
            render(float(ts)).save(os.path.join(HERE, "preview", f"t{float(ts):05.2f}.png"))
        json.dump({k: {"start": v["start"], "end": v["end"], "lines": [l["start"] for l in v["lines"]]} for k, v in segs.items()},
                  open(os.path.join(HERE, "preview", "segs.json"), "w"), indent=1)
        print("preview saved"); return
    n_frames = int(math.ceil(total * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M",
                           "-pix_fmt", "yuv420p", "-profile:v", "high", raw], stdin=subprocess.PIPE)
    for fi in range(n_frames):
        ff.stdin.write(render(fi / FPS).tobytes())
    ff.stdin.close(); ff.wait()

    # ---------------- 오디오 ----------------
    import soundfile as sf
    sr = 24000
    narr = np.zeros(int((total + 0.5) * sr), dtype=np.float32)
    speech = []
    for l in lines:
        s, _ = clips[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr)
        narr[i0:i0 + len(s)] += s
        speech.append(s)
    peak = np.max(np.abs(narr)); narr *= 0.89 / peak
    sf.write(os.path.join(HERE, "narration.wav"), narr, sr)
    sp = np.concatenate(speech) * (0.89 / peak)
    narr_db = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = sorted(glob.glob(os.path.join(HERE, "*bgm.mp3")))[0]
    tmp = os.path.join(HERE, "bgm_probe.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(BGM_START), "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), tmp], check=True)
    b, _ = sf.read(tmp)
    bgm_db = 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
    gain = (narr_db - BGM_BELOW_DB) - bgm_db
    print(f"narr {narr_db:.1f} dBFS, bgm {bgm_db:.1f} dBFS, gain {gain:+.1f} dB")
    fo = total - 1.5
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", os.path.join(HERE, "narration.wav"),
                    "-ss", str(BGM_START), "-i", bgm, "-filter_complex",
                    f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total:.3f},volume={gain:.2f}dB,"
                    f"afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d=1.5[b];"
                    f"[n][b]amix=inputs=2:normalize=0:duration=shortest,atrim=0:{total:.3f}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", OUT], check=True)
    json.dump({"total": total, "segments": {k: {"start": v["start"], "end": v["end"]} for k, v in segs.items()},
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "txt")} for l in lines], "bgm_gain_db": gain},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()
