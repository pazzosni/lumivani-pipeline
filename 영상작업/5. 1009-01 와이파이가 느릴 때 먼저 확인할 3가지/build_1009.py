# -*- coding: utf-8 -*-
"""
build_1009.py — LUMIVANI 숏폼 1009-01 「와이파이가 느릴 때 먼저 확인할 3가지」 조립 스크립트
(build_1008.py 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: '설명서형' (STEP 1·2·3 무엇을→어떻게)
  - 거실 벽 한 장면(같은 위치의 4장: base 칸 속 공유기·주황 불빛 / restart 초록 불빛 / moved 위 선반으로 / paused 기기 화면 꺼짐)
  - 훅: 전체 화면 천천히 확대 + 태블릿 화면 로딩 원 + 'SLOW' 와이파이 표시
  - STEP1: 칸 속 공유기로 확대 이동, 테두리 + UNPLUG → 둘째 문장 30 SEC 원형 타이머 → restart(초록) 디졸브 + BACK ON
  - STEP2: 칸 전체 테두리 + HIDDEN → 둘째 문장에서 위 선반으로 카메라가 올라가는 중에 moved 디졸브 → 선반 테두리 + UP HIGH
  - STEP3: 기기 3개로 이동, 노트북·태블릿 로딩 원 → 둘째 문장 paused 디졸브 + 기기마다 ⏸ 표시
  - 요약 카드 체크리스트 → 엔딩(base → paused 전체) → 저장 유도
레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
  — 그래픽 수치는 720 기준으로 적고 P()로 환산, 이미지 좌표는 1024 기준으로 적고 K로 환산
오디오: 나레이션(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python build_1009.py  (같은 폴더에 1009-01_base/restart/moved/paused.png, *bgm.mp3, LUMIVANI_background.png,
        Inter 폰트(윈도우 설치 또는 같은 폴더), kokoro 모델 또는 TTS=edge)
미리보기: PREVIEW="1.0,6.3" python build_1009.py → preview 폴더에 그 시점 프레임만 저장
※ 로고·BGM 파일이 없으면 검토용으로 임시 로고 바·BGM 없이 만듦(경고 출력)
"""
import os, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1009-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)    # 영상 영역 y=450~1608
AREA_W = W
FPS = 30
TITLE = "SLOW WI-FI?|CHECK THESE FIRST"
ACCENT = (64, 205, 190)         # 루미바니 로고 청록 계열
def _find_font(name):
    for d in [HERE, "/usr/share/fonts/opentype/inter", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 스크립트와 같은 폴더에 두세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
TTS = os.environ.get("TTS", "kokoro")
if TTS == "kokoro":     # kokoro가 안 깔린 PC면 자동으로 Aria(edge-tts)로 전환
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        print("kokoro_onnx 없음 → Aria 음성(TTS=edge)으로 진행합니다")
        TTS = "edge"
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65
BGM_BELOW_DB = 12.0
BGM_START = 0.0   # 2026-10-12 새 BGM(Mixkit Driving Ambition)은 0초부터

# ---------------- 이미지 로드 + 표시·글자 정리 ----------------
def _inpaint_box(a, box, mode):
    """작은 상자 안의 글자만 찾아 주변 색으로 메움. mode='dark'(밝은 바탕의 어두운 글자) / 'bright'(어두운 바탕의 밝은 글자)."""
    import cv2
    q = a.shape[0] / 2048
    x0, y0, x1, y1 = [int(v * q) for v in box]
    win = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY).astype(np.float32)
    bg = cv2.medianBlur(win.astype(np.uint8), 9).astype(np.float32)
    d = (bg - win) if mode == "dark" else (win - bg)
    m = (d > 8).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    mask = np.zeros(a.shape[:2], np.uint8); mask[y0:y1, x0:x1] = m
    return cv2.inpaint(a, mask, 5, cv2.INPAINT_TELEA)

def _inpaint_small_mark(a):
    """우측 하단의 작은 Gemini ✦ — 창에서 밝은 작은 덩어리를 찾아 주변 색으로 메움."""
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

def _patch_from(a, ref, box, thr=18):
    """같은 위치의 깨끗한 이미지(ref)로 상자 안에서 차이 나는 곳만 덮음(경계는 부드럽게). box는 2048 기준."""
    import cv2
    q = a.shape[0] / 2048
    x0, y0, x1, y1 = [int(v * q) for v in box]
    d = np.abs(a[y0:y1, x0:x1].astype(np.int16) - ref[y0:y1, x0:x1].astype(np.int16)).max(2)
    m = (d > thr).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((int(9 * q) | 1, int(9 * q) | 1), np.uint8))
    mask = np.zeros(a.shape[:2], np.uint8); mask[y0:y1, x0:x1] = m
    soft = cv2.GaussianBlur(mask, (0, 0), 2.5 * q).astype(np.float32)[..., None] / 255
    return (a * (1 - soft) + ref * soft).astype(np.uint8)

KEYS = ["base", "restart", "moved", "paused"]
def load_images():
    raw = {k: np.asarray(Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB")).copy() for k in KEYS}
    c = dict(raw)
    # 편집 중 그림에 굳은 큰 ✦ (restart·moved·paused) → 같은 위치의 base로 덮음
    for k in ("restart", "moved", "paused"):
        c[k] = _patch_from(c[k], raw["base"], (1770, 1770, 1905, 1905))
    # base 게임기 앞 브랜드 로고 → restart(로고 제거본)로 덮음
    c["base"] = _patch_from(c["base"], raw["restart"], (1720, 1330, 1820, 1420), thr=30)
    # 칸 속 공유기 윗면의 깨진 글자(base·restart), 꺼진 노트북 아래 테두리 글자(paused)
    for k in ("base", "restart"):
        c[k] = _inpaint_box(c[k], (340, 1748, 405, 1766), "dark")
    c["paused"] = _inpaint_box(c["paused"], (558, 1368, 606, 1386), "bright")
    c = {k: _inpaint_small_mark(v) for k, v in c.items()}
    return {k: Image.fromarray(v) for k, v in c.items()}

IMG = load_images()
SRC = IMG["base"].size[0]
K = SRC / 1024
def KR(t): return tuple(v * K for v in t)

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("Wi-Fi too slow?", "Wi-Fi too *slow*?"),
              ("Check these 3 things first.", "Check these *3 things* first.")],
    "s1":    [("Step one. Restart your router.", "*Restart* your router."),
              ("Unplug it for 30 seconds, then plug it back in.", "Unplug it for *30 seconds*, then plug it back in.")],
    "s2":    [("Step two. Take it out of the cabinet.", "Take it *out of the cabinet*."),
              ("Place it up high, near the middle of your home.", "Place it *up high*, near the *middle* of your home.")],
    "s3":    [("Step three. Check your other devices.", "*Check* your other devices."),
              ("Pause big downloads and streams you don't need.", "*Pause* big downloads and streams you don't need.")],
    "sum":   [("Restart.", None), ("Move it up.", None), ("Pause devices.", None)],
    "end":   [("Try these 3 first, before you call your internet provider.",
               "Try these *3* first, before you call your *internet provider*.")],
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

# 좌표는 1024 기준
FULL = KR((512, 512, 1024))
PUSH = KR((512, 540, 960))
ROUTER_CAM = KR((185, 840, 340))          # 칸 속 공유기
ROUTER_HL = KR((98, 760, 246, 918))
CUBBY_CAM = KR((225, 820, 430))           # 칸 전체
CUBBY_HL = KR((64, 730, 368, 937))
SHELF_CAM = KR((503, 190, 400))           # 위 선반의 공유기
SHELF_HL = KR((410, 32, 596, 222))
DEV_CAM = KR((540, 640, 760))             # TV장 위 기기 3개
DEV_HL = KR((166, 560, 912, 716))
# 화면에 붙는 표시(1024 기준 중심)
TAB_SCREEN = (538, 634)
LAP_SCREEN = (285, 626)
CONSOLE = (801, 680)

def view(img_key, cam):
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=rect_of(cam))

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

def to_screen(cam, pt):
    """1024 기준 이미지 좌표 → 영상 영역 좌표, 배율."""
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    return ((pt[0] * K - x0) * s, (pt[1] * K - y0) * s), s * K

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

def tag_img(txt, accent, icon=None):
    """우측 상단 상태 표시. accent=True면 청록, 아니면 어두운 회색. icon='wifi'면 약한 와이파이 그림을 앞에."""
    f = font(FONT_XB, P(28))
    tw = f.getlength(txt)
    iw = P(40) if icon else 0
    bw, bh = int(tw + P(36) + iw), P(50)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if accent:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=ACCENT + (255,))
        col = (12, 20, 22, 255)
    else:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=(20, 22, 24, 215),
                            outline=(255, 255, 255, 150), width=P(2))
        col = (255, 255, 255, 255)
    if icon == "wifi":
        cx, cy = P(18) + P(14), P(37)
        for i, r in enumerate((P(26), P(18), P(10))):
            c = (255, 255, 255, 70) if i < 2 else (255, 120, 90, 255)
            d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=c, width=P(4))
        d.ellipse((cx - P(3), cy - P(3), cx + P(3), cy + P(3)), fill=(255, 120, 90, 255))
    d.text((P(18) + iw, P(9)), txt, font=f, fill=col)
    return im

def timer_img(prog):
    """30 SEC 원형 타이머 카드 (prog 0~1)."""
    bw, bh = P(176), P(70)
    SS = 3
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw * SS - 1, bh * SS - 1), radius=P(14) * SS, fill=(20, 22, 24, 225),
                        outline=ACCENT + (255,), width=P(2) * SS)
    cx, cy, r = P(36) * SS, bh * SS // 2, P(21) * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 60), width=P(5) * SS)
    if prog > 0:
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * min(1, prog), fill=ACCENT + (255,), width=P(5) * SS)
    im = im.resize((bw, bh), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    f = font(FONT_XB, P(28))
    d.text((P(68), P(18)), "30 SEC", font=f, fill=(255, 255, 255, 255))
    return im

def spinner_img(size, phase, alpha=1.0):
    """로딩 원 — 반투명 원 + 돌아가는 호."""
    SS = 3
    s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=(10, 12, 14, int(150 * alpha)))
    m = int(s * 0.2); w = max(2, int(s * 0.09))
    d.ellipse((m, m, s - m, s - m), outline=(255, 255, 255, int(70 * alpha)), width=w)
    a0 = phase * 360
    d.arc((m, m, s - m, s - m), a0, a0 + 100, fill=(255, 255, 255, int(255 * alpha)), width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def pause_img(size):
    SS = 3
    s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ACCENT + (255,))
    bw, bh = s * 0.12, s * 0.42
    for x in (s * 0.36, s * 0.52):
        d.rounded_rectangle((x, (s - bh) / 2, x + bw, (s + bh) / 2), radius=int(bw * 0.3), fill=(12, 20, 22, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

def paste_center(dst, src, c, alpha):
    paste_alpha(dst, src, (c[0] - src.size[0] / 2, c[1] - src.size[1] / 2), alpha)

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
    # 줄바꿈은 TITLE의 '|' 위치(없으면 자동), 각 줄이 폭 640(720 기준)에 들어가도록 글자 크기를 줄임 — 2줄 유지
    if "|" in TITLE:
        lines = [l.strip() for l in TITLE.split("|")]
    else:
        f = font(FONT_XB, P(66)); lines, cur = [], ""
        for w in TITLE.split(" "):
            t = (cur + " " + w).strip()
            if f.getlength(t) > P(640) and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    size = 66
    while size > 40 and max(font(FONT_XB, P(size)).getlength(l) for l in lines) > P(640): size -= 1
    f = font(FONT_XB, P(size))
    lh = int(P(size) * 1.18)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l in lines:
        d.text(((W - f.getlength(l)) / 2, y), l, font=f, fill=(255, 255, 255, 255)); y += lh
    bh = H - (TOP + AREA_H)
    lp = os.path.join(HERE, "LUMIVANI_background.png")
    if os.path.exists(lp):
        logo = Image.open(lp).convert("RGB")
        lw, lh2 = logo.size
        ch = lw * bh / W
        cy = lh2 * 0.517
        crop = logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS)
        frame.paste(crop, (0, TOP + AREA_H))
    else:
        print("⚠ LUMIVANI_background.png 없음 — 임시 로고 바로 만듭니다(검토용)")
        fl = font(FONT_XB, P(40)); t = "LUMIVANI"
        d.text(((W - fl.getlength(t)) / 2, TOP + AREA_H + bh / 2 - P(26)), t, font=fl, fill=ACCENT + (255,))
    return frame

# ---------------- 요약 카드 ----------------
SUM_ROWS = ["Restart your router", "Move it up and into the open", "Pause devices you don't need"]

def cover_crop(img, r, aspect):
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    w, h = r[2] - r[0], r[3] - r[1]
    if w / h > aspect: h = w / aspect
    else: w = h * aspect
    w, h = w * 1.04, h * 1.04
    x0 = min(max(0, cx - w / 2), SRC - w); y0 = min(max(0, cy - h / 2), SRC - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))

def sum_thumbs(size):
    t1 = cover_crop(IMG["restart"], ROUTER_HL, 4 / 3).resize(size, Image.Resampling.LANCZOS)
    a = cover_crop(IMG["base"], CUBBY_HL, 2 / 3).resize((size[0] // 2, size[1]), Image.Resampling.LANCZOS)
    b = cover_crop(IMG["moved"], SHELF_HL, 2 / 3).resize((size[0] - size[0] // 2, size[1]), Image.Resampling.LANCZOS)
    t2 = Image.new("RGB", size); t2.paste(a, (0, 0)); t2.paste(b, (size[0] // 2, 0))
    ImageDraw.Draw(t2).line([(size[0] // 2, 0), (size[0] // 2, size[1])], fill=(255, 255, 255), width=P(3))
    t3 = cover_crop(IMG["paused"], DEV_HL, 4 / 3).resize(size, Image.Resampling.LANCZOS).convert("RGBA")
    pi = pause_img(P(40))
    t3.alpha_composite(pi, ((size[0] - pi.size[0]) // 2, (size[1] - pi.size[1]) // 2))
    return [t1, t2, t3.convert("RGB")]

def make_card():
    bg = view("paused", FULL).filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "3 things to check", "when Wi-Fi is slow"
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
    tags = {k: tag_img(t, a, ic) for k, t, a, ic in [("slow", "SLOW", False, "wifi"), ("unplug", "UNPLUG", False, None),
                                                      ("on", "BACK ON", True, None), ("hidden", "HIDDEN", False, None),
                                                      ("high", "UP HIGH", True, None), ("paused", "PAUSED", True, None)]}
    cap_cache = {}
    MV = 1.1

    def L(seg, i): return segs[seg]["lines"][i]
    def l2(seg): return L(seg, 1)["start"]

    def cam_at(seg, t):
        Sg = segs[seg]; t0, t1 = Sg["start"], Sg["end"]
        if seg == "hook":
            return lerp_cam(FULL, PUSH, (t - t0) / (t1 - t0))
        if seg == "s1":     # 전체 → 칸 속 공유기로 확대 이동, 이후 천천히 더 다가감
            a = cam_at("hook", segs["hook"]["end"])
            if t < t0 + MV: return lerp_cam(a, ROUTER_CAM, ease((t - t0) / MV))
            return lerp_cam(ROUTER_CAM, (ROUTER_CAM[0], ROUTER_CAM[1], ROUTER_CAM[2] * 0.92), (t - t0 - MV) / max(0.01, t1 - t0 - MV))
        if seg == "s2":     # 공유기 → 칸 전체로 살짝 빠짐 → 둘째 문장에서 위 선반으로 올라감
            a = cam_at("s1", segs["s1"]["end"])
            up0, up = l2(seg) - 0.35, 1.5
            if t < t0 + 0.8: return lerp_cam(a, CUBBY_CAM, ease((t - t0) / 0.8))
            if t < up0: return lerp_cam(CUBBY_CAM, (CUBBY_CAM[0], CUBBY_CAM[1], CUBBY_CAM[2] * 0.96), (t - t0 - 0.8) / max(0.01, up0 - t0 - 0.8))
            c0 = (CUBBY_CAM[0], CUBBY_CAM[1], CUBBY_CAM[2] * 0.96)
            if t < up0 + up: return lerp_cam(c0, SHELF_CAM, ease((t - up0) / up))
            return lerp_cam(SHELF_CAM, (SHELF_CAM[0], SHELF_CAM[1], SHELF_CAM[2] * 0.94), (t - up0 - up) / max(0.01, t1 - up0 - up))
        if seg == "s3":     # 선반 → 기기 3개로 이동
            a = cam_at("s2", segs["s2"]["end"])
            mv = 1.3
            if t < t0 + mv: return lerp_cam(a, DEV_CAM, ease((t - t0) / mv))
            return lerp_cam(DEV_CAM, (DEV_CAM[0], DEV_CAM[1], DEV_CAM[2] * 0.95), (t - t0 - mv) / max(0.01, t1 - t0 - mv))
        if seg in ("end", "cta"):
            t0e, t1e = segs["end"]["start"], segs["cta"]["end"]
            return lerp_cam(FULL, PUSH, (t - t0e) / (t1e - t0e))
        return FULL

    def spinner_at(fr, cam, pt, t, alpha, size_units=26):
        if alpha <= 0: return
        c, sc = to_screen(cam, pt)
        sz = max(8, int(size_units * sc))
        paste_center(fr, spinner_img(sz, (t * 1.1) % 1.0, 1.0), c, alpha)

    def scene(seg, t):
        """세그먼트별 영상 영역(배지·태그·표시 포함, 자막 제외)."""
        Sg = segs[seg]; t0 = Sg["start"]; cam = cam_at(seg, t)
        over = []   # (이미지, 위치 키, alpha)
        if seg == "hook":
            fr = view("base", cam).convert("RGBA")
            spinner_at(fr, cam, TAB_SCREEN, t, ease((t - 0.3) / 0.3) * (1 - ease((t - (Sg["end"] - 0.3)) / 0.3)), 44)
            over.append((tags["slow"], "tr", ease((t - 0.4) / 0.25) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3))))
        elif seg == "s1":
            l1 = L(seg, 1)
            sw = l1["start"] + l1["dur"] * 0.62          # 타이머가 거의 다 돌 때 초록으로
            fr = blend(view("base", cam), view("restart", cam), ease((t - sw) / 0.7)).convert("RGBA")
            draw_highlight(fr, ROUTER_HL, cam, ease((t - (t0 + MV - 0.1)) / 0.35) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3)))
            a_un = ease((t - (t0 + MV - 0.2)) / 0.25) * (1 - ease((t - (l1["start"] - 0.25)) / 0.25))
            tprog = (t - l1["start"]) / max(0.1, sw + 0.35 - l1["start"])
            a_tm = ease((t - (l1["start"] - 0.15)) / 0.25) * (1 - ease((t - (sw + 0.45)) / 0.25))
            a_on = ease((t - (sw + 0.55)) / 0.25) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3))
            over += [(tags["unplug"], "tr", a_un), (timer_img(max(0, tprog)), "tr", a_tm), (tags["on"], "tr", a_on)]
        elif seg == "s2":
            up0 = l2(seg) - 0.35
            fr = blend(view("restart", cam), view("moved", cam), ease((t - (up0 + 0.35)) / 0.8)).convert("RGBA")
            a_c = ease((t - (t0 + 0.7)) / 0.3) * (1 - ease((t - up0) / 0.3))
            draw_highlight(fr, CUBBY_HL, cam, a_c)
            a_s = ease((t - (up0 + 1.5)) / 0.35) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3))
            draw_highlight(fr, SHELF_HL, cam, a_s)
            over += [(tags["hidden"], "tr", a_c), (tags["high"], "tr", a_s)]
        elif seg == "s3":
            sw = l2(seg) - 0.1
            k = ease((t - sw) / 0.7)
            fr = blend(view("moved", cam), view("paused", cam), k).convert("RGBA")
            draw_highlight(fr, DEV_HL, cam, ease((t - (t0 + 1.2)) / 0.35) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3)))
            a_sp = ease((t - (t0 + 1.3)) / 0.3) * (1 - ease((t - sw) / 0.35))
            spinner_at(fr, cam, LAP_SCREEN, t, a_sp, 46)
            spinner_at(fr, cam, TAB_SCREEN, t + 0.3, a_sp, 40)
            fade = 1 - ease((t - (Sg["end"] - 0.35)) / 0.3)
            for j, pt in enumerate((LAP_SCREEN, TAB_SCREEN, CONSOLE)):
                on = ease((t - (sw + 0.35 + j * 0.3)) / 0.25)
                if on > 0:
                    c, sc = to_screen(cam, pt)
                    pop = 0.6 + 0.4 * min(1, on * 1.15) + 0.08 * math.sin(min(1, on) * math.pi)
                    sz = max(8, int(48 * sc * pop))
                    paste_center(fr, pause_img(sz), c, on * fade)
            over.append((tags["paused"], "tr", ease((t - (sw + 0.3)) / 0.25) * fade))
        else:
            fr = view("paused", cam).convert("RGBA")
        for im, pos, a in over:
            xy = (AREA_W - P(26) - im.size[0], P(28))
            paste_alpha(fr, im, xy, a)
        return fr

    def caption_for(t):
        out = []
        for seg in ORDER:
            Sg = segs[seg]
            if not (Sg["start"] <= t < Sg["end"]) or seg == "sum": continue
            LL = Sg["lines"]
            if seg == "hook":
                shown = [l["cap"] for l in LL if t >= l["start"] - 0.08]
                if shown:
                    out.append((tuple(shown), min(ease((t - (LL[0]["start"] - 0.08)) / 0.15), 1 - ease((t - (Sg["end"] - 0.22)) / 0.2)), "hook"))
            else:
                for j, l in enumerate(LL):
                    st = l["start"] - 0.08
                    en = LL[j + 1]["start"] - 0.08 if j + 1 < len(LL) else Sg["end"]
                    if st <= t < en:
                        a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15) if j + 1 < len(LL) else (1.0 if seg == "cta" else 1 - ease((t - (en - 0.22)) / 0.2)))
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
        else:  # end, cta: base → paused (공유기가 선반으로 옮겨진 정리된 결과)
            Sg = segs["end"]; cam = cam_at("end", t)
            dk = ease((t - (Sg["lines"][0]["start"] + 0.3)) / 1.0)
            area = blend(view("base", cam), view("paused", cam), dk).convert("RGBA")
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
        json.dump({k: {"start": v["start"], "end": v["end"], "lines": [l["start"] for l in v["lines"]],
                       "durs": [l["dur"] for l in v["lines"]]} for k, v in segs.items()},
                  open(os.path.join(HERE, "preview", "segs.json"), "w"), indent=1)
        print("preview saved"); return
    n_frames = int(math.ceil(total * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M",
                           "-pix_fmt", "yuv420p", "-profile:v", "high", raw], stdin=subprocess.PIPE)
    import time
    t_start = time.time()
    for fi in range(n_frames):
        ff.stdin.write(render(fi / FPS).tobytes())
        if fi % 60 == 0 or fi == n_frames - 1:     # 2초 분량마다 진행률 표시
            el = time.time() - t_start
            left = el / (fi + 1) * (n_frames - fi - 1)
            print(f"  렌더 {fi + 1}/{n_frames} 프레임 ({(fi + 1) / n_frames * 100:.0f}%) — 남은 시간 약 {left / 60:.1f}분", flush=True)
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
    bgms = sorted(glob.glob(os.path.join(HERE, "*bgm.mp3")))
    gain = None
    if bgms:
        bgm = bgms[0]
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
    else:
        print("⚠ *bgm.mp3 없음 — 나레이션만 넣습니다(검토용)")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", os.path.join(HERE, "narration.wav"),
                        "-filter_complex", f"[1:a]aresample=48000,apad,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
    json.dump({"total": total, "segments": {k: {"start": v["start"], "end": v["end"]} for k, v in segs.items()},
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "txt")} for l in lines], "bgm_gain_db": gain},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()
