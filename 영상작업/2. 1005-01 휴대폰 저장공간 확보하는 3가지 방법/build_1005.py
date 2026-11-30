#!/usr/bin/env python3
"""
1005-01편 자동 조립 — "휴대폰 저장공간 확보하는 3가지 방법" (설명서형 v2)
  1003-01(AI 사진 편집)은 비포/애프터가 핵심이라 비교 컷을 썼지만,
  이번 편은 방법을 '소개'하는 영상이라 설명서 흐름으로 구성:
    훅(문제) → STEP 1·2·3 (각각 '무엇을' → '어떻게') → 3가지 요약 체크리스트
    → 엔딩(꽉 찬 저장공간이 비워짐 = "이 3가지를 쓰면 공간 확보") → 저장 유도

  - 컷 길이는 나레이션 길이에 맞춰 자동 결정 (CUTS의 길이 값은 쓰지 않고, 종류별 최소 길이만 MIN_LEN으로 보장)
      → 문장 사이에 약 0.85초 쉼, 문장이 길면 컷도 4초를 넘어감
  - STEP 컷: 영상 영역 왼쪽 위에 'STEP 1/3' 배지 고정 (설명서 느낌)
  - 스크롤 컷(STEP 2·3 첫 컷): 정지 이미지의 '휴대폰 화면 영역'에만 Flow 스크롤 영상 합성
      (영상 0~4초 → 3초 압축 + 잔상, 영상 오디오는 사용 안 함)
  - 컷 1~7은 하나의 연속 장면: 휴대폰·책상은 고정, 화면 속 내용만 '앱을 쓰듯' 바뀜 (PHONE_TRANS)
      저장공간 화면 → 설정 아이콘으로 닫힘 → 홈 / 카메라 아이콘 눌러 갤러리 / 백업 화면 열림 / 채팅 앱 열림
      같은 화면 안 정리(앱 삭제·영상 삭제)는 화면 안에서만 겹쳐 바뀜
      전환 중에도 앞 화면은 계속 움직임 → 정지 화면에서 바뀌는 '렉' 느낌 없음
  - STEP 2 '어떻게'(cut5): 애니메이션 영상의 화면 내용만 추적해 똑바로 펴서 cut5 화면 자리에 합성
      (영상 1~6초 → 3.5초 압축: 사진이 구름으로 들어가 사라지고 체크만 남음)
  - 엔딩: 저장공간 막대가 줄어드는 Flow 영상(base_anim)을 화면 자리에 합성, 저장 유도 컷은 그 마지막 화면을 이어받음
  - 요약 컷: 3가지 방법 목록에 나레이션 박자에 맞춰 체크 표시가 하나씩 켜짐
  - (선택) edge-tts 설치돼 있으면 영어 나레이션 자동 생성 / BGM 깔기

필요 파일(이 스크립트와 같은 폴더):
  1005-01_base.png, 1005-01_base_after.png  ← 2차(여러 색 저장공간 막대) 채택본
  1005-01_cut2.png ~ 1005-01_cut7.png, 1005-01_cut4_scroll.mp4, 1005-01_cut6_scroll.mp4,
  1005-01_cut5_anim.mp4 (STEP 2 '어떻게': 사진이 구름으로 들어가 사라지는 애니메이션)
  1005-01_cut7_anim.mp4 (STEP 3 '어떻게': 채팅 영상 5개 중 3개가 지워지는 애니메이션)
  1005-01_base_anim.mp4 (엔딩: 저장공간 막대가 줄어드는 애니메이션)
  LUMIVANI_background.png
BGM: 파일명이 bgm.mp3로 끝나는 파일 1개 (예: ju_party_2_bgm.mp3) — 없거나 여러 개면 멈춤
권장: python -m pip install pillow numpy edge-tts
출력: 1005-01_final.mp4
"""
import os, subprocess, shutil, sys, importlib.util, glob

os.chdir(os.path.dirname(os.path.abspath(__file__)))
VID = "1005-01"
WORK = "work_" + VID
os.makedirs(WORK, exist_ok=True)

W, H = 720, 1280
TOP_H, VID_H, BOT_H = 300, 772, 208           # 상단 제목 바 / 영상 영역 / 하단 채널 바
FPS = 30
TITLE_LINES = ["FREE UP YOUR", "PHONE STORAGE"]
TITLE_COLORS = ["&H00FFFFFF", "&H00C9A0FF"]   # 흰색 / 연핑크 (BGR)
LOGO_FILE = "LUMIVANI_background.png"   # 하단 바에 넣는 채널 로고 이미지 (1600x900)
LOGO_CROP_Y = 105                       # 720폭으로 줄였을 때 로고+슬로건이 하단 바 가운데 오도록 자르는 위치
SRC_NOTE = "Images & clips made with Google Flow (Nano Banana Pro, Omni)"

NARRATION = os.environ.get("NO_TTS") is None   # edge-tts가 있으면 나레이션 생성 (환경변수 NO_TTS=1이면 끔)
VOICE, RATE = "en-US-AriaNeural", "+0%"
# 나레이션 박자: 컷 길이는 '나레이션 길이'에 맞춰 자동으로 정해짐 (3~4초에 고정하지 않음)
#   컷 길이 = 시작 여유 + 나레이션 + 끝 여유  → 한 문장이 끝나고 다음 문장까지 약 0.85초 쉼
NARR_LEAD = 0.25        # 컷 시작 후 말 시작까지 (초)
NARR_TAIL = 0.60        # 말이 끝난 뒤 다음 컷까지 (초) → 문장 사이 쉼 = TAIL + 다음 컷 LEAD
MIN_LEN = {"single": 2.5, "scroll": 2.8, "anim": 3.0, "overlay": 3.0, "recap": 3.5, "ending": 3.5, "cta": 2.0}
END_HOLD = 0.8          # 마지막 문장 뒤 영상이 끝나기까지 여유
RECAP_GAP = 0.40        # 요약 컷 안에서 세 마디 사이 쉼 (각 마디가 나올 때 체크 표시가 켜짐)
PART_GAP = {"1": 0.6}   # 한 컷 안에서 마디가 나뉠 때 마디 사이 쉼 (컷별, 없으면 RECAP_GAP)
NARR_RATE = {"1": "-10%"}   # 컷별 말 속도 (없으면 RATE) — 훅은 급하지 않게 조금 천천히
SUB_BY_PART = {"1"}     # 자막 줄을 마디가 시작될 때 하나씩 아래에 붙여 보여줄 컷 (앞 줄은 그대로 유지)
# BGM 파일 규칙: 파일명이 'bgm.mp3'로 끝나는 파일 하나를 자동으로 사용 (예: ju_party_bgm.mp3)
#   앞부분은 곡 제목 등 자유롭게. 대소문자 구분 없음(Ju_Party_BGM.mp3도 인식)
BGM_SUFFIX = "bgm.mp3"
BGM_REQUIRED = True                # BGM을 못 찾거나 후보가 여러 개면 조용히 넘어가지 않고 멈춤
BGM_START = 0.0   # 2026-10-12 새 BGM(Driving Ambition)은 0초부터                   # 음원의 이 지점(초)이 영상 0초에 나오게 함 (앞 0~14.99초는 사용 안 함)
BGM_FADE_IN = 0.3                  # 곡 중간부터 시작할 때 '툭' 끊기는 소리 방지용 짧은 페이드인
# BGM 음량: 영상 전체에서 항상 일정 (나레이션 때 줄어들지 않음)
#   곡마다 원래 음량이 달라도 같은 느낌이 나도록, 실제 음량을 재서 자동으로 맞춤
BGM_BELOW_VOICE_DB = 12     # BGM을 나레이션보다 몇 dB 작게 할지 (12 = 또렷이 들리되 목소리를 덮지 않는 수준)
                            #   BGM이 작게 느껴지면 10, 크게 느껴지면 14~15로 조절
BGM_LEVEL_ALONE_DB = -18    # 나레이션이 없을 때 BGM 평균 음량(dBFS)
VOICE_GAIN = 1.4            # 나레이션 음량 보정 (배)
SFX_PEAK_DB = -9            # Flow 영상 효과음의 최대 음량 목표(dBFS) — 나레이션보다 살짝 작게. 크면 -12, 작으면 -6

# before→after 전환 이펙트 (빛줄기가 왼쪽→오른쪽으로 쓸고 지나가며 after가 드러남)
REVEAL_SEC = 0.9                 # 전환 시간
REVEAL_FEATHER = 28              # 경계 부드러움(px)
REVEAL_GLOW = (120, 255, 235)    # 빛줄기 색 (루미바니 청록 계열)

ZOOM_CAFE = None          # 이번 편은 확대 영역 없음 (1003-01 전용 기능)

# 스크롤 영상 → 정지 이미지 화면 합성 위치 (원본 1024px 정사각형 기준)
#   Flow 9:16 영상(720x1280)을 0.8배(576x1024)로 줄여 x=224, y=0에 놓으면 정지 이미지와 정확히 겹침
SCROLL_SCALE, SCROLL_X, SCROLL_Y = 0.8, 224, 0
SCREEN_RECT = (342, 151, 682, 874)   # 휴대폰 화면 영역 (x0, y0, x1, y1)
SCREEN_RADIUS = 36                   # 화면 모서리 둥글기
SCROLL_SRC = (0.0, 3.4)              # 영상에서 쓰는 구간(초) → 컷 길이(3초)로 압축. 다음 화면으로 넘어가는 동안 3.4~3.9초가 이어서 재생됨(4초의 장면 전환 전까지)
SCROLL_TRAIL = 0.5                   # 잔상 세기 (0 = 없음)

def img(n): return f"{VID}_cut{n}.png"
BASE, BASE_AFTER = f"{VID}_base.png", f"{VID}_base_after.png"
def clip(n): return f"{VID}_cut{n}_scroll.mp4"
def anim(n): return f"{VID}_cut{n}_anim.mp4"       # 화면 속 애니메이션 영상 (카메라가 움직여도 화면 내용만 떼어 씀)
def last(n): return f"{WORK}/scroll{n}_last.png"     # 스크롤 컷 마지막 화면 (다음 after 컷 전환의 출발점)

RECAP_LAST = f"{WORK}/recap_last.png"
# 요약 컷 목록: (썸네일 이미지, 문구, 체크가 켜지는 시각(컷 시작 기준 초))
#   썸네일은 각 STEP '어떻게' 컷이 끝났을 때의 실제 화면 (render_phone이 저장)
def endshot(n): return f"{WORK}/end_{n}.png"
RECAP_ITEMS = [(endshot(3), "REMOVE UNUSED APPS", 0.35),
               (endshot(5), "BACK UP YOUR PHOTOS", 1.15),
               (endshot(7), "CLEAR OLD CHAT VIDEOS", 1.95)]

# (컷이름, 길이(초), 종류, 파일들, 자막, 나레이션, STEP 배지)
CUTS = [
    ("1",  3.0, "single",  [BASE],                   ["Phone storage full?", "Try these 3 easy fixes."], ["Phone storage full?", "Try these 3 easy fixes."], None),
    ("2",  3.0, "single",  [img(2)],                 ["REMOVE APPS", "YOU DON'T USE"],      "Step one. Remove apps you don't use.", "STEP 1/3"),
    ("3",  3.5, "single",  [img(3)],         ["ON IPHONE, OFFLOAD", "KEEPS YOUR DATA"], "On iPhone, Offload keeps your data.", "STEP 1/3"),
    ("4",  3.0, "scroll",  [img(4), clip(4)], ["BACK UP YOUR PHOTOS"],             "Step two. Back up your photos.", "STEP 2/3"),
    ("5",  3.5, "anim",    [img(5), anim(5)],        ["THEN FREE UP SPACE", "ON YOUR PHONE"], "Then free up space on your phone.", "STEP 2/3"),
    ("6",  3.0, "scroll",  [img(6), clip(6)], ["CLEAR OLD CHAT VIDEOS"],           "Step three. Clear old chat videos.", "STEP 3/3"),
    ("7",  3.5, "overlay", [img(7), anim(7)],        ["DELETE BIG FILES", "YOU DON'T NEED"], "Delete big attachments you don't need.", "STEP 3/3"),
    ("8",  4.0, "recap",   [i[0] for i in RECAP_ITEMS], ["3 WAYS TO FREE UP SPACE"],        ["Remove apps.", "Back up photos.", "Clear chats."], None),
    ("9",  4.0, "ending",  [BASE_AFTER, BASE, f"{VID}_base_anim.mp4"],       ["TRY ALL 3 AND", "GET YOUR SPACE BACK"], "Try these 3, and you'll free up your phone storage.", None),
    ("10", 3.0, "cta",     [BASE_AFTER],             ["SAVE THIS FOR LATER"],               "Save this for later.", None),
]

# ------------------------------------------------------------------ 공통
def run(cmd):
    print(">>", " ".join(cmd))
    subprocess.run(cmd, check=True)

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True).stdout
    return float(out.strip())

def prep(path):
    """원본 1:1 이미지 → 정사각형 소스 필터 (cut6·7은 확대 영역으로 크롭)"""
    return ""

# ------------------------------------------------------------------ 컷 렌더링 (영상 영역 720x772)
def _box(src_w, path, z):
    """확대 배율 z일 때 원본에서 잘라올 영역 (소수점 좌표)"""
    x0, y0, side = 0, 0, src_w
    cx, cy = x0 + side / 2, y0 + side / 2
    bw, bh = side * W / VID_H / z, side / z
    return (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)

def _ease(t): return t * t * (3 - 2 * t)          # smoothstep 가감속

def render_single(path, L, out, z0=1.0, z1=1.05, before=None, reveal_at=0.0, blend_from=None):
    """천천히 확대(z0→z1). ffmpeg zoompan은 1픽셀 단위로 반올림해 떨리므로 Pillow로 서브픽셀 렌더링.
    before가 주어지면(after 컷) 처음 REVEAL_SEC 동안 before 위로 빛줄기가 쓸고 지나가며 after가 드러남.
    after 컷은 before 컷이 끝난 배율(1.05)에서 이어 확대하므로 컷 경계에서 크기가 튀지 않는다."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        print("   [안내] Pillow 없음 → 효과 없이 정지 이미지로 만듭니다 (python -m pip install pillow)")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{L}", "-i", path,
             "-vf", f"{prep(path)}scale={VID_H}:{VID_H},crop={W}:{VID_H},format=yuv420p",
             "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
        return
    src = Image.open(path).convert("RGB")
    bsrc = Image.open(before).convert("RGB") if before else None
    n, nr, r0 = int(L * FPS), int(REVEAL_SEC * FPS), int(reveal_at * FPS)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{VID_H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    for i in range(n):
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        frame = src.resize((W, VID_H), Image.LANCZOS, box=_box(src.width, path, z))
        if bsrc is not None and i < r0:                 # 전환 시작 전: before 그대로
            frame = bsrc.resize((W, VID_H), Image.LANCZOS, box=_box(bsrc.width, before, z))
        elif bsrc is not None and i < r0 + nr:
            p = _ease((i - r0) / max(nr - 1, 1))
            edge = -REVEAL_FEATHER + p * (W + 2 * REVEAL_FEATHER)      # 경계선 x 위치
            bframe = bsrc.resize((W, VID_H), Image.LANCZOS, box=_box(bsrc.width, before, z))
            # 경계 왼쪽 = after, 오른쪽 = before (부드러운 경계)
            row = [max(0, min(255, int(255 * ((edge - x) / REVEAL_FEATHER + 0.5)))) for x in range(W)]
            mask = Image.new("L", (W, 1)); mask.putdata(row)
            frame = Image.composite(frame, bframe, mask.resize((W, VID_H)))
            # 경계선의 빛줄기 (가운데 밝고 양옆으로 퍼짐), 전환 끝날 때 서서히 사라짐
            fade = 1.0 if p < 0.85 else (1 - p) / 0.15
            glow = []
            for x in range(W):
                d = abs(x - edge)
                k = (1.0 if d < 2 else 0.0) + 0.55 * 2.718 ** (-(d / 14) ** 2)
                glow.append(tuple(int(c * min(k, 1.0) * fade) for c in REVEAL_GLOW))
            g = Image.new("RGB", (W, 1)); g.putdata(glow)
            frame = ImageChops.screen(frame, g.resize((W, VID_H)))
        if blend_from is not None and i < int(OUTRO_BLEND * FPS):      # 직전 컷 마지막 화면에서 부드럽게 겹쳐 바뀜
            frame = Image.blend(blend_from, frame, _ease(i / max(int(OUTRO_BLEND * FPS) - 1, 1)))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

COMPARE_ANIM = 0.6      # after 화면 → 비교 화면 전환 시간(초): after 사진이 오른쪽 칸으로 줄어들며 이동
OUTRO_BLEND = 0.5       # 비교 화면 → 아웃트로 전환 시간(초): 이전 화면에서 부드럽게 겹쳐 바뀜
BG_RGB = (17, 17, 17)   # 비교 화면 배경색

def _src_square(path, src_w):
    """이미지에서 실제로 쓰는 정사각형 영역 (cut6·7은 확대 영역)"""
    return (0, 0, src_w)

def _crop_resize(im, path, dst_w, dst_h, scale):
    """정사각형 영역의 중심에서, 목적 칸 비율(dst_w:dst_h)로 영역을 잘라 크기 조절.
    scale=1 이면 정사각형 전체, scale>1 이면 그만큼 확대된(좁은) 영역."""
    from PIL import Image
    x0, y0, side = _src_square(path, im.width)
    cx, cy = x0 + side / 2, y0 + side / 2
    sh = side / scale
    sw = min(side, sh * dst_w / dst_h)
    return im.resize((max(1, round(dst_w)), max(1, round(dst_h))), Image.LANCZOS,
                     box=(cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2))

def _compare_frame(bim, aim, bpath, apath, t):
    """t: 0(전체 화면 after, 이전 컷 마지막 프레임과 동일) → 1(before|after 나란히)"""
    from PIL import Image
    sq, gap = 356, 8
    top = (VID_H - sq) // 2
    e = _ease(min(max(t, 0), 1))
    frame = Image.new("RGB", (W, VID_H), BG_RGB)
    # before: 왼쪽 칸에 서서히 나타남 (전환 후반부)
    if e > 0:
        bf = _crop_resize(bim, bpath, sq, sq, 1.0)
        alpha = min(1.0, max(0.0, (e - 0.35) / 0.65))
        if alpha > 0:
            frame.paste(Image.blend(frame.crop((0, top, sq, top + sq)), bf, alpha), (0, top))
    # after: 전체 화면(720x772, 1.10배 확대 상태) → 오른쪽 칸(356x356, 1.0배)으로 줄어들며 이동
    x = (sq + gap) * e; y = top * e
    w = W + (sq - W) * e; h = VID_H + (sq - VID_H) * e
    z = 1.10 + (1.0 - 1.10) * e
    af = _crop_resize(aim, apath, w, h, z)
    frame.paste(af, (round(x), round(y)))
    return frame

def _pipe(out):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{VID_H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)

def render_compare(paths, L, out):
    """비교 컷: 앞 컷(after 전체 화면)에서 끊김 없이 이어지도록, after가 오른쪽 칸으로 줄어들며 자리잡고
    before가 왼쪽 칸에 나타남. 이후 정지."""
    from PIL import Image
    bim = Image.open(paths[0]).convert("RGB"); aim = Image.open(paths[1]).convert("RGB")
    n, na = int(L * FPS), int(COMPARE_ANIM * FPS)
    still = _compare_frame(bim, aim, paths[0], paths[1], 1.0).tobytes()
    proc = _pipe(out)
    for i in range(n):
        proc.stdin.write(_compare_frame(bim, aim, paths[0], paths[1], i / max(na - 1, 1)).tobytes()
                         if i < na else still)
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

def render_outro(paths, L, out, prev=None):
    """아웃트로: 비워진 저장공간(base_after) 전체 화면. 직전 비교 화면에서 검은 화면 없이 부드럽게 겹쳐 바뀜."""
    from PIL import Image
    im = Image.open(paths[0]).convert("RGB")
    final = _crop_resize(im, paths[0], W, VID_H, 1.0)
    start = None
    if prev:
        bim = Image.open(prev[0]).convert("RGB"); aim = Image.open(prev[1]).convert("RGB")
        start = _compare_frame(bim, aim, prev[0], prev[1], 1.0)
    n, nb = int(L * FPS), int(OUTRO_BLEND * FPS)
    proc = _pipe(out)
    for i in range(n):
        if start is not None and i < nb:
            proc.stdin.write(Image.blend(start, final, _ease(i / max(nb - 1, 1))).tobytes())
        else:
            proc.stdin.write(final.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

RECAP_ROW_H, RECAP_TOP = 195, 130          # 요약 목록 줄 높이 / 첫 줄 위치 (영상 영역 기준, 제목은 위쪽 자막)
RECAP_THUMB = (100, 190)                     # 휴대폰 썸네일 크기
RECAP_CHECK_X, RECAP_CHECK_R = 668, 28       # 체크 원 위치·반지름
CHECK_RGB = (60, 200, 120)

def _recap_frame(thumbs, t, n_on=None):
    """t초 시점의 요약 화면: 휴대폰 썸네일 + (문구는 자막으로) + 시각이 된 줄에 체크 원이 톡 튀어나옴"""
    from PIL import Image, ImageDraw
    fr = Image.new("RGB", (W, VID_H), BG_RGB)
    d = ImageDraw.Draw(fr)
    for k, ((_, _, t_on), th) in enumerate(zip(RECAP_ITEMS, thumbs)):
        cy = RECAP_TOP + k * RECAP_ROW_H + RECAP_ROW_H // 2
        on = t >= t_on
        im = th if on else Image.blend(th, Image.new("RGB", th.size, BG_RGB), 0.55)
        fr.paste(im, (60, cy - RECAP_THUMB[1] // 2))
        if on:
            p = min(1.0, (t - t_on) / 0.25)
            r = RECAP_CHECK_R * (p * 1.15 if p < 0.8 else 1.15 - (p - 0.8) * 0.75)   # 살짝 커졌다 제자리
            x = RECAP_CHECK_X
            d.ellipse((x - r, cy - r, x + r, cy + r), fill=CHECK_RGB)
            if p > 0.4:
                s = r / RECAP_CHECK_R
                d.line([(x - 13 * s, cy + 1 * s), (x - 4 * s, cy + 10 * s), (x + 14 * s, cy - 10 * s)],
                       fill=(255, 255, 255), width=max(2, round(6 * s)), joint="curve")
        else:
            x = RECAP_CHECK_X
            d.ellipse((x - RECAP_CHECK_R, cy - RECAP_CHECK_R, x + RECAP_CHECK_R, cy + RECAP_CHECK_R),
                      outline=(90, 90, 90), width=3)
    return fr

def render_recap(paths, L, out, blend_from=None):
    from PIL import Image
    thumbs = []
    for p in paths:                               # 휴대폰 부분만 세로로 잘라 썸네일 (원본 1024 기준 x320~705, y130~895)
        im = Image.open(p).convert("RGB"); k = im.width / 1024
        thumbs.append(im.resize(RECAP_THUMB, Image.LANCZOS, box=(320 * k, 130 * k, 705 * k, 895 * k)))
    n, nb = int(L * FPS), int(OUTRO_BLEND * FPS)
    proc = _pipe(out)
    fr = None
    for i in range(n):
        fr = _recap_frame(thumbs, i / FPS)
        if blend_from and i < nb:            # blend_from: 앞 장면의 '계속 움직이는' 프레임들
            fr = Image.blend(blend_from[min(i, len(blend_from) - 1)], fr, _ease(i / max(nb - 1, 1)))
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")
    fr.save(RECAP_LAST)

def _last_frame(seg):
    """렌더된 컷 영상의 마지막 화면 (다음 컷이 부드럽게 겹쳐 시작하도록)"""
    from PIL import Image
    p = seg.replace(".mp4", "_last.png")
    run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.05", "-i", seg, "-frames:v", "1", "-update", "1", p])
    return Image.open(p).convert("RGB").resize((W, VID_H))

# 카메라가 고정된 화면 애니메이션 영상: (배율, x, y) = 원본 1024 기준 놓을 위치, 사용 구간(초)
#   cut7_anim: 채팅 영상 5개 중 3개가 지워지고 2개만 남음 (Flow 영상 첫 장면을 cut6에 맞춰 측정)
#   4.5초 이후 남은 말풍선이 아래로 내려오는 동작은 쓰지 않음
OVERLAY = {"7": ((0.858, 204, -14), (0.0, 3.8))}
ANIM_SRC = (1.0, 6.0)

def CLIP_AUDIO():
    """소리를 살리는 Flow 영상: (컷 이름, 파일, 영상에서 쓰는 구간, 컷 뒤로 이어지는 길이)
    화면과 똑같이 같은 구간을 같은 배속으로 재생 (음 높이는 유지)"""
    return [("4", clip(4), SCROLL_SRC, APP_SEC),         # 갤러리 스크롤 소리 (다음 화면이 열리는 동안까지)
            ("7", anim(7), OVERLAY["7"][1], 0.0),         # 채팅 영상이 지워지는 소리
            ("9", f"{VID}_base_anim.mp4", GAUGE_SRC, 0.0)]  # 저장공간 막대가 줄어드는 소리

# 따로 떼어 붙이는 효과음: (파일, 원본 시작, 원본 끝, 기준 컷, 기준 컷 '끝'에서의 위치(초, 음수=끝나기 전))
#   base_anim 4.18초의 '완료' 소리 — 화면은 오류 때문에 3.25초까지만 쓰지만 소리는 살려서,
#   막대가 다 줄어든 엔딩 컷 끝(나레이션 사이 쉬는 구간)에 원래 속도로 재생
SFX_EXTRA = [(f"{VID}_base_anim.mp4", 4.15, 5.20, "9", -0.45)]        # cut5 애니메이션 영상에서 쓰는 구간(초) → 컷 길이(3.5초)로 압축

def _track_screen(frames):
    """영상 속 휴대폰 화면(밝은 하늘색 영역)의 위치·크기·기울기를 프레임마다 찾음 (numpy만 사용).
    반환: 프레임별 (중심x, 중심y, 세로길이, 가로길이, 기울기°) — 살짝 평균내서 떨림 제거"""
    import numpy as np
    out, prev = [], None
    for f in frames:
        f = f.astype(np.int16)
        m = (f[..., 2] - f[..., 0] > 15) & (f[..., 2] > 170)          # 파랑이 빨강보다 확실히 큰 밝은 픽셀 = 화면
        ys, xs = np.nonzero(m)
        if len(xs) < 5000:                                            # 못 찾으면 직전 값 유지
            out.append(prev); continue
        pts = np.stack([xs, ys], 1).astype(np.float64)
        c = pts.mean(0)
        w, v = np.linalg.eigh(np.cov((pts - c).T))
        ax = v[:, 1] if v[1, 1] >= 0 else -v[:, 1]                    # 긴 축(세로)
        mi = np.array([ax[1], -ax[0]])                               # 짧은 축(가로)
        pa, pb = (pts - c) @ ax, (pts - c) @ mi
        a0, a1 = np.percentile(pa, [0.3, 99.7]); b0, b1 = np.percentile(pb, [0.3, 99.7])
        ctr = c + ax * (a0 + a1) / 2 + mi * (b0 + b1) / 2
        prev = (ctr[0], ctr[1], a1 - a0, b1 - b0, float(np.degrees(np.arctan2(ax[0], ax[1]))))
        out.append(prev)
    first = next(o for o in out if o is not None)
    arr = np.array([o if o is not None else first for o in out])
    k = 5; pad = np.pad(arr, ((k // 2, k // 2), (0, 0)), mode="edge")
    return np.array([pad[i:i + k].mean(0) for i in range(len(arr))])

def render_anim_reveal(paths, L, out, z0=1.05, z1=1.10):
    """카메라가 움직이는 Flow 영상(cut5_anim)에서 '화면 속 내용'만 떼어 내 똑바로 펴고,
    정지 이미지(cut5)의 화면 자리에 끼워 넣음 → 휴대폰·책상은 다른 컷과 똑같이 고정.
    시작은 직전 스크롤 컷 마지막 화면에서 빛줄기 스윕으로 전환."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    still_path, clip_path, before_path = paths
    still = Image.open(still_path).convert("RGB"); k = still.width / 1024
    bsrc = Image.open(before_path).convert("RGB")
    frames, cfps = _read_clip(clip_path)
    track = _track_screen(frames)
    x0, y0, x1, y1 = [round(v * k) for v in SCREEN_RECT]; Wd, Hd = x1 - x0, y1 - y0
    # 끼워 넣을 자리 = 화면 영역에서 노치(위쪽 검은 부분)만 뺀 곳
    g = np.asarray(still.convert("L"))
    rect = Image.new("L", still.size, 0)
    ImageDraw.Draw(rect).rounded_rectangle((x0, y0, x1, y1), radius=round(SCREEN_RADIUS * k), fill=255)
    dark = np.zeros(g.shape, np.uint8); top = y0 + round(60 * k)
    dark[:top] = (g[:top] < 70) * 255
    dark = np.asarray(Image.fromarray(dark).filter(ImageFilter.MaxFilter(7)))
    mask = Image.fromarray(np.clip(np.asarray(rect).astype(int) - dark, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    def screen_at(t):
        i = int(round(min(max(t * cfps, 0), len(frames) - 1)))
        cx, cy, aw, bw, ang = track[i]; th = np.radians(ang)
        ax = (np.sin(th), np.cos(th)); mi = (np.cos(th), -np.sin(th))
        su, sv = bw * 0.985 / Wd, aw * 0.985 / Hd                   # 0.985: 테두리가 섞이지 않게 살짝 안쪽만
        a, b = mi[0] * su, ax[0] * sv; d, e = mi[1] * su, ax[1] * sv
        cpar = (a, b, cx - a * Wd / 2 - b * Hd / 2, d, e, cy - d * Wd / 2 - e * Hd / 2)
        scr = Image.fromarray(frames[i]).transform((Wd, Hd), Image.AFFINE, cpar, resample=Image.BICUBIC)
        lay = still.copy(); lay.paste(scr, (x0, y0))
        return Image.composite(lay, still, mask)
    a_, b_ = ANIM_SRC; speed = (b_ - a_) / L
    n, nr = int(L * FPS), int(REVEAL_SEC * FPS)
    proc = _pipe(out)
    for i in range(n):
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        frame = screen_at(a_ + i / FPS * speed).resize((W, VID_H), Image.LANCZOS, box=_box(still.width, still_path, z))
        if i < nr:                                                     # 빛줄기 스윕 (render_single과 동일)
            p = _ease(i / max(nr - 1, 1))
            edge = -REVEAL_FEATHER + p * (W + 2 * REVEAL_FEATHER)
            bframe = bsrc.resize((W, VID_H), Image.LANCZOS, box=_box(bsrc.width, before_path, z))
            row = [max(0, min(255, int(255 * ((edge - x) / REVEAL_FEATHER + 0.5)))) for x in range(W)]
            m1 = Image.new("L", (W, 1)); m1.putdata(row)
            frame = Image.composite(frame, bframe, m1.resize((W, VID_H)))
            fade = 1.0 if p < 0.85 else (1 - p) / 0.15
            glow = [tuple(int(c * min((1.0 if abs(x - edge) < 2 else 0.0) + 0.55 * 2.718 ** (-(abs(x - edge) / 14) ** 2), 1.0) * fade)
                          for c in REVEAL_GLOW) for x in range(W)]
            gl = Image.new("RGB", (W, 1)); gl.putdata(glow)
            frame = ImageChops.screen(frame, gl.resize((W, VID_H)))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

def _read_clip(path):
    """스크롤 영상 → 프레임 배열(numpy, 원본 720x1280) + fps. 오디오는 읽지 않음."""
    import numpy as np, json
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height,r_frame_rate", "-of", "json", path],
                                     capture_output=True, text=True).stdout)["streams"][0]
    w, h = info["width"], info["height"]
    num, den = info["r_frame_rate"].split("/"); fps = float(num) / float(den)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), fps

def render_scroll(paths, L, out, z0=1.0, z1=1.05):
    """스크롤 컷: 정지 이미지의 화면 영역에만 스크롤 영상을 합성.
    영상 SCROLL_SRC 구간을 컷 길이로 압축하고, 이웃 프레임을 섞어 부드러운 잔상을 만든다.
    마지막 합성 화면은 다음 after 컷의 출발점으로 저장(last)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    still_path, clip_path, last_path = paths
    still = Image.open(still_path).convert("RGB")
    frames, cfps = _read_clip(clip_path)
    sw, sh = round(frames.shape[2] * SCROLL_SCALE * still.width / 1024), round(frames.shape[1] * SCROLL_SCALE * still.width / 1024)
    k = still.width / 1024
    mask = Image.new("L", still.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([round(v * k) for v in SCREEN_RECT], radius=round(SCREEN_RADIUS * k), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.0))
    a, b = SCROLL_SRC
    speed = (b - a) / L
    def at(t):                                   # 소수점 시각의 프레임 (앞뒤 프레임 섞기)
        f = min(max(t * cfps, 0), len(frames) - 1)
        i0 = int(f); i1 = min(i0 + 1, len(frames) - 1); w1 = f - i0
        return frames[i0].astype(np.float32) * (1 - w1) + frames[i1].astype(np.float32) * w1
    n = int(L * FPS)
    proc = _pipe(out)
    comp = still
    for i in range(n):
        t = a + i / FPS * speed
        fr = at(t)
        if SCROLL_TRAIL > 0 and i > 0:               # 잔상: 조금 전 시각의 화면을 섞음
            fr = fr * (1 - SCROLL_TRAIL * 0.5) + at(t - speed / FPS) * (SCROLL_TRAIL * 0.5)
        vid = Image.fromarray(fr.clip(0, 255).astype(np.uint8)).resize((sw, sh), Image.LANCZOS)
        layer = still.copy(); layer.paste(vid, (round(SCROLL_X * k), round(SCROLL_Y * k)))
        comp = Image.composite(layer, still, mask)
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        proc.stdin.write(comp.resize((W, VID_H), Image.LANCZOS, box=_box(comp.width, still_path, z)).tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")
    comp.save(last_path)

# ------------------------------------------------------------------ 휴대폰 연속 장면 (컷 1~7)
# 휴대폰·책상은 처음부터 끝까지 그대로 두고 '화면 속 내용'만 바뀜.
#   - 전환은 휴대폰 화면 안에서만: 앱을 눌러 들어가듯 아이콘 자리에서 새 화면이 커지거나(open),
#     앱을 닫듯 화면이 아이콘으로 줄어들거나(close), 같은 앱 안에서 내용이 정리되듯 겹쳐 바뀜(fade)
#   - 전환 중에도 앞 화면은 계속 움직임(스크롤 계속, 확대 계속) → 정지 화면에서 바뀌는 '렉' 느낌 없음
#   - 컷 경계에서 확대 배율이 튀지 않도록 컷 1~7 전체에 하나의 느린 확대를 적용
APP_SEC = 0.45                         # 앱 열기/닫기 전환 시간(초)
PHONE_ZOOM = (1.00, 1.10)              # 컷 1~7 전체에 걸친 확대 (시작, 끝)
ICON = 58                              # 아이콘 크기(원본 1024 기준 px)
# 컷 시작 때의 화면 전환: (종류, 아이콘 중심 x, y — 원본 1024 기준)
PHONE_TRANS = {
    "2": ("close", 628, 600),   # 저장공간 화면이 '설정(톱니)' 아이콘으로 줄어들며 홈 화면으로
    "3": ("fade",  None, None), # 같은 홈 화면에서 앱이 지워지듯
    "4": ("open",  395, 250),   # 카메라 아이콘을 눌러 갤러리로
    "5": ("open",  512, 520),   # 갤러리에서 백업 화면이 열리듯
    "6": ("open",  512, 700),   # 채팅 앱이 열리듯
    "7": ("fade",  None, None), # 스크롤 중인 채팅 → 영상 5개 화면 (이후 영상 속에서 3개가 지워짐)
}
PHONE_TAIL = OUTRO_BLEND               # 컷 7 뒤로 더 만들어 두는 길이 (요약 컷이 움직이는 화면에서 겹쳐 시작하도록)

def _ease_out(t): t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3

class _Still:
    def __init__(self, path):
        from PIL import Image
        self.im = Image.open(path).convert("RGB")
    def at(self, t): return self.im

class _Scroll:
    """정지 이미지 화면 영역에 스크롤 영상 합성 (컷 길이 L 기준으로 SCROLL_SRC 구간 압축, 컷이 끝나도 계속 이어짐)"""
    def __init__(self, still, clip_path, L, fit=None, src=None, trail=None):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        self.np = np
        self.still = Image.open(still).convert("RGB"); k = self.still.width / 1024
        self.frames, self.cfps = _read_clip(clip_path)
        sc, sx, sy = fit or (SCROLL_SCALE, SCROLL_X, SCROLL_Y)
        self.trail = SCROLL_TRAIL if trail is None else trail
        self.size = (round(self.frames.shape[2] * sc * k), round(self.frames.shape[1] * sc * k))
        self.pos = (round(sx * k), round(sy * k))
        m = Image.new("L", self.still.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([round(v * k) for v in SCREEN_RECT], radius=round(SCREEN_RADIUS * k), fill=255)
        self.mask = m.filter(ImageFilter.GaussianBlur(1.0))
        a, b = src or SCROLL_SRC; self.a, self.speed = a, (b - a) / L
    def _f(self, ts):
        np = self.np
        f = min(max(ts * self.cfps, 0), len(self.frames) - 1)
        i0 = int(f); i1 = min(i0 + 1, len(self.frames) - 1); w = f - i0
        return self.frames[i0].astype(np.float32) * (1 - w) + self.frames[i1].astype(np.float32) * w
    def at(self, t):
        from PIL import Image
        ts = self.a + t * self.speed
        fr = self._f(ts)
        if self.trail > 0:
            fr = fr * (1 - self.trail * 0.5) + self._f(ts - self.speed / FPS) * (self.trail * 0.5)
        vid = Image.fromarray(fr.clip(0, 255).astype("uint8")).resize(self.size, Image.LANCZOS)
        lay = self.still.copy(); lay.paste(vid, self.pos)
        return Image.composite(lay, self.still, self.mask)

class _Anim:
    """카메라가 움직이는 애니메이션 영상에서 화면 내용만 추적·펴서 정지 이미지 화면 자리에 합성"""
    def __init__(self, still, clip_path, L):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        self.np = np
        self.still = Image.open(still).convert("RGB"); k = self.still.width / 1024
        self.frames, self.cfps = _read_clip(clip_path)
        self.track = _track_screen(self.frames)
        x0, y0, x1, y1 = [round(v * k) for v in SCREEN_RECT]; self.r = (x0, y0, x1 - x0, y1 - y0)
        g = np.asarray(self.still.convert("L"))
        rect = Image.new("L", self.still.size, 0)
        ImageDraw.Draw(rect).rounded_rectangle((x0, y0, x1, y1), radius=round(SCREEN_RADIUS * k), fill=255)
        dark = np.zeros(g.shape, np.uint8); top = y0 + round(60 * k); dark[:top] = (g[:top] < 70) * 255
        dark = np.asarray(Image.fromarray(dark).filter(ImageFilter.MaxFilter(7)))
        self.mask = Image.fromarray(np.clip(np.asarray(rect).astype(int) - dark, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
        a, b = ANIM_SRC; self.a, self.speed = a, (b - a) / L
    def at(self, t):
        np = self.np
        from PIL import Image
        x0, y0, Wd, Hd = self.r
        i = int(round(min(max((self.a + t * self.speed) * self.cfps, 0), len(self.frames) - 1)))
        cx, cy, aw, bw, ang = self.track[i]; th = np.radians(ang)
        ax = (np.sin(th), np.cos(th)); mi = (np.cos(th), -np.sin(th))
        su, sv = bw * 0.985 / Wd, aw * 0.985 / Hd
        a, b = mi[0] * su, ax[0] * sv; d, e = mi[1] * su, ax[1] * sv
        scr = Image.fromarray(self.frames[i]).transform(
            (Wd, Hd), Image.AFFINE, (a, b, cx - a * Wd / 2 - b * Hd / 2, d, e, cy - d * Wd / 2 - e * Hd / 2), resample=Image.BICUBIC)
        lay = self.still.copy(); lay.paste(scr, (x0, y0))
        return Image.composite(lay, self.still, self.mask)

def _screen_tools(ref):
    """화면 영역 좌표·마스크(노치 제외) 준비"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    k = ref.width / 1024
    x0, y0, x1, y1 = [round(v * k) for v in SCREEN_RECT]
    g = np.asarray(ref.convert("L"))
    rect = Image.new("L", ref.size, 0)
    ImageDraw.Draw(rect).rounded_rectangle((x0, y0, x1, y1), radius=round(SCREEN_RADIUS * k), fill=255)
    dark = np.zeros(g.shape, np.uint8); top = y0 + round(60 * k); dark[:top] = (g[:top] < 70) * 255
    dark = np.asarray(Image.fromarray(dark).filter(ImageFilter.MaxFilter(7)))
    mask = Image.fromarray(np.clip(np.asarray(rect).astype(int) - dark, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    return k, (x0, y0, x1 - x0, y1 - y0), mask

def _rounded(size, r):
    from PIL import Image, ImageDraw
    m = Image.new("L", size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=max(1, round(r)), fill=255)
    return m

def _scaled_about(scr, s, cx, cy, bg):
    """화면 이미지를 (cx, cy) 기준으로 s배 확대/축소 (화면 크기 유지)"""
    from PIL import Image
    w, h = scr.size
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    im = scr.resize((nw, nh), Image.LANCZOS)
    out = Image.new("RGB", (w, h), bg)
    out.paste(im, (round(cx - cx * s), round(cy - cy * s)))
    return out

def _app_transition(out_scr, in_scr, kind, ox, oy, p, k):
    """화면 크기 이미지 두 장을 섞어 전환 중인 화면을 만듦. (ox, oy)는 화면 안 아이콘 중심, p는 0→1"""
    from PIL import Image, ImageEnhance
    w, h = out_scr.size
    e = _ease_out(p)
    icon, r_full, r_icon = ICON * k, SCREEN_RADIUS * k, 14 * k
    if kind == "fade":
        base = _scaled_about(out_scr, 1 - 0.04 * e, w / 2, h / 2, (0, 0, 0))
        return Image.blend(base, in_scr, _ease(min(1.0, p * 1.15)))
    if kind == "open":
        under = ImageEnhance.Brightness(_scaled_about(out_scr, 1 + 0.08 * e, ox, oy, (0, 0, 0))).enhance(1 - 0.35 * e)
        top_scr, alpha = in_scr, min(1.0, p * 3)
        rx = (ox - icon / 2) * (1 - e); ry = (oy - icon / 2) * (1 - e)
        rw = icon + (w - icon) * e; rh = icon + (h - icon) * e; rr = r_icon + (r_full - r_icon) * e
    else:  # close
        under = ImageEnhance.Brightness(_scaled_about(in_scr, 1.08 - 0.08 * e, ox, oy, (0, 0, 0))).enhance(0.65 + 0.35 * e)
        top_scr, alpha = out_scr, 1 - max(0.0, (e - 0.6) / 0.4)
        rx = (ox - icon / 2) * e; ry = (oy - icon / 2) * e
        rw = w + (icon - w) * e; rh = h + (icon - h) * e; rr = r_full + (r_icon - r_full) * e
    rw, rh = max(2, round(rw)), max(2, round(rh))
    card = top_scr.resize((rw, rh), Image.LANCZOS)
    m = _rounded((rw, rh), rr)
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    under.paste(card, (round(rx), round(ry)), m)
    return under

def render_phone(cuts, out, tail=0.0):
    """컷 1~7을 하나의 연속 장면으로 렌더링. cuts: [(이름, 길이, 종류, 파일들)]"""
    from PIL import Image
    srcs = []
    for name, L, kind, paths in cuts:
        if kind == "scroll": srcs.append(_Scroll(paths[0], paths[1], L))
        elif kind == "anim": srcs.append(_Anim(paths[0], paths[1], L))
        elif kind == "overlay":
            fit, src = OVERLAY[name]
            srcs.append(_Scroll(paths[0], paths[1], L, fit=fit, src=src, trail=0))
        else:                srcs.append(_Still(paths[0]))
    ref = srcs[0].at(0)
    k, (x0, y0, sw, sh), smask = _screen_tools(ref)
    for (name, L, *_), src in zip(cuts, srcs):          # 각 컷이 끝났을 때 화면 (요약 컷 썸네일용)
        shot = ref.copy(); bx = (x0, y0, x0 + sw, y0 + sh)
        shot.paste(src.at(L - 1.0 / FPS).crop(bx), (x0, y0), smask.crop(bx)); shot.save(endshot(name))
    total = sum(c[1] for c in cuts)
    starts = [sum(c[1] for c in cuts[:i]) for i in range(len(cuts))]
    n = int(round((total + tail) * FPS))
    proc = _pipe(out)
    tails = []
    for fi in range(n):
        T = fi / FPS
        ci = max(i for i in range(len(cuts)) if starts[i] <= T + 1e-9)
        t = T - starts[ci]
        cur = srcs[ci].at(t)
        name = cuts[ci][0]
        if ci > 0 and name in PHONE_TRANS and t < APP_SEC:
            kind, ix, iy = PHONE_TRANS[name]
            prev = srcs[ci - 1].at(cuts[ci - 1][1] + t)          # 앞 화면은 계속 움직이는 상태로
            box = (x0, y0, x0 + sw, y0 + sh)
            ox = (ix * k - x0) if ix is not None else sw / 2
            oy = (iy * k - y0) if iy is not None else sh / 2
            scr = _app_transition(prev.crop(box), cur.crop(box), kind, ox, oy, t / APP_SEC, k)
        else:
            scr = cur.crop((x0, y0, x0 + sw, y0 + sh))
        # 휴대폰 테두리·책상은 항상 같은 기준 이미지(첫 컷)에서 → 컷이 바뀌어도 바깥은 한 픽셀도 안 변함
        frame = ref.copy(); frame.paste(scr, (x0, y0), smask.crop((x0, y0, x0 + sw, y0 + sh)))
        z = PHONE_ZOOM[0] + (PHONE_ZOOM[1] - PHONE_ZOOM[0]) * min(T / total, 1.0)
        img_out = frame.resize((W, VID_H), Image.LANCZOS, box=_box(frame.width, "", z))
        if T >= total - 1e-9: tails.append(img_out)            # 요약 컷과 겹칠 '움직이는' 마지막 구간
        else: proc.stdin.write(img_out.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")
    return tails

# 엔딩 저장공간 막대 애니메이션 (Flow 영상, 카메라 고정 — 첫 장면을 base에 맞춰 측정)
GAUGE_FIT = (0.8, 224, 0)
GAUGE_SRC = (0.4, 3.25)        # 사용 구간: 3.5초 이후 노란 구간이 사라졌다 다시 생기는 오류가 있어 그 전까지만
WARN_BOX = (614, 443, 654, 480)  # 빨간 경고 삼각형 영역(원본 1024 기준) — 영상 속에서 깜빡여서 직접 처리
WARN_FADE = (1.3, 1.7)         # 영상 시각 기준: 막대가 줄기 시작하면 경고 삼각형이 한 번만 사라짐

def render_ending_gauge(paths, L, out, cta_L, cta_out, blend_frames=None, z0=1.0, z1=1.05, z2=1.08):
    """엔딩: 휴대폰 화면 속 저장공간 막대가 실제로 줄어드는 영상(base_anim)을 화면 자리에 합성.
    경고 삼각형은 영상에서 깜빡이므로 그 영역만 정지 이미지(base 있음 / base_after 없음)로 한 번 부드럽게 사라지게 처리.
    이어지는 저장 유도 컷은 마지막 화면을 그대로 이어받아 확대만 계속 (화면 상태가 끊기지 않음)."""
    from PIL import Image
    after_still, before_still, clip_path = paths
    a_im = Image.open(after_still).convert("RGB"); b_im = Image.open(before_still).convert("RGB")
    src = _Scroll(before_still, clip_path, L, fit=GAUGE_FIT, src=GAUGE_SRC, trail=0)
    kk = b_im.width / 1024; box = tuple(round(v * kk) for v in WARN_BOX)
    warn_on, warn_off = b_im.crop(box), a_im.crop(box)
    a, b = GAUGE_SRC
    n = int(L * FPS); proc = _pipe(out); comp = None
    for i in range(n):
        t = i / FPS
        tc = a + t * (b - a) / L
        comp = src.at(t).copy()
        al = 1 - _ease(min(max((tc - WARN_FADE[0]) / (WARN_FADE[1] - WARN_FADE[0]), 0), 1))
        comp.paste(Image.blend(warn_off, warn_on, al), box[:2])
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        fr = comp.resize((W, VID_H), Image.LANCZOS, box=_box(comp.width, "", z))
        if blend_frames and i < int(OUTRO_BLEND * FPS):
            fr = Image.blend(blend_frames[min(i, len(blend_frames) - 1)], fr, _ease(i / max(int(OUTRO_BLEND * FPS) - 1, 1)))
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")
    m = int(cta_L * FPS); proc = _pipe(cta_out)
    for i in range(m):
        z = z1 + (z2 - z1) * _ease(i / max(m - 1, 1))
        proc.stdin.write(comp.resize((W, VID_H), Image.LANCZOS, box=_box(comp.width, "", z)).tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {cta_out}")

def render_ending_wipe(paths, L, out, blend_frames=None, at=1.3, dur=0.9, z0=1.0, z1=1.05):
    """엔딩: 휴대폰 화면 안에서만 저장공간 막대가 오른쪽부터 줄어들며 비워짐 (base → base_after)"""
    from PIL import Image
    after = Image.open(paths[0]).convert("RGB"); before = Image.open(paths[1]).convert("RGB")
    k, (x0, y0, sw, sh), smask = _screen_tools(before)
    n = int(L * FPS); proc = _pipe(out)
    feather = 40 * k
    for i in range(n):
        t = i / FPS
        p = _ease(min(max((t - at) / dur, 0.0), 1.0))
        if p <= 0: frame = before
        elif p >= 1: frame = after
        else:
            edge = x0 + sw + feather - p * (sw + 2 * feather)        # 오른쪽 → 왼쪽
            row = [max(0, min(255, int(255 * ((x - edge) / feather + 0.5)))) for x in range(before.width)]
            m = Image.new("L", (before.width, 1)); m.putdata(row)
            m = Image.composite(m.resize(before.size), Image.new("L", before.size, 0), smask)
            frame = Image.composite(after, before, m)
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        fr = frame.resize((W, VID_H), Image.LANCZOS, box=_box(frame.width, "", z))
        if blend_frames and i < int(OUTRO_BLEND * FPS):
            fr = Image.blend(blend_frames[min(i, len(blend_frames) - 1)], fr, _ease(i / max(int(OUTRO_BLEND * FPS) - 1, 1)))
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

# ------------------------------------------------------------------ 자막 (ASS)
def ts(s): return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"

BODY_STEP = 62     # 여러 줄 자막의 줄 간격(px) = 상자 높이(Arial 42 글자 줄 + 위아래 여백 10씩, 실측 62px) → 상자가 틈·겹침 없이 딱 맞닿음

def make_ass(starts, total):
    body_margin = BOT_H + int(VID_H * 0.07)       # 영상 영역 아래쪽 7% 지점 (영상 화면 안 하단)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Arial,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,90,100,0,0,1,0,0,8,24,24,{(TOP_H - 50*2 - 14)//2},1
Style: Body,Arial,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,3,10,0,2,40,40,{body_margin},1
Style: Label,Arial,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,3,0,5,0,0,0,1
Style: Step,Arial,30,&H00FFFFFF,&H00FFFFFF,&H00F0C878,&H00F0C878,-1,0,0,0,100,100,2,0,3,8,0,7,0,0,0,1
Style: Item,Arial,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,95,100,0,0,1,0,0,4,0,0,0,1
Style: Src,Arial,16,&H00909090,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    title = "\\N".join(f"{{\\c{c}}}{t}" for t, c in zip(TITLE_LINES, TITLE_COLORS))
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{title}")
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Src,,0,0,0,,{{\\pos({W//2},{TOP_H-18})}}{SRC_NOTE}")
    for (name, L, kind, _, subs, _, step), s0 in zip(CUTS, starts):
        e0 = s0 + L
        pos = f"\\an8\\pos({W//2},{TOP_H + 22})" if kind == "recap" else ""   # 요약 컷은 제목을 위쪽에 (목록과 겹치지 않게)
        if kind != "recap":
            # 여러 줄 자막은 줄마다 따로 상자를 그려 위치를 고정 (한 덩어리로 쓰면 상자끼리 겹쳐 보임)
            #   SUB_BY_PART 컷은 마디가 시작될 때 그 줄이 바로 밑에 나타나고, 앞 줄은 그대로 유지
            k = [c[0] for c in CUTS].index(name)
            offs = [off for (_, off, _) in NARR[k][0]] if (NARR and name in SUB_BY_PART) else [0.0] * len(subs)
            yb = H - body_margin
            for j, line in enumerate(subs):
                y = yb - (len(subs) - 1 - j) * BODY_STEP
                t0 = s0 + (offs[j] if (j > 0 and j < len(offs)) else 0.0)
                ev.append(f"Dialogue: 1,{ts(t0)},{ts(e0)},Body,,0,0,0,,{{\\an2\\pos({W // 2},{y})\\fad(120,0)}}{line}")
        else:
            ev.append(f"Dialogue: 1,{ts(s0)},{ts(e0)},Body,,0,0,0,,{{\\fad(120,0){pos}}}" + "\\N".join(subs))
        if step:   # 설명서 느낌: 영상 영역 왼쪽 위 STEP 배지
            ev.append(f"Dialogue: 2,{ts(s0)},{ts(e0)},Step,,0,0,0,,{{\\pos(28,{TOP_H + 26})}}{step}")
        if kind == "recap":
            for k, (_, text, t_on) in enumerate(RECAP_ITEMS):
                y = TOP_H + RECAP_TOP + k * RECAP_ROW_H + RECAP_ROW_H // 2
                ev.append(f"Dialogue: 1,{ts(s0)},{ts(e0)},Item,,0,0,0,,{{\\pos(190,{y})\\c&H00666666&\\fad(450,0)}}{k+1}. {text}")
                ev.append(f"Dialogue: 2,{ts(s0 + t_on)},{ts(e0)},Item,,0,0,0,,{{\\pos(190,{y})\\fad(150,0)}}{k+1}. {text}")
    with open(f"{WORK}/subs.ass", "w", encoding="utf-8") as f:
        f.write(head + "\n".join(ev) + "\n")

# ------------------------------------------------------------------ 오디오
def mean_db(path, start=0.0, length=None):
    """오디오 평균 음량(dBFS) 측정"""
    cmd = ["ffmpeg", "-hide_banner", "-ss", f"{start}", "-i", path]
    if length: cmd += ["-t", f"{length}"]
    out = subprocess.run(cmd + ["-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "mean_volume:" in line:
            return float(line.split("mean_volume:")[1].split("dB")[0])
    return -20.0

def max_db(path, start=0.0, length=None):
    """오디오 최대 음량(dBFS)"""
    cmd = ["ffmpeg", "-hide_banner", "-ss", f"{start}", "-i", path]
    if length: cmd += ["-t", f"{length}"]
    out = subprocess.run(cmd + ["-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "max_volume:" in line:
            return float(line.split("max_volume:")[1].split("dB")[0])
    return -20.0

def find_bgm():
    """폴더에서 파일명이 BGM_SUFFIX('bgm.mp3')로 끝나는 파일을 찾음. 정확히 1개여야 함."""
    hits = sorted(f for f in os.listdir(".") if f.lower().endswith(BGM_SUFFIX.lower()))
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        sys.exit(f"\n[오류] '{BGM_SUFFIX}'로 끝나는 파일이 여러 개입니다: {hits}\n"
                 f"       이번 영상에 쓸 BGM 하나만 남기고 나머지는 이름을 바꾸거나 다른 폴더로 옮기세요.")
    audio = [f for f in os.listdir(".") if f.lower().endswith((".mp3", ".m4a", ".wav"))]
    if BGM_REQUIRED:
        sys.exit(f"\n[오류] '{BGM_SUFFIX}'로 끝나는 BGM 파일이 없습니다. 폴더의 오디오 파일: {audio or '없음'}\n"
                 f"       예) ju_party_bgm.mp3 처럼 파일명 끝을 'bgm.mp3'로 바꿔 주세요.")
    print("   [안내] BGM 파일 없음 — BGM 없이 만듭니다")
    return None

def _tts_cmd():
    # edge-tts 실행 방법: 명령어가 PATH에 있으면 그대로, 없으면 'python -m edge_tts'로 (Git Bash에서 흔함)
    if shutil.which("edge-tts"): return ["edge-tts"]
    if importlib.util.find_spec("edge_tts"): return [sys.executable, "-m", "edge_tts"]
    return None

def _estimate(text):
    """edge-tts가 없을 때(미리보기) 대략적인 말 길이 추정"""
    words = len(text.split())
    pauses = sum(text.count(c) for c in ",.?!") - 1
    return 0.2 + words * 0.28 + max(pauses, 0) * 0.2      # 실제 en-US-AriaNeural 측정치 기준 (8단어 ≈ 2.3초)

def prepare_narration():
    """컷마다 나레이션을 먼저 만들고 길이를 잼 → [(마디 목록[(wav 또는 None, 컷 안 시작 시각, 길이)], 말 전체 길이)]"""
    tts = _tts_cmd() if NARRATION else None
    if NARRATION and tts is None:
        print("   [안내] edge-tts가 없어 나레이션 없이 만듭니다 (pip install edge-tts) — 컷 길이는 추정값")
    result = []
    for c in CUTS:
        name, text = c[0], c[5]
        parts = text if isinstance(text, list) else [text]
        items, t = [], NARR_LEAD
        for j, part in enumerate(parts):
            wav = None
            if tts and os.path.exists(f"{WORK}/n{name}_{j}.wav"):   # 2026-10-12: 예전에 만든 Aria 나레이션 재사용(edge-tts 403 대응)
                wav = f"{WORK}/n{name}_{j}.wav"
                print(f"   [나레이션] 기존 파일 재사용: {wav}")
                d = duration(wav)
            elif tts:
                mp3, wav = f"{WORK}/n{name}_{j}.mp3", f"{WORK}/n{name}_{j}.wav"
                try:
                    # '-10%'처럼 '-'로 시작하는 값은 따로 넘기면 옵션으로 오해받으므로 '--rate=-10%' 한 덩어리로 넘김
                    run([*tts, "--voice", VOICE, f"--rate={NARR_RATE.get(name, RATE)}", "--text", part, "--write-media", mp3])
                except subprocess.CalledProcessError:
                    sys.exit("\n[오류] edge-tts 나레이션 생성 실패 (인터넷 연결 확인). 나레이션 없이 만들려면 NO_TTS=1 로 실행")
                run(["ffmpeg", "-y", "-i", mp3, "-af",
                     "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                     "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                     "-ar", "44100", "-ac", "2", wav])
                d = duration(wav)
            else:
                d = _estimate(part)
                r = NARR_RATE.get(name, RATE)                      # 말 속도 조정분 반영 (예: -10% → 1/0.9배 길어짐)
                d /= 1 + int(r.replace("%", "")) / 100
            items.append((wav, t, d))
            t += d + (PART_GAP.get(name, RECAP_GAP) if j < len(parts) - 1 else 0)
        result.append((items, t - NARR_LEAD))
    return result

def make_audio(starts, total):
    """나레이션(선택) + BGM(선택). 나레이션은 prepare_narration()에서 이미 만들어 둔 파일을 배치."""
    voice = any(w for items, _ in NARR for (w, _, _) in items)
    bgm = BGM_PATH
    inputs = ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
    fc, vlabels, idx, wavs = "", [], 1, []
    if voice:
        for (items, _), s0 in zip(NARR, starts):
            for wav, off, d in items:
                ms = int((s0 + off) * 1000)
                wavs.append(wav)
                inputs += ["-i", wav]
                fc += f"[{idx}:a]adelay={ms}|{ms}[n{idx}];"; vlabels.append(f"[n{idx}]"); idx += 1
        # 나레이션 전체를 한 트랙으로 합침 (무음 바탕 포함 → 영상 전체 길이)
        fc += (f"[0:a]{''.join(vlabels)}amix=inputs={len(vlabels)+1}:normalize=0,"
               f"volume={VOICE_GAIN},atrim=0:{total:.2f}[voice];")
    if bgm:
        print(f"   [BGM] {bgm} 사용 ({BGM_START}초 지점부터)")
        import math
        b_db = mean_db(bgm, BGM_START, total)                     # 실제로 쓰는 구간의 BGM 음량
        if voice:
            # 나레이션 평균 음량(말하는 부분만) = 각 문장 파일 음량의 파워 평균 + 보정
            p = sum(10 ** (mean_db(w) / 10) for w in wavs) / len(wavs)
            v_db = 10 * math.log10(p) + 20 * math.log10(VOICE_GAIN)
            target = v_db - BGM_BELOW_VOICE_DB
            print(f"   [음량] 나레이션 {v_db:.1f} dB → BGM 목표 {target:.1f} dB (항상 일정, {BGM_BELOW_VOICE_DB} dB 아래)")
        else:
            target = BGM_LEVEL_ALONE_DB
            print(f"   [음량] 나레이션 없음 → BGM 목표 {target:.1f} dB")
        gain_db = target - b_db
        inputs += ["-stream_loop", "-1", "-i", bgm]
        fc += (f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,"
               f"atrim=start={BGM_START},asetpts=PTS-STARTPTS,atrim=0:{total:.2f},"
               f"volume={gain_db:.2f}dB,afade=t=in:st=0:d={BGM_FADE_IN},"
               f"afade=t=out:st={total-1.5:.2f}:d=1.5[bgm];")
        idx += 1
    # 효과음: Flow 영상에 들어 있던 소리를 영상 화면과 같은 박자로 (음소거하지 않음)
    sfx = []
    for name, path, (a, b), ext in CLIP_AUDIO():
        k = [c[0] for c in CUTS].index(name)
        s0, L = starts[k], CUTS[k][1]
        speed = (b - a) / L
        b2 = b + ext * speed                                   # 다음 화면으로 넘어가는 동안 이어지는 부분
        peak = max_db(path, a, b2 - a)
        gain = max(-20.0, min(20.0, SFX_PEAK_DB - peak))
        tempo, chain = speed, []
        while tempo > 2.0: chain.append("atempo=2.0"); tempo /= 2.0
        while tempo < 0.5: chain.append("atempo=0.5"); tempo /= 0.5
        chain.append(f"atempo={tempo:.4f}")
        dur = L + ext
        ms = int(s0 * 1000)
        inputs += ["-i", path]
        fc += (f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=start={a}:end={b2:.3f},"
               f"asetpts=PTS-STARTPTS,{','.join(chain)},volume={gain:.1f}dB,"
               f"afade=t=out:st={max(dur - 0.15, 0):.3f}:d=0.15,adelay={ms}|{ms}[sfx{idx}];")
        sfx.append(f"[sfx{idx}]"); idx += 1
        print(f"   [효과음] 컷 {name}: {os.path.basename(path)} {a}~{b2:.2f}s → {speed:.2f}배속, {gain:+.1f} dB")
    for path, a, b, name, rel in SFX_EXTRA:
        k = [c[0] for c in CUTS].index(name)
        t0 = max(0.0, starts[k] + CUTS[k][1] + rel)
        gain = max(-20.0, min(20.0, SFX_PEAK_DB - max_db(path, a, b - a)))
        ms = int(t0 * 1000)
        inputs += ["-i", path]
        fc += (f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=start={a}:end={b},"
               f"asetpts=PTS-STARTPTS,volume={gain:.1f}dB,afade=t=out:st={b - a - 0.15:.3f}:d=0.15,"
               f"adelay={ms}|{ms}[sfx{idx}];")
        sfx.append(f"[sfx{idx}]"); idx += 1
        print(f"   [효과음] {os.path.basename(path)} {a}~{b}s → 영상 {t0:.2f}초에 원래 속도로, {gain:+.1f} dB")
    mix = ["[voice]" if voice else "[0:a]"] + (["[bgm]"] if bgm else []) + sfx
    fc += "".join(mix) + (f"amix=inputs={len(mix)}:normalize=0" if len(mix) > 1 else "anull")
    fc += f",atrim=0:{total:.2f}[a]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[a]",
         "-c:a", "aac", "-b:a", "160k", f"{WORK}/audio.m4a"])

# ------------------------------------------------------------------ 메인
def main():
    global NARR, CUTS, RECAP_ITEMS
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None: sys.exit(f"{tool} 없음")
    for c in CUTS:
        for p in c[3]:
            if p.startswith(WORK): continue          # 스크롤 컷이 만들어 주는 중간 파일
            if not os.path.exists(p): sys.exit(f"[missing] {p}")
    try:
        import numpy  # noqa: F401
    except ImportError:
        sys.exit("numpy 필요 (python -m pip install numpy) — 스크롤 영상 합성에 사용")
    global LOGO_OK
    LOGO_OK = os.path.exists(LOGO_FILE)
    if not LOGO_OK:
        print(f"   [경고] {LOGO_FILE} 없음 → 하단 채널 바를 검은색으로 만듭니다 (업로드용은 로고 넣고 다시 실행)")
    global BGM_PATH
    BGM_PATH = find_bgm()          # 영상 렌더링 전에 먼저 확인 (문제 있으면 바로 멈춤)

    # 1) 나레이션을 먼저 만들고 길이를 재서 2) 컷 길이를 정함 (말이 겹치거나 쉼 없이 이어지지 않게)
    NARR = prepare_narration()
    newcuts = []
    for k, (c, (items, speech)) in enumerate(zip(CUTS, NARR)):
        L = max(MIN_LEN.get(c[2], 2.5), NARR_LEAD + speech + NARR_TAIL)
        if k == len(CUTS) - 1: L = max(L, NARR_LEAD + speech + END_HOLD)
        L = round(L * FPS) / FPS                       # 프레임 단위로 맞춤
        newcuts.append((c[0], L) + tuple(c[2:]))
        if c[2] == "recap":                            # 요약: 각 마디가 시작될 때 체크 표시
            RECAP_ITEMS = [(p, txt, off) for (p, txt, _), (_, off, _) in zip(RECAP_ITEMS, items)]
    CUTS = newcuts
    starts, t = [], 0.0
    for c in CUTS:
        starts.append(round(t, 3)); t += c[1]
    total = round(t, 3)
    print("컷 길이: " + ", ".join(f"{c[0]}={c[1]:.2f}s" for c in CUTS))
    print(f"총 길이 {total:.1f}s")
    if not 30 <= total <= 40: print("   [경고] 총 길이가 30~40초 밖입니다 — 문장 길이를 확인하세요")

    phone = [(c[0], c[1], c[2], c[3]) for c in CUTS if c[2] in ("single", "scroll", "anim", "overlay", "reveal")]
    assert [c[0] for c in phone] == [c[0] for c in CUTS[:len(phone)]], "휴대폰 장면 컷은 앞쪽에 연속으로 있어야 함"
    segs = [f"{WORK}/seg_phone.mp4"]
    tail = render_phone(phone, segs[0], tail=PHONE_TAIL)          # 컷 1~7 연속 장면 + 겹칠 꼬리 프레임
    prev_frames = tail
    for (name, L, kind, paths, *_ ) in CUTS[len(phone):]:
        out = f"{WORK}/seg_{name}.mp4"
        if kind == "recap":
            render_recap(paths, L, out, blend_from=prev_frames)
        elif kind == "ending":
            cta = next(c for c in CUTS if c[2] == "cta")
            cta_out = f"{WORK}/seg_{cta[0]}.mp4"
            render_ending_gauge(paths, L, out, cta[1], cta_out, blend_frames=[_last_frame(segs[-1])])
        elif kind == "cta":
            pass                                   # 엔딩에서 함께 렌더링 (마지막 화면을 이어받음)
        segs.append(out)

    # 한글·공백 경로 대비: UTF-8로 쓰고, 목록 파일과 같은 폴더 기준 상대 경로만 기록
    with open(f"{WORK}/list.txt", "w", encoding="utf-8") as f:
        for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt",
         "-c", "copy", f"{WORK}/video_area.mp4"])

    make_ass(starts, total)
    make_audio(starts, total)

    ass = f"{WORK}/subs.ass".replace("\\", "/").replace(":", "\\:")
    if LOGO_OK:
        fc = (f"[0:v]pad={W}:{H}:0:{TOP_H}:black[p];"
              f"[2:v]scale={W}:-2,crop={W}:{BOT_H}:0:{LOGO_CROP_Y}[logo];"
              f"[p][logo]overlay=0:{H-BOT_H},ass={ass}[v]")
        logo_in = ["-loop", "1", "-i", LOGO_FILE]
    else:
        fc = f"[0:v]pad={W}:{H}:0:{TOP_H}:black,ass={ass}[v]"
        logo_in = []
    run(["ffmpeg", "-y", "-i", f"{WORK}/video_area.mp4", "-i", f"{WORK}/audio.m4a",
         *logo_in,
         "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart",
         f"{VID}_final.mp4"])
    print(f"\n완료: {VID}_final.mp4 ({total:.1f}s)")

if __name__ == "__main__":
    main()
