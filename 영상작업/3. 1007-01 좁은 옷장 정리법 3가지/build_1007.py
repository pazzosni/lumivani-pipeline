# -*- coding: utf-8 -*-
"""
build_1007.py — LUMIVANI 숏폼 1007-01 「좁은 옷장 정리법 3가지」 조립 스크립트

연출: '정보 공유(설명서형)'
  - 옷장 정면 한 장면 고정. 컷마다 설명하는 부분으로 카메라가 확대 이동(중요한 곳을 크게)
  - STEP n/3 배지 + 설명 부위 하이라이트 테두리('무엇을') → 디졸브로 결과('어떻게')
  - 전환은 카메라가 움직이는 중에 디졸브 (정지 화면에서 갑자기 바뀌지 않음)
  - 요약 카드: 3가지를 체크리스트로, 나레이션에 맞춰 하나씩 체크
  - 엔딩 '3가지를 쓰면 ~할 수 있다' + 저장 유도
레이아웃: 1080x1920 (2026-10-07부터 고화질) / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
  — 기존 720x1280 레이아웃을 1.5배로 키운 것(비율 동일). 그래픽 수치는 720 기준으로 적고 P()로 환산
오디오: 나레이션(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python3 build_1007.py  (같은 폴더에 이미지 4장, *bgm.mp3, LUMIVANI_background.png)
"""
import os, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1007-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
W, H = 1080, 1920
S = W / 720                     # 720 기준 레이아웃 → 1080 환산 배율(1.5)
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)    # 영상 영역 y=450~1608
AREA_W = W
FPS = 30
TITLE = "ORGANIZE A SMALL CLOSET"
ACCENT = (64, 205, 190)         # 루미바니 로고 청록 계열
def _find_font(name):
    # 스크립트 폴더 → 리눅스 → 윈도우 순서로 찾음 (윈도우는 스크립트 폴더에 Inter 폰트 두기)
    for d in [HERE, "/usr/share/fonts/opentype/inter", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 스크립트와 같은 폴더에 두세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
# 나레이션 엔진: kokoro(기본, af_heart) / edge(en-US-AriaNeural, 기존 1003·1005 음성 — 인터넷 필요)
TTS = os.environ.get("TTS", "kokoro")
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65        # 나레이션 시작 여유 / 문장 사이 쉼(0.5~1초 규칙)
BGM_BELOW_DB = 12.0
BGM_START = 0.0   # 2026-10-12 새 BGM(Driving Ambition)은 0초부터               # 1003·1005와 동일: 음원 15초 지점부터

def remove_gemini_mark(im):
    """우측 하단 Gemini 별 워터마크 자동 탐지 후 주변 색으로 메움(inpaint)."""
    import cv2
    a = np.asarray(im).copy()
    n = a.shape[0]
    x0, y0, x1, y1 = int(n * 0.84), int(n * 0.84), int(n * 0.96), int(n * 0.96)
    win = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY).astype(np.float32)
    # 별은 문 표면(균일한 회색)보다 확실히 밝음 → 밝은 점들의 중심을 찾아 원형으로 메움
    # 문 테두리(흰 선) 같은 긴 밝은 선은 제외: 작은 밝은 덩어리(별)만 남김
    bg = cv2.GaussianBlur(win, (0, 0), 12)
    m = ((win - bg) > 12).astype(np.uint8)
    cnt, lab, stats, cents = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, cnt):
        x, y, w, h, area = stats[i]
        q = n / 1024
        if 20 * q <= w <= 90 * q and 20 * q <= h <= 90 * q and 0.6 < w / h < 1.6 and area > 150 * q * q:
            if best is None or area > stats[best][4]: best = i
    if best is None:
        return im
    x, y, w, h, _ = stats[best]
    cx, cy = x0 + x + w // 2, y0 + y + h // 2
    r = int(max(w, h) * 0.62 + 6 * n / 1024)
    mask = np.zeros(a.shape[:2], np.uint8)
    cv2.circle(mask, (cx, cy), r, 255, -1)
    out = cv2.inpaint(a, mask, int(9 * n / 1024), cv2.INPAINT_TELEA)
    # 메운 자리를 주변 질감과 섞이게 살짝 블러
    blur = cv2.GaussianBlur(out, (0, 0), 2.0)
    soft = cv2.GaussianBlur(mask, (0, 0), 3.0).astype(np.float32)[..., None] / 255
    out = (out * (1 - soft) + blur * soft).astype(np.uint8)
    return Image.fromarray(out)

IMG = {k: remove_gemini_mark(Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB"))
       for k in ["base", "cut3", "cut5", "cut7"]}
SRC = IMG["base"].size[0]       # 1024 또는 업스케일한 2048 정사각
K = SRC / 1024                  # 아래 좌표는 1024 기준으로 적고 K로 환산
def KR(t): return tuple(v * K for v in t)

# ---------------- 나레이션 ----------------
# (세그먼트, 나레이션, 자막) — 자막의 *...* 는 강조색
SCRIPT = {
    "hook":  [("Closet too small?", "Closet too small?"),
              ("Try these 3 easy fixes.", "Try these *3 easy fixes*.")],
    "s1":    [("Step one. Use slim, matching hangers.", "Use *slim, matching hangers*."),
              ("They take up less space on the rail.", "They take up *less space* on the rail.")],
    "s2":    [("Step two. Add a second rail.", "Add a *second rail*."),
              ("Hang short clothes in the space below.", "Hang short clothes in the *space below*.")],
    "s3":    [("Step three. Use the top shelf.", "Use the *top shelf*."),
              ("Box up clothes you wear less often.", "*Box up* clothes you wear less often.")],
    "sum":   [("Slim hangers.", None), ("A second rail.", None), ("Top shelf boxes.", None)],
    "end":   [("Try these 3, and you'll make more room in your closet.",
               "Try these 3, and you'll make *more room* in your closet.")],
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
            # 앞뒤 무음 정리
            env = np.abs(s) > 0.01
            idx = np.where(env)[0]
            s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            sf.write(os.path.join(HERE, "narr", f"{seg}_{i}.wav"), s, sr)
            clips[(seg, i)] = (s, sr)
    return clips

# ---------------- 타임라인 ----------------
def build_timeline(clips):
    t = LEAD
    segs, lines = {}, []
    for seg in ORDER:
        t += SEG_LEAD[seg]
        seg_start = t - (LEAD if seg == "hook" else SEG_LEAD[seg])
        if seg == "hook":
            seg_start = 0.0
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

FULL = KR((512, 512, 1024))
PUSH = KR((512, 512, 960))
# 설명 부위: 하이라이트 테두리(원본 좌표) + 그 부위를 크게 보여주는 카메라
REG = {
    "s1": {"hl": KR((282, 258, 752, 728)), "cam": KR((517, 495, 600))},   # 봉·옷걸이
    "s2": {"hl": KR((282, 690, 752, 935)), "cam": KR((517, 690, 640))},   # 짧은 옷 아래 빈 공간
    "s3": {"hl": KR((278, 102, 756, 252)), "cam": KR((517, 292, 585))},   # 맨 위 선반 더미
}
PAIR = {"s1": ("base", "cut3"), "s2": ("cut3", "cut5"), "s3": ("cut5", "cut7")}

def view(img_key, cam):
    # resize(box=소수 좌표) — 서브픽셀 위치 그대로 LANCZOS로 잘라 크기 맞춤(떨림 없음, 선명)
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=rect_of(cam))

# ---------------- 그래픽 요소 ----------------
def font(path, size): return ImageFont.truetype(path, size)

def parse_marked(text):
    """단어 목록 반환. 각 단어 = [(조각, 강조여부), ...] — 강조 끝의 마침표도 같은 단어로 붙음."""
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

def line_w(ws, f):
    return sum(word_w(w, f) for w in ws) + f.getlength(" ") * (len(ws) - 1)

CAP_F = None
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
    f = font(FONT_XB, P(30))
    txt = f"STEP {n}"
    tw = f.getlength(txt)
    f2 = font(FONT_B, P(26))
    t2 = " / 3"
    tw2 = f2.getlength(t2)
    bw, bh = int(tw + tw2 + P(40)), P(54)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(27), fill=ACCENT + (255,))
    d.text((P(20), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    d.text((P(20) + tw, P(13)), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        a = src.getchannel("A").point(lambda v: int(v * alpha))
        src.putalpha(a)
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

def draw_highlight(canvas, hl, cam, alpha):
    if alpha <= 0: return
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    r = ((hl[0] - x0) * s, (hl[1] - y0) * s, (hl[2] - x0) * s, (hl[3] - y0) * s)
    # 2배 해상도로 그려 축소(테두리 부드럽게)
    SS = 2 if W <= 720 else 1.5
    ov = Image.new("RGBA", (int(AREA_W * SS), int(AREA_H * SS)), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    R = tuple(v * SS for v in r)
    rad, w1, w2 = int(P(18) * SS), int(P(11) * SS), int(P(4.5) * SS)
    a = int(255 * alpha)
    # 바깥 영역 살짝 어둡게 → 설명 부위가 도드라지게(시각 위계)
    dim = Image.new("RGBA", ov.size, (0, 0, 0, int(95 * alpha)))
    m = Image.new("L", ov.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(R, radius=rad, fill=255)
    dim.putalpha(Image.fromarray(np.minimum(np.array(dim.getchannel("A")),
                                            255 - np.array(m)).astype(np.uint8)))
    ov.alpha_composite(dim)
    d.rounded_rectangle(R, radius=rad, outline=ACCENT + (int(a * 0.35),), width=w1)
    d.rounded_rectangle(R, radius=rad, outline=ACCENT + (a,), width=w2)
    ov = ov.resize((AREA_W, AREA_H), Image.Resampling.LANCZOS)
    canvas.alpha_composite(ov)

# ---------------- 고정 바 ----------------
def make_bars():
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(frame)
    f = font(FONT_XB, P(66))
    words = TITLE.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) > P(640) and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = P(78)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l in lines:
        d.text(((W - f.getlength(l)) / 2, y), l, font=f, fill=(255, 255, 255, 255))
        y += lh
    logo = Image.open(os.path.join(HERE, "LUMIVANI_background.png")).convert("RGB")
    lw, lh2 = logo.size
    bh = H - (TOP + AREA_H)
    ch = lw * bh / W
    cy = lh2 * 0.517   # 로고 글자+태그라인 중심
    crop = logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS)
    frame.paste(crop, (0, TOP + AREA_H))
    return frame

# ---------------- 요약 카드 ----------------
SUM_ROWS = ["Slim, matching hangers", "A second rail for short clothes", "Boxes on the top shelf"]
SUM_SRC = [("cut3", REG["s1"]["hl"]), ("cut5", KR((282, 560, 752, 935))), ("cut7", REG["s3"]["hl"])]

def cover_crop(img, r, aspect):
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    w, h = r[2] - r[0], r[3] - r[1]
    if w / h > aspect: h = w / aspect
    else: w = h * aspect
    w, h = w * 1.06, h * 1.06
    x0 = min(max(0, cx - w / 2), SRC - w); y0 = min(max(0, cy - h / 2), SRC - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))

def make_card():
    bg = view("cut7", FULL).filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "3 ways to save", "closet space"
    d.text(((AREA_W - ft.getlength(t1)) / 2, P(54)), t1, font=ft, fill=(255, 255, 255, 255))
    d.text(((AREA_W - ft.getlength(t2)) / 2, P(106)), t2, font=ft, fill=ACCENT + (255,))
    rows = []
    fr = font(FONT_B, P(32))
    fn = font(FONT_XB, P(34))
    for i, (txt, (k, r)) in enumerate(zip(SUM_ROWS, SUM_SRC)):
        row = Image.new("RGBA", (P(660), P(168)), (0, 0, 0, 0))
        rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, P(660) - 1, P(168) - 1), radius=P(22), fill=(255, 255, 255, 22))
        th = cover_crop(IMG[k], r, 4 / 3).resize((P(184), P(138)), Image.Resampling.LANCZOS)
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.size[0] - 1, th.size[1] - 1), P(16), fill=255)
        row.paste(th, (P(15), P(15)), m)
        # 번호: 청록 원 안에 숫자, 텍스트와 겹치지 않게 왼쪽에 배치
        rd.ellipse((P(216), P(64), P(256), P(104)), fill=ACCENT + (255,))
        num = f"{i + 1}"
        fnum = font(FONT_XB, P(30))
        rd.text((P(236) - fnum.getlength(num) / 2, P(64)), num, font=fnum, fill=(12, 20, 22, 255))
        # 줄바꿈 (체크 아이콘 자리 비움)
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
    clips = tts_all()
    segs, lines, total = build_timeline(clips)
    print(f"total {total:.2f}s (TTS={TTS})")
    bars = make_bars()
    card_bg, card_rows = make_card()
    chk = check_img()
    badges = {s: badge_img(n) for n, s in [(1, "s1"), (2, "s2"), (3, "s3")]}
    cap_cache = {}

    # 세그먼트별 카메라: 시작 카메라는 직전 세그먼트의 끝 카메라(끊김 없음)
    cam_end = {}
    def cam_at(seg, t):
        S = segs[seg]; t0, t1 = S["start"], S["end"]
        if seg == "hook":
            return lerp_cam(FULL, PUSH, (t - t0) / (t1 - t0))
        if seg in ("s1", "s2", "s3"):
            prev = {"s1": "hook", "s2": "s1", "s3": "s2"}[seg]
            a = cam_at(prev, segs[prev]["end"])
            b = REG[seg]["cam"]
            mv = 1.1
            if t < t0 + mv:
                return lerp_cam(a, b, ease((t - t0) / mv))
            k = (t - t0 - mv) / max(0.01, (t1 - t0 - mv))
            return lerp_cam(b, (b[0], b[1], b[2] * 0.95), k)
        if seg in ("end", "cta"):
            t0e, t1e = segs["end"]["start"], segs["cta"]["end"]
            return lerp_cam(FULL, PUSH, (t - t0e) / (t1e - t0e))
        return FULL

    def step_scene(seg, t):
        S = segs[seg]; cam = cam_at(seg, t)
        A, B = PAIR[seg]
        l2 = S["lines"][1]["start"]
        ds, dd = l2 - 0.35, 0.7
        k = ease((t - ds) / dd)
        fa = view(A, cam)
        fr = fa if k <= 0 else (view(B, cam) if k >= 1 else Image.blend(fa, view(B, cam), k))
        fr = fr.convert("RGBA")
        hl_a = ease((t - (S["start"] + 0.75)) / 0.35) * (1 - ease((t - ds) / 0.45))
        draw_highlight(fr, REG[seg]["hl"], cam, hl_a)
        return fr

    def caption_for(t):
        out = []
        for seg in ORDER:
            S = segs[seg]
            if not (S["start"] <= t < S["end"]) or seg == "sum": continue
            L = S["lines"]
            if seg == "hook":
                shown = [l["cap"] for l in L if t >= l["start"] - 0.08]
                if shown:
                    first = L[0]["start"] - 0.08
                    out.append((tuple(shown), ease((t - first) / 0.15), "hook"))
            else:
                for j, l in enumerate(L):
                    st = l["start"] - 0.08
                    en = L[j + 1]["start"] - 0.08 if j + 1 < len(L) else S["end"]
                    if seg == "end" and j == len(L) - 1: en = S["end"]
                    if st <= t < en:
                        a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15)
                                if j + 1 < len(L) else 1.0)
                        out.append(((l["cap"],), a, seg))
        return out

    n_frames = int(math.ceil(total * FPS))
    raw = os.path.join(HERE, "video_noaudio.mp4")
    def render(t):
        seg = next(s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]) if t < total else "cta"
        if seg == "hook":
            area = view("base", cam_at("hook", t)).convert("RGBA")
        elif seg in ("s1", "s2", "s3"):
            area = step_scene(seg, t)
        elif seg == "sum":
            S = segs["sum"]
            k = ease((t - S["start"]) / 0.5)
            under = step_scene("s3", min(t, segs["s3"]["end"] + 0.5))
            area = Image.blend(under, card_bg, k) if k < 1 else card_bg.copy()
            for i, row in enumerate(card_rows):
                ls = S["lines"][i]["start"]
                on = ease((t - (ls - 0.05)) / 0.25)
                ra = (0.5 + 0.5 * on) * k
                y = P(196 + i * 186)
                paste_alpha(area, row, (P(30), y), ra)
                if on > 0:
                    sc = 0.6 + 0.4 * min(1, on * 1.15) + (0.08 * math.sin(min(1, on) * math.pi))
                    cs = chk.resize((max(2, int(P(58) * sc)), max(2, int(P(58) * sc))), Image.Resampling.LANCZOS)
                    paste_alpha(area, cs, (P(30 + 660 - 40 - 10) - cs.size[0] / 2, y + P(84) - cs.size[1] / 2), on * k)
        else:  # end, cta
            S = segs["end"]
            cam = cam_at("end", t)
            fb = view("base", cam); fc = view("cut7", cam)
            dk = ease((t - (S["lines"][0]["start"] + 0.3)) / 1.0)
            area = (Image.blend(fb, fc, dk) if 0 < dk < 1 else (fb if dk <= 0 else fc)).convert("RGBA")
            ck = ease((t - S["start"]) / 0.5)
            if ck < 1:
                area = Image.blend(card_bg, area, ck)
        # 배지
        for s in ("s1", "s2", "s3"):
            S = segs[s]
            if S["start"] <= t < S["end"] + 0.3:
                a = ease((t - S["start"]) / 0.3) * (1 - ease((t - S["end"]) / 0.3))
                paste_alpha(area, badges[s], (P(26), P(26)), a)
        # 자막(영상 영역 하단)
        for texts, a, sg in caption_for(t):
            key = texts
            if key not in cap_cache: cap_cache[key] = caption_img(list(texts))
            ci = cap_cache[key]
            if sg == "hook":
                full_h = caption_img([l["cap"] for l in segs["hook"]["lines"]]).size[1] if "hookH" not in cap_cache else cap_cache["hookH"]
                cap_cache["hookH"] = full_h
                y = AREA_H - P(40) - full_h     # 위쪽 고정 → 둘째 줄은 바로 밑에 붙음
            else:
                y = AREA_H - P(40) - ci.size[1]
            paste_alpha(area, ci, ((AREA_W - ci.size[0]) / 2, y), a)
        frame = bars.copy()
        frame.paste(area.convert("RGB"), (0, TOP))
        return frame.convert("RGB")

    # 미리보기: PREVIEW="1.0,6.3,22.6" 처럼 주면 그 시점 프레임만 PNG로 저장하고 끝(영상은 안 만듦)
    if os.environ.get("PREVIEW"):
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for ts in os.environ["PREVIEW"].split(","):
            render(float(ts)).save(os.path.join(HERE, "preview", f"t{float(ts):05.2f}.png"))
        print("preview saved"); return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M",
                           "-pix_fmt", "yuv420p", "-profile:v", "high", raw], stdin=subprocess.PIPE)
    for fi in range(n_frames):
        ff.stdin.write(render(fi / FPS).tobytes())
    ff.stdin.close(); ff.wait()

    # ---------------- 오디오 ----------------
    sr = 24000
    narr = np.zeros(int((total + 0.5) * sr), dtype=np.float32)
    speech = []
    for l in lines:
        s, _ = clips[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr)
        narr[i0:i0 + len(s)] += s
        speech.append(s)
    peak = np.max(np.abs(narr)); narr *= 0.89 / peak
    import soundfile as sf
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
