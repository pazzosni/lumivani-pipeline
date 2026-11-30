# -*- coding: utf-8 -*-
"""
build_1012.py — LUMIVANI 숏폼 1012-01 「GPT-6 인터랙티브 기능(Intelligent UI) 3가지」 조립 스크립트
(build_1009.py 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: '기능 소개 설명서형' (NEW 1·2·3)
  - 책상 위 휴대폰 한 장면(같은 위치의 2장: base 꺼진 화면 / on 켜진 흰 화면)
  - 화면 속 채팅 UI(말풍선·답변 카드·차트·버튼·더치페이 계산기)는 이 스크립트가 영상 해상도로 직접 그림
    → 막대가 자라고, [+]를 누르면 숫자가 바뀌는 '인터랙티브'가 실제로 움직임(AI 이미지 찐빠 없음)
    → ChatGPT 실제 화면·로고를 흉내 내지 않은 일반 채팅 화면 + LUMIVANI 청록
  - 훅: 꺼진 휴대폰 → 화면 켜짐 → 질문 말풍선 + 차트·버튼이 든 답변 카드(결과 먼저) + GPT-6 태그
    (훅 자막은 문장마다 따로 교체 — HOOK_STACK=False)
  - NEW1: 차트 카드, 막대 6개가 차례로 자람 → 가장 높은 막대 값 표시 + CHART
  - NEW2: Trip budget 카드, [+] 탭 2번 → 2박→4박, 합계 $420→$780 + TAP
  - NEW3: Bill splitter 카드가 한 줄씩 만들어짐 → [+] 탭 → 3명→4명, $28.00→$21.00 + TOOL
  - 요약 카드 체크리스트 → 엔딩(휴대폰 전체, 차트+계산기 카드) → 저장 유도
  - 손·손가락 없음: 누르는 동작은 청록 원이 퍼지는 탭 표시
레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
  — 그래픽 수치는 720 기준으로 적고 P()로 환산, 이미지 좌표는 2048(원본) 기준
  — 화면 UI는 '화면 폭 = 1000단위' 좌표로 적고 UW(1400px) 캔버스에 그린 뒤 카메라에 맞춰 붙임
오디오: 나레이션(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python build_1012.py  (같은 폴더에 1012-01_base.png·1012-01_on.png, *bgm.mp3, LUMIVANI_background.png,
        Inter 폰트(윈도우 설치 또는 같은 폴더), kokoro 모델 또는 TTS=edge)
미리보기: PREVIEW="1.0,6.3" python build_1012.py → preview 폴더에 그 시점 프레임만 저장
※ 로고·BGM 파일이 없으면 검토용으로 임시 로고 바·BGM 없이 만듦(경고 출력)
"""
import os, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1012-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)    # 영상 영역 y=450~1608
AREA_W = W
FPS = 30
TITLE = "3 NEW THINGS|GPT-6 CAN DO"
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
# 훅 자막: True면 둘째 문장을 첫 줄 밑에 이어 붙임(두 문장이 모두 짧을 때만), False면 문장마다 따로 교체
HOOK_STACK = False
BGM_BELOW_DB = 12.0
BGM_START = 0.0   # 2026-10-12 새 BGM(Driving Ambition)은 0초부터

# ---------------- 이미지 로드 ----------------
SRC = 2048
SCR = (745, 392, 1304, 1628)     # 휴대폰 화면(원본 2048 기준) — on 이미지에서 측정
SCR_R = 60                       # 화면 모서리 반지름
HOLE = (1025, 416, 15)           # 전면 카메라 구멍(중심 x, y, 반지름)
PHONE_BOX = (700, 352, 1358, 1676)   # 휴대폰 주변(켜진 화면 빛 포함) — 이 안만 on 이미지 사용

def load_images():
    import cv2
    base = np.asarray(Image.open(os.path.join(HERE, f"{EP}_base.png")).convert("RGB")).copy()
    on = np.asarray(Image.open(os.path.join(HERE, f"{EP}_on.png")).convert("RGB")).copy()
    q = base.shape[0] / SRC
    # 이어폰 케이스 뚜껑의 ✦ 표시(base) → 주변 색으로 메움
    mask = np.zeros(base.shape[:2], np.uint8)
    cv2.circle(mask, (int(1926 * q), int(1920 * q)), int(30 * q), 255, -1)
    base = cv2.inpaint(base, mask, int(9 * q), cv2.INPAINT_TELEA)
    # 책상·소품은 모두 base를 쓰고, 휴대폰 주변만 on으로 → 화면이 켜져도 책상 결이 흔들리지 않음
    m = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = [int(v * q) for v in PHONE_BOX]
    m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 18 * q)[..., None]
    on_c = (on * m + base * (1 - m)).astype(np.uint8)
    imgs = {"base": Image.fromarray(base), "on": Image.fromarray(on_c)}
    if base.shape[0] != SRC:
        imgs = {k: v.resize((SRC, SRC), Image.Resampling.LANCZOS) for k, v in imgs.items()}
    return imgs

IMG = load_images()

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("ChatGPT isn't just text anymore.", "ChatGPT isn't just *text* anymore."),
              ("Here are 3 new things GPT-6 can do.", "Here are *3 new things* GPT-6 can do.")],
    "s1":    [("First, answers can include charts.", "Answers can include *charts*."),
              ("Ask about numbers, and you may get a visual answer.", "Ask about numbers, and you may get a *visual answer*.")],
    "s2":    [("Second, you can tap and adjust.", "You can *tap and adjust*."),
              ("Change an input, and the result updates.", "Change an input, and the *result updates*.")],
    "s3":    [("Third, it can build small tools.", "It can build *small tools*."),
              ("Like a calculator or a bill splitter.", "Like a *calculator* or a *bill splitter*.")],
    "sum":   [("Charts.", None), ("Tap and adjust.", None), ("Small tools.", None)],
    "end":   [("Try these 3, and you'll see it's more than a chatbot.",
               "Try these *3*, and you'll see it's *more than a chatbot*.")],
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

# ---------------- 카메라 (원본 2048 좌표) ----------------
ASP = AREA_W / AREA_H
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def clamp01(x): return min(1.0, max(0.0, x))

def rect_of(cam):
    cx, cy, h = cam
    w = h * ASP
    x0, y0 = cx - w / 2, cy - h / 2
    x0 = min(max(0, x0), SRC - w); y0 = min(max(0, y0), SRC - h)
    return (x0, y0, x0 + w, y0 + h)

def lerp_cam(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k))

def view(img_key, cam):
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=rect_of(cam))

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

# ---------------- 화면 UI (화면 폭 = 1000단위) ----------------
UW = 1400                                   # UI 캔버스 폭(px)
SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]   # 화면 크기(원본 px)
UH = int(round(UW * SH / SW))               # UI 캔버스 높이(px)
PX = UW / 1000                              # 1단위 = PX 캔버스 px
UNITS_H = UH / PX                           # 화면 높이(단위)
def u2src(ux, uy):
    return SCR[0] + ux * SW / 1000, SCR[1] + uy * SW / 1000

SCREEN_BG = (246, 248, 249)
TXT = (28, 33, 38)
MUTED = (122, 131, 140)
LINE = (224, 229, 233)
BUBBLE = (231, 235, 238)
TEAL_D = (18, 138, 126)       # 흰 바탕 위 글자용 진한 청록
TEAL_L = (226, 246, 243)
GRAYBAR = (196, 204, 211)
WHITE = (255, 255, 255)

_fc = {}
def F(path, size):
    key = (path, int(size))
    if key not in _fc: _fc[key] = ImageFont.truetype(path, max(6, int(size)))
    return _fc[key]

def mix(c, bg, a):
    """색 c를 바탕 bg 위에 투명도 a로 — 요소가 서서히 나타나는 효과(같은 레이어 안)."""
    a = clamp01(a)
    return tuple(int(round(bg[i] + (c[i] - bg[i]) * a)) for i in range(3))

class Cv:
    """단위 좌표로 그리는 RGBA 캔버스 (scale = PX*sc, 여백 m 단위)."""
    def __init__(self, w_u, h_u, sc=1.0, m=0, bg=(0, 0, 0, 0)):
        self.k = PX * sc; self.m = m
        self.img = Image.new("RGBA", (int((w_u + 2 * m) * self.k), int((h_u + 2 * m) * self.k)), bg)
        self.d = ImageDraw.Draw(self.img)
    def p(self, v): return (v + self.m) * self.k
    def s(self, v): return v * self.k
    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), radius=self.s(r),
                                 fill=fill, outline=outline, width=max(0, int(round(self.s(width)))))
    def circ(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), fill=fill, outline=outline,
                       width=max(0, int(round(self.s(width)))))
    def text(self, x, y, s, size, fill, bold=False, anchor="la"):
        self.d.text((self.p(x), self.p(y)), s, font=F(FONT_XB if bold else FONT_B, self.s(size)), fill=fill, anchor=anchor)
    def tlen(self, s, size, bold=False):
        return F(FONT_XB if bold else FONT_B, self.s(size)).getlength(s) / self.k
    def line(self, x0, y0, x1, y1, fill, width):
        self.d.line([(self.p(x0), self.p(y0)), (self.p(x1), self.p(y1))], fill=fill, width=max(1, int(round(self.s(width)))))

def stepper(c, cy, value, tap, bgc, vfmt="{}"):
    """[−] 값 [+] — tap(0~1)은 [+] 누름 효과(누를 때 진해지고 청록 원이 퍼짐)."""
    c.circ(520, cy, 44, fill=bgc, outline=LINE, width=4)
    c.line(500, cy, 540, cy, TXT, 7)
    c.text(620, cy, vfmt.format(value), 54, TXT, bold=True, anchor="mm")
    press = math.sin(math.pi * clamp01(tap / 0.35)) if 0 < tap < 0.35 else 0.0
    pc = mix((10, 120, 110), ACCENT, press)
    c.circ(720, cy, 44 * (1 - 0.08 * press), fill=pc)
    c.line(700, cy, 740, cy, (12, 20, 22), 7); c.line(720, cy - 20, 720, cy + 20, (12, 20, 22), 7)
    if 0 < tap < 1:   # 탭 표시: 퍼지는 청록 원
        r = 44 + 60 * ease(tap)
        a = 1 - ease(tap)
        c.circ(720, cy, r, outline=mix(ACCENT, bgc, a), width=7 * a + 1)

def chip(c, x, y, w, label, on, bgc):
    if on:
        c.rr(x, y, x + w, y + 64, 32, fill=ACCENT)
        c.text(x + w / 2, y + 32, label, 32, (12, 20, 22), anchor="mm")
    else:
        c.rr(x, y, x + w, y + 64, 32, fill=bgc, outline=LINE, width=4)
        c.text(x + w / 2, y + 32, label, 32, TXT, anchor="mm")

CW = 790     # 카드 폭(단위)
_shadow = {}
def card_canvas(h_u, sc):
    m = 26
    c = Cv(CW, h_u, sc, m)
    key = (h_u, sc)
    if key not in _shadow:
        sh = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((c.p(4), c.p(14), c.p(CW - 4), c.p(h_u + 8)), radius=c.s(40), fill=(0, 0, 0, 34))
        _shadow[key] = sh.filter(ImageFilter.GaussianBlur(c.s(12)))
    c.img.alpha_composite(_shadow[key])
    c.rr(0, 0, CW, h_u, 40, fill=WHITE, outline=LINE, width=3)
    return c, m

HOOK_H, CHART_H, TRIP_H, SPLIT_H = 650, 660, 720, 1110

def hook_card(sc, bars_k, chips_a):
    c, m = card_canvas(HOOK_H, sc)
    c.text(40, 40, "Weekend budget", 40, TXT)
    c.text(40, 100, "$360", 76, TEAL_D, bold=True)
    c.text(40, 196, "for 2 days", 30, MUTED)
    vals, labels = [190, 110, 60], ["Hotel", "Food", "Fun"]
    for i, (v, lb) in enumerate(zip(vals, labels)):
        x = 90 + i * 220
        h = v * ease(clamp01(bars_k * 1.6 - i * 0.3))
        col = ACCENT if i == 0 else GRAYBAR
        if h > 1: c.rr(x, 470 - h, x + 150, 470, 18, fill=col)
        c.text(x + 75, 488, lb, 30, MUTED, anchor="ma")
    c.line(60, 470, 730, 470, LINE, 3)
    chip(c, 40, 556, 170, "Hotel", True, WHITE) if chips_a >= 1 else None
    if chips_a < 1:
        a = chips_a
        c.rr(40, 556, 210, 620, 32, fill=mix(ACCENT, WHITE, a)); c.text(125, 588, "Hotel", 32, mix((12, 20, 22), WHITE, a), anchor="mm")
        c.rr(230, 556, 400, 620, 32, fill=WHITE, outline=mix(LINE, WHITE, a), width=4); c.text(315, 588, "Food", 32, mix(TXT, WHITE, a), anchor="mm")
    else:
        chip(c, 230, 556, 170, "Food", False, WHITE)
    return c.img, m

CHART_VALS = [420, 380, 510, 640, 470, 560]
CHART_MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
def chart_card(sc, bars_k, label_a):
    c, m = card_canvas(CHART_H, sc)
    c.text(40, 40, "Monthly spending", 40, TXT)
    for gy in (220, 340, 460):
        c.line(60, gy, 740, gy, (238, 241, 243), 3)
    base = 580
    for i, (v, mo) in enumerate(zip(CHART_VALS, CHART_MON)):
        x = 70 + i * 112
        h = v / 640 * 360 * ease(clamp01(bars_k * 2.2 - i * 0.24))
        col = ACCENT if v == max(CHART_VALS) else GRAYBAR
        if h > 1: c.rr(x, base - h, x + 76, base, 16, fill=col)
        c.text(x + 38, base + 18, mo, 30, MUTED, anchor="ma")
        if v == max(CHART_VALS) and label_a > 0:
            c.text(x + 38, base - h - 16, "$640", 38, mix(TEAL_D, WHITE, label_a), bold=True, anchor="mb")
    c.line(60, base, 740, base, LINE, 3)
    return c.img, m

def trip_card(sc, nights, total, tap):
    c, m = card_canvas(TRIP_H, sc)
    c.text(40, 40, "Trip budget", 40, TXT)
    c.text(40, 168, "Nights", 38, TXT)
    stepper(c, 192, nights, tap, WHITE)
    c.text(40, 306, "Stay", 38, TXT)
    chip(c, 410, 298, 160, "Hotel", True, WHITE)
    chip(c, 590, 298, 170, "Hostel", False, WHITE)
    c.line(40, 420, 750, 420, LINE, 3)
    c.text(40, 478, "Total", 38, TXT)
    c.text(750, 528, f"${total:,.0f}", 86, TEAL_D, bold=True, anchor="rs")
    c.text(40, 608, "Hotel $180 / night + $60 travel", 30, MUTED)
    return c.img, m

KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", ".", "0", "C"]
def split_card(sc, build_k, people, each, tap):
    c, m = card_canvas(SPLIT_H, sc)
    a = lambda i: clamp01(build_k * 8 - i)          # 줄마다 차례로 나타남
    c.text(40, 40, "Bill splitter", 40, mix(TXT, WHITE, a(0)))
    if a(1) > 0:
        c.text(40, 160, "Total", 38, mix(TXT, WHITE, a(1)))
        c.text(750, 200, "$84.00", 52, mix(TXT, WHITE, a(1)), bold=True, anchor="rs")
    if a(2) > 0:
        if a(2) >= 1:
            c.text(40, 278, "People", 38, TXT)
            stepper(c, 302, people, tap, WHITE)
        else:
            c.text(40, 278, "People", 38, mix(TXT, WHITE, a(2)))
            c.circ(520, 302, 44, outline=mix(LINE, WHITE, a(2)), width=4)
            c.text(620, 302, str(people), 54, mix(TXT, WHITE, a(2)), bold=True, anchor="mm")
            c.circ(720, 302, 44, fill=mix(ACCENT, WHITE, a(2)))
    if a(3) > 0:
        c.rr(40, 390, 750, 560, 28, fill=mix(TEAL_L, WHITE, a(3)))
        c.text(72, 416, "Each person", 34, mix(TXT, TEAL_L, 1) if a(3) >= 1 else mix(TXT, WHITE, a(3)))
        c.text(72, 540, f"${each:.2f}", 90, mix(TEAL_D, WHITE, a(3)), bold=True, anchor="ls")
    for r in range(4):
        ar = a(4 + r)
        if ar <= 0: continue
        for col in range(3):
            x = 40 + col * 245; y = 600 + r * 120
            c.rr(x, y, x + 220, y + 100, 24, fill=mix((241, 244, 246), WHITE, ar))
            c.text(x + 110, y + 50, KEYS[r * 3 + col], 44, mix(TXT, WHITE, ar), bold=True, anchor="mm")
    return c.img, m

def bubble_img(text, alpha=1.0):
    """사용자 말풍선(오른쪽 정렬용) — 640단위 안에서 줄바꿈."""
    tmp = Cv(10, 10)
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tmp.tlen(t, 42) > 600 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    tw = max(tmp.tlen(l, 42) for l in lines)
    bw, bh = tw + 68, 58 * len(lines) + 40
    c = Cv(bw, bh)
    c.rr(0, 0, bw, bh, 40, fill=mix(BUBBLE, SCREEN_BG, alpha))
    for i, l in enumerate(lines):
        c.text(34, 20 + i * 58, l, 42, mix(TXT, SCREEN_BG, alpha))
    return c.img, bw, bh

def assistant_line(c, y, text, alpha):
    c.circ(78, y + 24, 24, fill=mix(ACCENT, SCREEN_BG, alpha))
    c.circ(78, y + 24, 9, fill=mix(WHITE, SCREEN_BG, alpha))
    if text: c.text(124, y + 4, text, 36, mix(MUTED, SCREEN_BG, alpha))

_static = {}
def screen_static():
    """화면 바탕 + 위쪽 머리줄 + 아래 입력창 (항상 같음)."""
    if "s" in _static: return _static["s"].copy()
    c = Cv(1000, UNITS_H, bg=SCREEN_BG + (255,))
    hy = 128
    c.line(70, hy, 90, hy - 20, TXT, 7); c.line(70, hy, 90, hy + 20, TXT, 7)       # 뒤로 ‹
    tw = c.tlen("GPT-6", 38)
    c.rr(500 - tw / 2 - 52, hy - 34, 500 + tw / 2 + 30, hy + 34, 34, fill=WHITE, outline=LINE, width=3)
    c.circ(500 - tw / 2 - 22, hy, 11, fill=ACCENT)
    c.text(500 + 4, hy, "GPT-6", 38, TXT, anchor="mm")
    c.line(0, 200, 1000, 200, LINE, 3)
    iy = UNITS_H - 150
    c.rr(50, iy, 950, iy + 104, 52, fill=WHITE, outline=LINE, width=3)
    c.text(100, iy + 52, "Message", 38, MUTED, anchor="lm")
    c.circ(894, iy + 52, 36, fill=ACCENT)
    c.line(894, iy + 70, 894, iy + 34, (12, 20, 22), 7)
    c.line(878, iy + 50, 894, iy + 34, (12, 20, 22), 7); c.line(910, iy + 50, 894, iy + 34, (12, 20, 22), 7)
    _static["s"] = c.img
    return c.img.copy()

def place(layer, im_m, x_u, y_u, alpha=1.0, dy=0.0):
    """카드·말풍선 이미지를 UI 레이어의 (x,y 단위) 위치에 붙임(여백 m 포함)."""
    im, m = im_m
    if alpha <= 0: return
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    layer.alpha_composite(im, (int(round((x_u - m) * PX)), int(round((y_u - m + dy) * PX))))

def place_bubble(layer, text, y_u, alpha=1.0, dy=0.0):
    im, bw, bh = bubble_img(text)
    place(layer, (im, 0), 940 - bw, y_u, alpha, dy + 18 * (1 - alpha))
    return bh

# 화면 속 장면별 내용 — 각 함수는 (레이어, 매개변수, 나타남 정도, 세로 이동)을 받아 그림
def content_hook(L, p, a=1.0, dy=0.0):
    place_bubble(L, "Plan my weekend budget", 270, a * p["bub"], dy)
    assistant_line_layer(L, 430, None, a * p["card"], dy)
    if p["card"] > 0:
        place(L, hook_card(1.0, p["bars"], p["chips"]), 140, 430, a * p["card"], dy + 30 * (1 - p["card"]))

def content_s1(L, p, a=1.0, dy=0.0):
    place_bubble(L, "How did my spending change this year?", 300, a, dy)
    assistant_line_layer(L, 520, "Here's your spending by month:", a * p["card"], dy)
    if p["card"] > 0:
        place(L, chart_card(1.0, p["bars"], p["label"]), 140, 600, a * p["card"], dy + 30 * (1 - p["card"]))

def content_s2(L, p, a=1.0, dy=0.0):
    place_bubble(L, "Plan a 2-night city trip", 760, a, dy)
    assistant_line_layer(L, 900, None, a * p["card"], dy)
    if p["card"] > 0:
        place(L, trip_card(1.0, p["nights"], p["total"], p["tap"]), 140, 900, a * p["card"], dy + 30 * (1 - p["card"]))

def content_s3(L, p, a=1.0, dy=0.0):
    place_bubble(L, "Split an $84 dinner bill", 500, a, dy)
    assistant_line_layer(L, 640, None, a * p["card"], dy)
    if p["card"] > 0:
        place(L, split_card(1.0, p["build"], p["people"], p["each"], p["tap"]), 140, 640, a * p["card"], dy + 30 * (1 - p["card"]))

def content_end(L, p, a=1.0, dy=0.0):
    sc = 0.8
    x = 500 - CW * sc / 2 + 20
    assistant_line_layer(L, 270, None, a, dy)
    place(L, chart_card(sc, 1.0, 1.0), x, 270, a, dy)
    place(L, split_card(sc, 1.0, 4, 21.0, 0), x, 270 + CHART_H * sc + 50, a, dy)

def assistant_line_layer(L, y_u, text, alpha, dy):
    if alpha <= 0: return
    w_u = 900
    c = Cv(w_u, 70)
    assistant_line(c, 0, text, 1.0)
    im = c.img
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    L.alpha_composite(im, (0, int(round((y_u - 4 + dy) * PX))))

CONTENT = {"hook": content_hook, "s1": content_s1, "s2": content_s2, "s3": content_s3, "end": content_end}

_ui_cache = {}
def ui_canvas(items):
    """items = [(장면, 매개변수 dict, 나타남, 세로이동)] → 화면 전체 UI 이미지(RGBA, 불투명)."""
    key = tuple((n, tuple(sorted((k, round(v, 3) if isinstance(v, float) else v) for k, v in p.items())),
                 round(a, 3), round(dy, 2)) for n, p, a, dy in items)
    if key in _ui_cache: return _ui_cache[key]
    base = screen_static()
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for n, p, a, dy in items:
        if a > 0: CONTENT[n](layer, p, a, dy)
    # 머리줄·입력창 아래로 내용이 지나가지 않게 가림
    hdr = int(204 * PX); ftr = int((UNITS_H - 170) * PX)
    layer.paste((0, 0, 0, 0), (0, 0, UW, hdr)); layer.paste((0, 0, 0, 0), (0, ftr, UW, UH))
    base.alpha_composite(layer)
    if len(_ui_cache) > 40: _ui_cache.clear()
    _ui_cache[key] = base
    return base

def composite_screen(area, cam, ui, alpha):
    """UI 이미지를 카메라에 맞춰 휴대폰 화면 자리에 붙임(보이는 부분만 잘라서 확대 — 항상 선명)."""
    if alpha <= 0: return area
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    sx0, sy0 = (SCR[0] - x0) * s, (SCR[1] - y0) * s
    sx1, sy1 = (SCR[2] - x0) * s, (SCR[3] - y0) * s
    vx0, vy0 = max(0, int(math.ceil(sx0))), max(0, int(math.ceil(sy0)))
    vx1, vy1 = min(AREA_W, int(math.floor(sx1))), min(AREA_H, int(math.floor(sy1)))
    if vx1 <= vx0 or vy1 <= vy0: return area
    fx = UW / (sx1 - sx0); fy = UH / (sy1 - sy0)
    box = (max(0.0, (vx0 - sx0) * fx), max(0.0, (vy0 - sy0) * fy),
           min(float(UW), (vx1 - sx0) * fx), min(float(UH), (vy1 - sy0) * fy))
    piece = ui.resize((vx1 - vx0, vy1 - vy0), Image.Resampling.LANCZOS, box=box)
    SS = 2
    m = Image.new("L", ((vx1 - vx0) * SS, (vy1 - vy0) * SS), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle(((sx0 - vx0 + 0.6) * SS, (sy0 - vy0 + 0.6) * SS, (sx1 - vx0 - 0.6) * SS, (sy1 - vy0 - 0.6) * SS),
                         radius=SCR_R * s * SS, fill=int(255 * alpha))
    hx, hy, hr = (HOLE[0] - x0) * s - vx0, (HOLE[1] - y0) * s - vy0, HOLE[2] * s
    md.ellipse(((hx - hr) * SS, (hy - hr) * SS, (hx + hr) * SS, (hy + hr) * SS), fill=0)
    m = m.resize(piece.size, Image.Resampling.LANCZOS)
    area = area.convert("RGBA")
    area.paste(piece.convert("RGB"), (vx0, vy0), m)
    return area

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

def badge_img(n, word="NEW"):
    f = font(FONT_XB, P(30)); txt = f"{word} {n}"; tw = f.getlength(txt)
    f2 = font(FONT_B, P(26)); t2 = " / 3"; tw2 = f2.getlength(t2)
    bw, bh = int(tw + tw2 + P(40)), P(54)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(27), fill=ACCENT + (255,))
    d.text((P(20), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    d.text((P(20) + tw, P(13)), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def tag_img(txt, accent):
    """우측 상단 상태 표시. accent=True면 청록, 아니면 어두운 회색."""
    f = font(FONT_XB, P(28))
    tw = f.getlength(txt)
    bw, bh = int(tw + P(36)), P(50)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if accent:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=ACCENT + (255,))
        col = (12, 20, 22, 255)
    else:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=(20, 22, 24, 215),
                            outline=(255, 255, 255, 150), width=P(2))
        col = (255, 255, 255, 255)
    d.text((P(18), P(9)), txt, font=f, fill=col)
    return im

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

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
SUM_ROWS = ["Answers with charts", "Tap and adjust in the chat", "Small tools, made for you"]

def thumb_from(im_m, crop_u, size):
    """카드 이미지의 일부(단위 좌표 상자)를 썸네일로 — 화면 바탕색 위에."""
    im, m = im_m
    k = im.size[0] / (CW + 2 * m)
    x0, y0, x1, y1 = crop_u
    w, h = x1 - x0, y1 - y0
    asp = size[0] / size[1]
    if w / h > asp:
        nh = w / asp; y0 -= (nh - h) / 2; y1 = y0 + nh
    else:
        nw = h * asp; x0 -= (nw - w) / 2; x1 = x0 + nw
    pad = int(400 * k)
    bg = Image.new("RGBA", (im.size[0] + 2 * pad, im.size[1] + 2 * pad), SCREEN_BG + (255,))
    bg.alpha_composite(im, (pad, pad))
    box = tuple((v + m) * k + pad for v in (x0, y0, x1, y1))
    return bg.convert("RGB").resize(size, Image.Resampling.LANCZOS, box=box)

def sum_thumbs(size):
    t1 = thumb_from(chart_card(1.0, 1.0, 1.0), (30, 130, 770, 640), size)
    t2 = thumb_from(trip_card(1.0, 4, 780, 0), (380, 110, 790, 560), size)
    t3 = thumb_from(split_card(1.0, 1.0, 4, 21.0, 0), (20, 250, 770, 580), size)
    return [t1, t2, t3]

def make_card():
    bg = view("on", (1024, 1012, 1400)).filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "3 new things", "GPT-6 can do"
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

# ---------------- 카메라 위치 (원본 2048 좌표: 중심 x, 중심 y, 보이는 높이) ----------------
FULL = (1024, 1024, 2048)
FULL_PUSH = (1024, 1018, 1880)
PHONE = (1024, 1012, 1400)
def cam_on_units(uy0, uy1, h, top_px=100):
    """화면 UI의 세로 범위(단위)가 영상 영역 위쪽(top_px부터)에 오도록 — 아래쪽 자막과 겹치지 않게."""
    s = AREA_W / (h * ASP)
    y0 = u2src(0, uy0)[1] - top_px / s
    return (SCR[0] + SW / 2, y0 + h / 2, h)
HOOK_CAM = cam_on_units(250, 1100, 800, 110)
S1_CAM = cam_on_units(290, 1280, 820)
S2_CAM = cam_on_units(740, 1640, 800)
S3_CAM = cam_on_units(490, 1780, 1080, 80)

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
    tags = {k: tag_img(t, a) for k, t, a in [("gpt", "GPT-6", False), ("chart", "CHART", True),
                                              ("tap", "TAP", True), ("tool", "TOOL", True)]}
    cap_cache = {}
    MV = 1.1

    def L(seg, i): return segs[seg]["lines"][i]
    def l2(seg): return L(seg, 1)["start"]

    def cam_at(seg, t):
        Sg = segs[seg]; t0, t1 = Sg["start"], Sg["end"]
        if seg == "hook":     # 꺼진 휴대폰 전체 → 화면이 켜지면 답변 쪽으로 확대
            if t < 0.9: return lerp_cam(FULL, FULL_PUSH, t / 0.9)
            if t < 2.0: return lerp_cam(FULL_PUSH, HOOK_CAM, ease((t - 0.9) / 1.1))
            return lerp_cam(HOOK_CAM, (HOOK_CAM[0], HOOK_CAM[1], HOOK_CAM[2] * 0.95), (t - 2.0) / max(0.01, t1 - 2.0))
        prev = {"s1": ("hook", S1_CAM), "s2": ("s1", S2_CAM), "s3": ("s2", S3_CAM)}
        if seg in prev:
            ps, target = prev[seg]
            a = cam_at(ps, segs[ps]["end"])
            if t < t0 + MV: return lerp_cam(a, target, ease((t - t0) / MV))
            return lerp_cam(target, (target[0], target[1], target[2] * 0.93), (t - t0 - MV) / max(0.01, t1 - t0 - MV))
        if seg in ("end", "cta"):
            t0e, t1e = segs["end"]["start"], segs["cta"]["end"]
            return lerp_cam(PHONE, (PHONE[0], PHONE[1], PHONE[2] * 0.92), (t - t0e) / (t1e - t0e))
        return PHONE

    # 장면별 화면 속 상태(시간 → 매개변수)
    def p_hook(t):
        return {"bub": ease((t - 0.85) / 0.25), "card": ease((t - 1.15) / 0.3),
                "bars": clamp01((t - 1.35) / 0.9), "chips": ease((t - 1.9) / 0.3)}
    def p_s1(t):
        t0 = segs["s1"]["start"]
        return {"card": ease((t - (t0 + 0.55)) / 0.3), "bars": clamp01((t - (t0 + 0.9)) / 1.3),
                "label": ease((t - (l2("s1") + 0.25)) / 0.3)}
    def taps_s2():
        a = l2("s2") + 0.15
        return [a, a + 0.75]
    def p_s2(t):
        t0 = segs["s2"]["start"]
        tp = taps_s2()
        nights, total, tap = 2, 420.0, 0.0
        for j, tt in enumerate(tp):
            if t >= tt:
                tap = (t - tt) / 0.55 if t < tt + 0.55 else 0.0
            if t >= tt + 0.12: nights = 3 + j
            k = ease((t - (tt + 0.12)) / 0.35)
            if k > 0: total = 420 + 180 * j + 180 * k
        return {"card": ease((t - (t0 + 0.55)) / 0.3), "nights": nights, "total": float(round(total)), "tap": round(tap, 3)}
    def p_s3(t):
        t0 = segs["s3"]["start"]
        tt = l2("s3") + 0.2
        tap = (t - tt) / 0.55 if tt <= t < tt + 0.55 else 0.0
        people = 4 if t >= tt + 0.12 else 3
        k = ease((t - (tt + 0.12)) / 0.35)
        each = 28.0 - 7.0 * k
        return {"card": ease((t - (t0 + 0.5)) / 0.25), "build": clamp01((t - (t0 + 0.6)) / 1.6),
                "people": people, "each": round(each, 2), "tap": round(tap, 3)}
    PFUN = {"hook": p_hook, "s1": p_s1, "s2": p_s2, "s3": p_s3}

    def ui_items(seg, t):
        """그 시점 화면 속 내용 — 장면이 바뀔 때는 앞 장면이 위로 밀려 사라지고 새 장면이 아래에서 올라옴."""
        if seg == "hook": return [("hook", p_hook(t), 1.0, 0.0)]
        if seg in ("end", "cta"): return [("end", {}, 1.0, 0.0)]
        prev = {"s1": "hook", "s2": "s1", "s3": "s2"}[seg]
        t0 = segs[seg]["start"]
        k = ease((t - (t0 + 0.15)) / 0.5)
        items = []
        if k < 1: items.append((prev, PFUN[prev](segs[prev]["end"] - 1e-3), 1 - k, -90 * k))
        if k > 0: items.append((seg, PFUN[seg](t), k, 90 * (1 - k)))
        return items

    def scene(seg, t):
        """세그먼트별 영상 영역(배지·태그 포함, 자막 제외)."""
        Sg = segs[seg]; t0 = Sg["start"]; cam = cam_at(seg, t)
        if seg == "hook":
            k_on = ease((t - 0.35) / 0.5)
            fr = blend(view("base", cam), view("on", cam), k_on)
            fr = composite_screen(fr, cam, ui_canvas(ui_items(seg, t)), k_on)
            over = [(tags["gpt"], ease((t - 1.0) / 0.25) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3)))]
        else:
            fr = composite_screen(view("on", cam), cam, ui_canvas(ui_items(seg, t)), 1.0)
            key = {"s1": "chart", "s2": "tap", "s3": "tool"}.get(seg)
            over = []
            if key:
                over.append((tags[key], ease((t - (t0 + MV - 0.2)) / 0.25) * (1 - ease((t - (Sg["end"] - 0.35)) / 0.3))))
        fr = fr.convert("RGBA")
        for im, a in over:
            paste_alpha(fr, im, (AREA_W - P(26) - im.size[0], P(28)), a)
        return fr

    def caption_for(t):
        out = []
        for seg in ORDER:
            Sg = segs[seg]
            if not (Sg["start"] <= t < Sg["end"]) or seg == "sum": continue
            LL = Sg["lines"]
            if seg == "hook" and HOOK_STACK:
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
        else:  # end, cta: 휴대폰 전체 — 차트 카드 + 더치페이 계산기 카드
            cam = cam_at("end", t)
            area = composite_screen(view("on", cam), cam, ui_canvas(ui_items("end", t)), 1.0).convert("RGBA")
            ck = ease((t - segs["end"]["start"]) / 0.5)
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
            if sg == "hook" and HOOK_STACK:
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
