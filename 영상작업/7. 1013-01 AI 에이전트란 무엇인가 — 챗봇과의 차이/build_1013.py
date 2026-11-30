# -*- coding: utf-8 -*-
"""
build_1013.py — LUMIVANI 숏폼 1013-01 「AI 에이전트란 무엇인가 — 챗봇과의 차이」 조립 스크립트
(build_1012.py 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: '개념 비교형' (DIFFERENCE 1·2·3)
  - 책상 위 모니터 한 장면(같은 위치의 2장: base 꺼진 화면 / on 켜진 흰 화면)
  - 모니터 화면을 좌우 2칸으로 나눠 같은 상황(팀 회의 잡기)을 비교 — 왼쪽 CHATBOT / 오른쪽 AI AGENT
    화면 속 내용은 이 스크립트가 영상 해상도로 직접 그림(AI 이미지 찐빠 없음, 특정 서비스 화면·로고 아님)
  - 훅: 꺼진 모니터 → 화면 켜짐 → 왼쪽은 답 말풍선 하나, 오른쪽은 계획 3줄에 체크가 차례로 켜짐(결과 먼저)
  - DIFFERENCE 1: 질문 1개→답 1개  /  GOAL 카드 아래 계획 3줄이 한 줄씩
  - DIFFERENCE 2: 대화창 안에서만 답  /  도구 타일(Calendar·Email·Files)이 차례로 켜짐
  - DIFFERENCE 3: 답한 뒤 입력을 기다림  /  계획에 체크가 하나씩 + 진행 막대
  - 말하는 쪽은 밝게·테두리, 반대쪽은 살짝 어둡게. 칸 아래 태그로 한 단어 요약
  - 요약 카드 체크리스트 → 엔딩(확인 카드: Review before sending) → 저장 유도
레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
  — 그래픽 수치는 720 기준으로 적고 P()로 환산, 이미지 좌표는 2048(원본) 기준
  — 화면 UI는 '화면 폭 = 1000단위' 좌표로 적고 UW(1600px) 캔버스에 그린 뒤 카메라에 맞춰 붙임
오디오: 나레이션 Kokoro af_heart(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python build_1013.py  (같은 폴더에 1013-01_base.png·1013-01_on.png, *bgm.mp3, LUMIVANI_background.png,
        Inter 폰트(윈도우 설치 또는 같은 폴더), kokoro 모델은 ../kokoro 폴더)
미리보기: PREVIEW="1.0,6.3" python build_1013.py → preview 폴더에 그 시점 프레임만 저장
※ 로고·BGM 파일이 없으면 검토용으로 임시 로고 바·BGM 없이 만듦(경고 출력)
"""
import os, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1013-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)    # 영상 영역 y=450~1608
AREA_W = W
FPS = 30
TITLE = "CHATBOT VS AI AGENT|3 KEY DIFFERENCES"
ACCENT = (64, 205, 190)         # 루미바니 로고 청록 계열
def _find_font(name):
    for d in [HERE, "/usr/share/fonts/opentype/inter", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 스크립트와 같은 폴더에 두세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
TTS = os.environ.get("TTS", "kokoro")
if TTS == "kokoro":     # kokoro가 안 깔린 PC면 Aria(edge-tts)로 전환을 시도(2026-10 현재 edge-tts는 403 오류가 날 수 있음)
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        print("kokoro_onnx 없음 → python -m pip install kokoro-onnx soundfile 로 설치하세요. (TTS=edge로 진행을 시도합니다)")
        TTS = "edge"
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65
# 훅 자막: True면 둘째 문장을 첫 줄 밑에 이어 붙임(두 문장이 모두 짧을 때만), False면 문장마다 따로 교체
HOOK_STACK = False
BGM_BELOW_DB = 12.0
BGM_START = 0.0                  # Mixkit 「Driving Ambition」 — 곡 처음부터

# ---------------- 이미지 로드 ----------------
SRC = 2048
UIR = (384, 669, 1670, 1402)     # 화면 UI를 붙이는 상자(원본 2048 기준) — 켜진 화면보다 2px 넓게, 가장자리는 화면 마스크가 정함
MON_IN = (372, 659, 1682, 1425)  # 모니터 테두리 안쪽 — 이 안에서 '밝은 곳'이 화면
MON_BOX = (296, 583, 1758, 1492) # 모니터 주변(켜진 화면 빛 포함) — 이 안만 on 이미지 사용
CHIN_Y = 1442                    # 모니터 아래 테두리 끝(태그를 그 밑에 붙임)
STAR = (1928, 1928, 36)          # base 오른쪽 아래 ✦ 표시(중심 x, y, 반지름)

def _clone_patch(img, cx, cy, r, dx):
    """✦ 자리를 옆(dx만큼 떨어진 곳)의 같은 나뭇결로 덮음 — 가장자리는 부드럽게, 밝기는 주변에 맞춤."""
    R = r + 14
    ys, xs = np.mgrid[cy - R:cy + R, cx - R:cx + R]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((r + 12 - d) / 12, 0, 1)[..., None]
    dst = img[cy - R:cy + R, cx - R:cx + R].astype(np.float32)
    src = img[cy - R:cy + R, cx - R + dx:cx + R + dx].astype(np.float32)
    ring = (d > r + 2) & (d < r + 12)
    src = src + (dst[ring].mean(axis=0) - src[ring].mean(axis=0))
    img[cy - R:cy + R, cx - R:cx + R] = np.clip(src * a + dst * (1 - a), 0, 255).astype(np.uint8)
    return img

def load_images():
    import cv2
    def rd(k):
        im = Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB")
        if im.size != (SRC, SRC): im = im.resize((SRC, SRC), Image.Resampling.LANCZOS)
        return np.asarray(im).copy()
    base, on = rd("base"), rd("on")
    base = _clone_patch(base, STAR[0], STAR[1], STAR[2], -110)
    # 벽·책상·소품은 모두 base를 쓰고, 모니터 주변만 on으로 → 화면이 켜져도 책상 결이 흔들리지 않고 on의 ✦도 안 쓰임
    m = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = MON_BOX
    m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    on_c = (on * m + base * (1 - m)).astype(np.uint8)
    # 화면 마스크: 모니터 테두리 안쪽에서 켜진(밝은) 부분만 → UI가 테두리를 침범하지 않음
    lum = on.astype(np.float32).mean(axis=2)
    sm = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = MON_IN
    sm[y0:y1, x0:x1] = (lum[y0:y1, x0:x1] > 120) * 255.0
    sm = cv2.GaussianBlur(sm, (0, 0), 1.0)
    return {"base": Image.fromarray(base), "on": Image.fromarray(on_c)}, Image.fromarray(sm.astype(np.uint8), "L")

IMG, SCRMASK = load_images()

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("A chatbot answers. An AI agent acts.", "A chatbot *answers*. An AI agent *acts*."),
              ("Here are 3 key differences.", "Here are *3 key differences*.")],
    "s1":    [("First, a chatbot answers one question at a time.", "A chatbot answers *one question* at a time."),
              ("An agent takes a goal and plans the steps.", "An agent takes *a goal* and *plans the steps*.")],
    "s2":    [("Second, a chatbot replies in the chat.", "A chatbot replies *in the chat*."),
              ("An agent can use tools, like email and calendar.", "An agent can *use tools*, like email and calendar.")],
    "s3":    [("Third, a chatbot stops after each reply.", "A chatbot *stops* after each reply."),
              ("An agent can keep working, step by step.", "An agent can *keep working*, step by step.")],
    "sum":   [("A goal.", None), ("Tools.", None), ("Many steps.", None)],
    "end":   [("Agents can still make mistakes, so check their work.",
               "Agents can still *make mistakes*, so *check their work*.")],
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

SW, SH = UIR[2] - UIR[0], UIR[3] - UIR[1]   # 화면 크기(원본 px)
def cam_screen(frac, top_px):
    """모니터 화면이 영상 영역 폭의 frac만큼 차고, 화면 윗변이 top_px에 오도록 — 아래쪽 자막과 겹치지 않게."""
    vw = SW / frac
    h = vw / ASP
    s = AREA_W / vw
    y0 = UIR[1] - top_px / s
    return ((UIR[0] + UIR[2]) / 2, y0 + h / 2, h)
FULL = (1024, 1024, 2048)
FULL_PUSH = (1024, 1030, 1900)
HOOK_A, HOOK_B = cam_screen(0.88, 170), cam_screen(0.915, 162)
D_A, D_B = cam_screen(0.94, 150), cam_screen(0.975, 150)
END_A, END_B = cam_screen(0.86, 124), cam_screen(0.90, 118)   # 엔딩 자막이 3줄이라 모니터를 위로 — 태그와 자막이 안 겹치게

# ---------------- 화면 UI (화면 폭 = 1000단위) ----------------
UW = 1600                                   # UI 캔버스 폭(px)
UH = int(round(UW * SH / SW))               # UI 캔버스 높이(px)
PX = UW / 1000                              # 1단위 = PX 캔버스 px
UNITS_H = UH / PX                           # 화면 높이(단위) ≈ 570

SCREEN_BG = (240, 243, 245)
TXT = (28, 33, 38)
MUTED = (122, 131, 140)
LINE = (220, 226, 230)
SOFT = (240, 243, 245)        # 연한 회색 칸(봇 말풍선·꺼진 타일)
USERB = (52, 60, 68)          # 사용자 말풍선(어두운 색 + 흰 글자)
TEAL_D = (18, 138, 126)       # 흰 바탕 위 글자용 진한 청록
TEAL_L = (226, 246, 243)
GRAYBAR = (196, 204, 211)
WHITE = (255, 255, 255)
INK = (12, 20, 22)            # 청록 위 글자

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
    """단위 좌표로 그리는 RGBA 캔버스 (1단위 = k px)."""
    def __init__(self, w_u, h_u, k=PX, bg=(0, 0, 0, 0)):
        self.k = k
        self.img = Image.new("RGBA", (int(round(w_u * k)), int(round(h_u * k))), bg)
        self.d = ImageDraw.Draw(self.img)
    def p(self, v): return v * self.k
    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), radius=self.p(r),
                                 fill=fill, outline=outline, width=max(0, int(round(self.p(width)))))
    def circ(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), fill=fill, outline=outline,
                       width=max(0, int(round(self.p(width)))))
    def text(self, x, y, s, size, fill, bold=False, anchor="la"):
        self.d.text((self.p(x), self.p(y)), s, font=F(FONT_XB if bold else FONT_B, self.p(size)), fill=fill, anchor=anchor)
    def tlen(self, s, size, bold=False):
        return F(FONT_XB if bold else FONT_B, self.p(size)).getlength(s) / self.k
    def line(self, pts, fill, width):
        self.d.line([(self.p(x), self.p(y)) for x, y in pts], fill=fill, width=max(1, int(round(self.p(width)))), joint="curve")

# --- 작은 그림 요소(일반 아이콘 — 특정 서비스 로고 아님) ---
def icon_calendar(c, cx, cy, s, col):
    w, h = s * 1.0, s * 0.86
    top = cy - h / 2 + s * 0.08
    c.rr(cx - w / 2, top, cx + w / 2, cy + h / 2 + s * 0.08, s * 0.16, outline=col, width=s * 0.11)
    c.line([(cx - w / 2 + s * 0.06, top + s * 0.3), (cx + w / 2 - s * 0.06, top + s * 0.3)], col, s * 0.1)
    for dx in (-0.24, 0.24):
        c.line([(cx + s * dx, top - s * 0.12), (cx + s * dx, top + s * 0.1)], col, s * 0.11)
    for dx in (-0.24, 0.02):
        c.rr(cx + s * dx, top + s * 0.46, cx + s * dx + s * 0.2, top + s * 0.66, s * 0.04, fill=col)

def icon_mail(c, cx, cy, s, col):
    w, h = s * 1.1, s * 0.78
    c.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, s * 0.14, outline=col, width=s * 0.11)
    c.line([(cx - w / 2 + s * 0.1, cy - h / 2 + s * 0.14), (cx, cy + s * 0.08), (cx + w / 2 - s * 0.1, cy - h / 2 + s * 0.14)], col, s * 0.1)

def icon_file(c, cx, cy, s, col):
    w, h = s * 0.8, s * 1.0
    c.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, s * 0.12, outline=col, width=s * 0.11)
    for i, k in enumerate((0.9, 0.9, 0.55)):
        y = cy - h * 0.22 + i * h * 0.22
        c.line([(cx - w * 0.26, y), (cx - w * 0.26 + w * 0.52 * k, y)], col, s * 0.09)

def check_mark(c, cx, cy, r, col):
    c.line([(cx - 0.44 * r, cy + 0.03 * r), (cx - 0.12 * r, cy + 0.36 * r), (cx + 0.46 * r, cy - 0.32 * r)], col, 0.26 * r)

def step_circle(c, cx, cy, r, n, k, bg, a=1.0):
    """번호 원(k=0) → 청록 체크 원(k=1). a는 나타남 정도."""
    if k <= 0:
        c.circ(cx, cy, r, fill=bg, outline=mix(GRAYBAR, bg, a), width=r * 0.17)
        c.text(cx, cy, str(n), r * 1.15, mix(MUTED, bg, a), bold=True, anchor="mm")
    else:
        rr_ = r * (1 + 0.16 * math.sin(math.pi * clamp01(k)))
        c.circ(cx, cy, rr_, fill=mix(ACCENT, bg, a * (0.35 + 0.65 * k)))
        if k > 0.35: check_mark(c, cx, cy, rr_, mix(INK, ACCENT, clamp01((k - 0.35) / 0.4)))

TOOLS = [("Calendar", icon_calendar), ("Email", icon_mail), ("Files", icon_file)]
def tool_tile(c, x, y, w, h, i, appear, lit, bg=WHITE):
    name, icon = TOOLS[i]
    bump = 0.05 * math.sin(math.pi * clamp01(lit)) if 0 < lit < 1 else 0.0
    gx, gy = w * bump / 2, h * bump / 2
    fill = mix(mix(ACCENT, SOFT, lit), bg, appear)
    col = mix(mix(INK, MUTED, lit), bg, appear)
    c.rr(x - gx, y - gy, x + w + gx, y + h + gy, 16, fill=fill)
    icon(c, x + w / 2, y + h * 0.36, 30, col)
    c.text(x + w / 2, y + h * 0.78, name, 21, col, bold=True, anchor="mm")

PAD, GAP = 12, 12
LP = (PAD, PAD, 500 - GAP / 2, UNITS_H - PAD)            # 왼쪽 칸(CHATBOT)
RP = (500 + GAP / 2, PAD, 1000 - PAD, UNITS_H - PAD)     # 오른쪽 칸(AI AGENT)
Q_TXT, A_TXT = "When can we meet?", "Try Tuesday at 2 PM."
GOAL_TXT = "Set up the team meeting"
STEPS = ["Check calendars", "Pick a time", "Draft invites"]
ROW_Y0, ROW_DY, ROW_H = 192, 58, 50
TILE_Y, TILE_H = 374, 84
PROG_Y = 478

def panel_frame(c, box, label, dot, hl, hl_col):
    x0, y0, x1, y1 = box
    c.rr(x0, y0, x1, y1, 18, fill=WHITE, outline=mix(hl_col, LINE, hl), width=2.5 + 3.0 * hl)
    c.circ(x0 + 34, y0 + 33, 10, fill=dot)
    c.text(x0 + 56, y0 + 34, label, 30, TXT, bold=True, anchor="lm")
    c.line([(x0 + 3, y0 + 66), (x1 - 3, y0 + 66)], LINE, 2.5)

def dim_panel(c, box, k):
    if k <= 0: return
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((c.p(box[0]), c.p(box[1]), c.p(box[2]), c.p(box[3])), radius=c.p(18),
                                         fill=(16, 20, 24, int(255 * 0.52 * k)))
    c.img.alpha_composite(ov)

def draw_left(c, st):
    x0, y0, x1, y1 = LP
    panel_frame(c, LP, "CHATBOT", GRAYBAR, st["l_hl"], TXT)
    a = st["l_q"]
    if a > 0:      # 사용자 질문(오른쪽 정렬)
        bw = c.tlen(Q_TXT, 33) + 56; by = 96 + 12 * (1 - a)
        c.rr(x1 - 22 - bw, by, x1 - 22, by + 64, 30, fill=mix(USERB, WHITE, a))
        c.text(x1 - 22 - bw + 28, by + 33, Q_TXT, 33, WHITE, anchor="lm")
    a = st["l_a"]
    if a > 0:      # 챗봇 답(왼쪽 정렬)
        bw = c.tlen(A_TXT, 33) + 56; by = 176 + 12 * (1 - a)
        c.rr(x0 + 22, by, x0 + 22 + bw, by + 64, 30, fill=mix(SOFT, WHITE, a))
        c.text(x0 + 22 + 28, by + 33, A_TXT, 33, mix(TXT, WHITE, a), anchor="lm")
    a = st["l_wait"]
    if a > 0:      # 다음 질문을 기다리는 표시
        for i in range(3):
            c.circ(x0 + 40 + i * 20, 276, 5.5, fill=mix(GRAYBAR, WHITE, a))
        c.text(x0 + 100, 277, "Waiting for your next message", 23, mix(MUTED, WHITE, a), anchor="lm")
    iy = y1 - 76   # 입력창
    c.rr(x0 + 20, iy, x1 - 20, iy + 58, 29, fill=WHITE, outline=LINE, width=2.5)
    c.text(x0 + 52, iy + 30, "Message", 25, MUTED, anchor="lm")
    c.circ(x1 - 50, iy + 29, 20, fill=GRAYBAR)
    c.line([(x1 - 50, iy + 39), (x1 - 50, iy + 20)], WHITE, 4.5)
    c.line([(x1 - 59, iy + 28), (x1 - 50, iy + 19), (x1 - 41, iy + 28)], WHITE, 4.5)
    if st["l_caret"] > 0:
        c.line([(x0 + 42, iy + 15), (x0 + 42, iy + 43)], mix(TXT, WHITE, st["l_caret"]), 3.5)
    dim_panel(c, LP, st["l_dim"])

def draw_right(c, st):
    x0, y0, x1, y1 = RP
    panel_frame(c, RP, "AI AGENT", ACCENT, st["r_hl"], ACCENT)
    a = st["r_goal"]
    if a > 0:      # 목표 카드
        gy = 92 + 12 * (1 - a)
        c.rr(x0 + 18, gy, x1 - 18, gy + 84, 16, fill=mix(TEAL_L, WHITE, a))
        c.text(x0 + 38, gy + 12, "GOAL", 21, mix(TEAL_D, WHITE, a), bold=True)
        c.text(x0 + 38, gy + 40, GOAL_TXT, 30, mix(TXT, WHITE, a))
    for i, name in enumerate(STEPS):     # 계획 3줄
        a = st["r_rows"][i]
        if a <= 0: continue
        ry = ROW_Y0 + i * ROW_DY + 10 * (1 - a)
        k = st["r_chk"][i]
        c.rr(x0 + 18, ry, x1 - 18, ry + ROW_H, 14, fill=mix(mix(TEAL_L, SOFT, 0.55 * k), WHITE, a))
        rowbg = mix(mix(TEAL_L, SOFT, 0.55 * k), WHITE, a)
        step_circle(c, x0 + 50, ry + ROW_H / 2, 16, i + 1, k, rowbg, a)
        c.text(x0 + 80, ry + ROW_H / 2 + 1, name, 30, mix(TXT, rowbg, a), anchor="lm")
    low = 1 - ease(st["r_review"] * 2)   # 확인 카드가 나오면 타일·진행 막대는 사라짐
    a = st["r_tools"] * low
    if a > 0:      # 도구 타일
        tw = (x1 - x0 - 36 - 24) / 3
        for i in range(3):
            tool_tile(c, x0 + 18 + i * (tw + 12), TILE_Y + 10 * (1 - st["r_tools"]), tw, TILE_H, i, a, st["r_lit"][i])
    a = st["r_prog"] * low
    if a > 0:      # 진행 막대 + 상태
        c.rr(x0 + 18, PROG_Y, x1 - 18, PROG_Y + 12, 6, fill=mix(LINE, WHITE, a))
        pv = st["r_pval"]
        if pv > 0.01:
            c.rr(x0 + 18, PROG_Y, x0 + 18 + (x1 - x0 - 36) * pv, PROG_Y + 12, 6, fill=mix(ACCENT, WHITE, a))
        d = st["r_done"]
        if d < 1: c.text(x0 + 20, PROG_Y + 24, "Working…", 24, mix(MUTED, WHITE, a * (1 - d)))
        if d > 0: c.text(x0 + 20, PROG_Y + 24, "3 steps done", 24, mix(TEAL_D, WHITE, a * d), bold=True)
    a = ease(st["r_review"] * 2 - 1)
    if a > 0:      # 확인 카드(사람이 확인)
        cy0 = 374 + 10 * (1 - a)
        c.rr(x0 + 18, cy0, x1 - 18, cy0 + 172, 18, fill=WHITE, outline=mix(ACCENT, WHITE, a), width=4)
        c.text(x0 + 40, cy0 + 18, "REVIEW BEFORE SENDING", 21, mix(TEAL_D, WHITE, a), bold=True)
        c.text(x0 + 40, cy0 + 52, "Team meeting · Tue 2:00 PM", 27, mix(TXT, WHITE, a))
        by = cy0 + 104
        c.rr(x0 + 40, by, x0 + 40 + 170, by + 48, 24, fill=mix(ACCENT, WHITE, a))
        c.text(x0 + 40 + 85, by + 25, "Approve", 25, mix(INK, WHITE, a), bold=True, anchor="mm")
        c.rr(x0 + 224, by, x0 + 224 + 110, by + 48, 24, fill=WHITE, outline=mix(GRAYBAR, WHITE, a), width=3)
        c.text(x0 + 224 + 55, by + 25, "Edit", 25, mix(TXT, WHITE, a), bold=True, anchor="mm")
    dim_panel(c, RP, st["r_dim"])

ST0 = {"l_q": 0.0, "l_a": 0.0, "l_wait": 0.0, "l_caret": 0.0, "l_dim": 0.0, "l_hl": 0.0,
       "r_goal": 0.0, "r_rows": (0.0, 0.0, 0.0), "r_chk": (0.0, 0.0, 0.0), "r_tools": 0.0, "r_lit": (0.0, 0.0, 0.0),
       "r_prog": 0.0, "r_pval": 0.0, "r_done": 0.0, "r_review": 0.0, "r_dim": 0.0, "r_hl": 0.0}

_ui_cache = {}
def ui_canvas(st):
    """상태(dict) → 화면 전체 UI 이미지(RGB)."""
    key = tuple((k, tuple(round(x, 3) for x in v) if isinstance(v, tuple) else round(v, 3)) for k, v in sorted(st.items()))
    if key in _ui_cache: return _ui_cache[key]
    c = Cv(1000, UNITS_H, bg=SCREEN_BG + (255,))
    draw_left(c, st); draw_right(c, st)
    im = c.img.convert("RGB")
    if len(_ui_cache) > 48: _ui_cache.clear()
    _ui_cache[key] = im
    return im

def composite_screen(area, cam, ui, alpha):
    """UI 이미지를 카메라에 맞춰 모니터 화면 자리에 붙임(보이는 부분만 잘라서 확대 — 항상 선명). 가장자리는 화면 마스크."""
    if alpha <= 0: return area
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    sx0, sy0 = (UIR[0] - x0) * s, (UIR[1] - y0) * s
    sx1, sy1 = (UIR[2] - x0) * s, (UIR[3] - y0) * s
    vx0, vy0 = max(0, int(math.floor(sx0))), max(0, int(math.floor(sy0)))
    vx1, vy1 = min(AREA_W, int(math.ceil(sx1))), min(AREA_H, int(math.ceil(sy1)))
    if vx1 <= vx0 or vy1 <= vy0: return area
    fx = UW / (sx1 - sx0); fy = UH / (sy1 - sy0)
    box = (max(0.0, (vx0 - sx0) * fx), max(0.0, (vy0 - sy0) * fy),
           min(float(UW), (vx1 - sx0) * fx), min(float(UH), (vy1 - sy0) * fy))
    piece = ui.resize((vx1 - vx0, vy1 - vy0), Image.Resampling.LANCZOS, box=box)
    m = SCRMASK.resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=(x0, y0, x1, y1)).crop((vx0, vy0, vx1, vy1))
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    area = area.convert("RGB")
    area.paste(piece, (vx0, vy0), m)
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

def badge_img(n, word="DIFFERENCE"):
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
    """칸 아래 한 단어 요약. accent=True면 청록(AI AGENT 쪽), 아니면 어두운 회색(CHATBOT 쪽)."""
    f = font(FONT_XB, P(28))
    tw = f.getlength(txt)
    bw, bh = int(tw + P(36)), P(50)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if accent:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=ACCENT + (255,))
        col = (12, 20, 22, 255)
    else:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=(20, 22, 24, 225),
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
SUM_ROWS = ["Takes a goal, plans the steps", "Uses tools, not just chat", "Keeps working, step by step"]

def sum_thumbs(size):
    """요약 카드 썸네일 3개 — 작은 크기에서도 읽히게 따로 그림(184x138 단위)."""
    k = size[0] / 184
    out = []
    c = Cv(184, 138, k, WHITE + (255,))            # 1 목표 + 계획 3줄
    c.rr(12, 12, 172, 46, 9, fill=TEAL_L); c.text(22, 29, "GOAL", 17, TEAL_D, bold=True, anchor="lm")
    for i in range(3):
        y = 58 + i * 25
        c.rr(12, y, 172, y + 20, 7, fill=SOFT)
        c.circ(25, y + 10, 6.5, fill=WHITE, outline=GRAYBAR, width=1.6)
        c.rr(40, y + 7, 40 + (112, 84, 100)[i], y + 13, 3, fill=GRAYBAR)
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))            # 2 도구 타일
    for i, (x, lit) in enumerate(((14, 1.0), (98, 1.0))):
        c.rr(x, 24, x + 72, 114, 13, fill=ACCENT)
        TOOLS[i][1](c, x + 36, 58, 30, INK)
        c.text(x + 36, 96, TOOLS[i][0], 14, INK, bold=True, anchor="mm")
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))            # 3 체크 3개 + 진행 막대
    c.rr(36, 53, 148, 59, 3, fill=ACCENT)
    for i in range(3):
        cx = 36 + i * 56
        c.circ(cx, 56, 19, fill=ACCENT); check_mark(c, cx, 56, 19, INK)
    c.rr(22, 100, 162, 110, 5, fill=ACCENT)
    out.append(c.img.convert("RGB"))
    return [t.resize(size, Image.Resampling.LANCZOS) if t.size != size else t for t in out]

def make_card(bg_src):
    bg = bg_src.filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "Chatbot vs AI agent", "3 key differences"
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
    chk = check_img()
    badges = {s: badge_img(n) for n, s in [(1, "s1"), (2, "s2"), (3, "s3")]}
    TAGS = {"s1": ("1 QUESTION", "GOAL → PLAN"), "s2": ("CHAT ONLY", "USES TOOLS"), "s3": ("STOPS", "KEEPS WORKING")}
    tags = {(s, side): tag_img(t, side == "R") for s, pair in TAGS.items() for side, t in zip("LR", pair)}
    tags[("end", "R")] = tag_img("YOU CHECK", True)
    cap_cache = {}
    MV = 1.1

    def L(seg, i): return segs[seg]["lines"][i]
    def l1(seg): return L(seg, 0)["start"]
    def l2(seg): return L(seg, 1)["start"]

    def cam_at(seg, t):
        Sg = segs[seg]; t0, t1 = Sg["start"], Sg["end"]
        if seg == "hook":     # 꺼진 모니터 전체 → 화면이 켜지면 모니터로 확대
            if t < 0.9: return lerp_cam(FULL, FULL_PUSH, t / 0.9)
            if t < 2.0: return lerp_cam(FULL_PUSH, HOOK_A, ease((t - 0.9) / 1.1))
            return lerp_cam(HOOK_A, HOOK_B, (t - 2.0) / max(0.01, t1 - 2.0))
        prev = {"s1": "hook", "s2": "s1", "s3": "s2"}
        if seg in prev:       # 구간이 바뀔 때 살짝 물러났다가 다시 천천히 다가감(전환은 움직이는 중에)
            a = cam_at(prev[seg], segs[prev[seg]]["end"])
            if t < t0 + MV: return lerp_cam(a, D_A, ease((t - t0) / MV))
            return lerp_cam(D_A, D_B, (t - t0 - MV) / max(0.01, t1 - t0 - MV))
        if seg in ("end", "cta"):
            t0e, t1e = segs["end"]["start"], segs["cta"]["end"]
            return lerp_cam(END_A, END_B, (t - t0e) / (t1e - t0e))
        return D_B

    def state_at(t):
        """그 시점 화면 속 상태 — 훅은 '결과 먼저', DIFFERENCE 1부터는 같은 일을 단계별로 다시 보여줌."""
        st = dict(ST0)
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        if seg == "hook":
            st["l_q"] = ease((t - 0.90) / 0.22); st["l_a"] = ease((t - 1.35) / 0.25)
            st["r_goal"] = ease((t - 1.00) / 0.22)
            st["r_rows"] = tuple(ease((t - (1.25 + 0.15 * i)) / 0.2) for i in range(3))
            st["r_chk"] = tuple(ease((t - (1.95 + 0.35 * i)) / 0.25) for i in range(3))
            return st
        st["l_q"] = st["l_a"] = st["r_goal"] = 1.0
        a = l1("s1")          # DIFFERENCE 1 첫 문장: 질문 → 답이 다시 나타남
        if t < l2("s1"):
            st["l_q"] = ease((t - (a + 0.15)) / 0.22); st["l_a"] = ease((t - (a + 0.95)) / 0.25)
        a = l2("s1") + 0.70   # 둘째 문장: 계획 3줄이 한 줄씩
        st["r_rows"] = tuple(ease((t - (a + 0.40 * i)) / 0.25) for i in range(3))
        b = l2("s2") + 0.20   # DIFFERENCE 2 둘째 문장: 도구 타일이 나타나 차례로 켜짐
        st["r_tools"] = ease((t - b) / 0.3)
        st["r_lit"] = tuple(ease((t - (b + 0.70 + 0.60 * i)) / 0.28) for i in range(3))
        w = l1("s3") + 0.50   # DIFFERENCE 3 첫 문장: 챗봇은 다음 질문을 기다림
        st["l_wait"] = ease((t - w) / 0.3)
        if t >= w: st["l_caret"] = 1.0 if int((t - w) * 2.4) % 2 == 0 else 0.0
        c = l2("s3") + 0.10   # 둘째 문장: 체크가 하나씩 + 진행 막대
        st["r_prog"] = ease((t - c) / 0.25)
        st["r_chk"] = tuple(ease((t - (c + 0.40 + 0.60 * i)) / 0.25) for i in range(3))
        st["r_pval"] = sum(ease((t - (c + 0.25 + 0.60 * i)) / 0.5) for i in range(3)) / 3
        st["r_done"] = ease((t - (c + 1.85)) / 0.25)
        e = segs["end"]["start"] + 0.45   # 엔딩: 확인 카드
        st["r_review"] = ease((t - e) / 0.7)
        if seg in ("s1", "s2", "s3"):     # 말하는 쪽은 밝게·테두리, 반대쪽은 어둡게
            t0, t1, m = segs[seg]["start"], segs[seg]["end"], l2(seg) - 0.15
            # 문장이 바뀔 때: 어두웠던 쪽이 먼저 밝아지고(m-0.3~m) 그다음 반대쪽이 어두워짐(m~m+0.3) → 둘 다 어두운 순간이 없음
            left_on = ease((t - (t0 + 0.30)) / 0.3) * (1 - ease((t - (m - 0.3)) / 0.3))
            right_on = ease((t - m) / 0.3) * (1 - ease((t - (t1 - 0.40)) / 0.3))
            st["r_dim"], st["l_hl"] = left_on, left_on
            st["l_dim"], st["r_hl"] = right_on, right_on
        return st

    def ui_for(seg, t):
        if seg == "s1":       # 훅의 '결과' 화면에서 단계별 화면으로 — 카메라가 움직이는 동안 겹쳐서 바뀜
            k = ease((t - (segs["s1"]["start"] + 0.10)) / 0.45)
            if k < 1: return Image.blend(ui_canvas(state_at(segs["hook"]["end"] - 1e-3)), ui_canvas(state_at(t)), k)
        return ui_canvas(state_at(t))

    def put_tag(fr, cam, im, side, a):
        if a <= 0: return
        x0, y0, x1, y1 = rect_of(cam); s = AREA_W / (x1 - x0)
        box = LP if side == "L" else RP
        cx = (UIR[0] + (box[0] + box[2]) / 2 / 1000 * SW - x0) * s
        y = (CHIN_Y + 22 - y0) * s
        x = min(max(P(10), cx - im.size[0] / 2), AREA_W - P(10) - im.size[0])
        paste_alpha(fr, im, (x, y), a)

    def scene(seg, t):
        """세그먼트별 영상 영역(태그 포함, 배지·자막 제외)."""
        Sg = segs[seg]; cam = cam_at(seg, t)
        if seg == "hook":
            k_on = ease((t - 0.35) / 0.5)
            fr = blend(view("base", cam), view("on", cam), k_on)
            fr = composite_screen(fr, cam, ui_for(seg, t), k_on)
        else:
            fr = composite_screen(view("on", cam), cam, ui_for(seg, t), 1.0)
        fr = fr.convert("RGBA")
        if seg in TAGS:
            out = 1 - ease((t - (Sg["end"] - 0.40)) / 0.3)
            put_tag(fr, cam, tags[(seg, "L")], "L", ease((t - (l1(seg) + 0.55)) / 0.25) * out)
            put_tag(fr, cam, tags[(seg, "R")], "R", ease((t - (l2(seg) + 0.55)) / 0.25) * out)
        if seg in ("end", "cta"):
            put_tag(fr, cam, tags[("end", "R")], "R", ease((t - (segs["end"]["start"] + 1.0)) / 0.3))
        return fr

    card_bg, card_rows = make_card(scene("s3", segs["s3"]["end"] - 1e-3).convert("RGB"))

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
                    st = max(l["start"] - 0.08, Sg["start"])     # 구간 첫 자막이 중간 밝기에서 툭 나타나지 않게
                    en = LL[j + 1]["start"] - 0.08 if j + 1 < len(LL) else Sg["end"]
                    if st <= t < en:
                        a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15) if j + 1 < len(LL) else (1.0 if seg == "cta" else 1 - ease((t - (en - 0.22)) / 0.2)))
                        out.append(((l["cap"],), a, seg))
        return out

    def sum_frame(t):
        Sg = segs["sum"]
        k = ease((t - Sg["start"]) / 0.5)
        under = scene("s3", segs["s3"]["end"] - 1e-3) if k < 1 else None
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
        else:  # end, cta: 모니터가 조금 멀어진 화면 — 확인 카드
            area = scene(seg, t)
            ck = ease((t - segs["end"]["start"]) / 0.5)
            if ck < 1:
                if "card_end" not in cap_cache: cap_cache["card_end"] = sum_frame(segs["sum"]["end"] - 1e-3)
                area = Image.blend(cap_cache["card_end"], area, ck)
        for s in ("s1", "s2", "s3"):
            Sg = segs[s]
            if Sg["start"] <= t < Sg["end"] + 0.3:
                a = ease((t - Sg["start"]) / 0.3) * (1 - ease((t - Sg["end"]) / 0.3))
                paste_alpha(area, badges[s], (P(26), P(22)), a)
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
