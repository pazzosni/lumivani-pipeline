#!/usr/bin/env python3
"""
1003-01편 자동 조립 — "AI 사진 편집으로 여행 사진 살리는 3가지"
  이미지 6장(cut2~cut7) → 11컷 · 35.5초 · 720x1280 세로 숏폼 (build_A.py 레이아웃 계승)

  - 컷 길이·순서는 CUTS 표 그대로 (시트 '프롬프트기록'의 시작~끝과 동일)
  - 1장 컷: 천천히 확대(5%)되는 정지 이미지
  - after 컷(3·5·7): before 위로 빛줄기가 쓸고 지나가며 after로 바뀌는 전환 이펙트
  - 비교 컷(3b·5b·7b): before / after 나란히 + 라벨
  - 아웃트로: after 3장 세로 3분할
  - cut6·cut7: 같은 영역으로 확대해 컵·크루아상만 크게 (cut7 오른쪽 위 배경 변형 제거)
  - (선택) edge-tts 설치돼 있으면 영어 나레이션 자동 생성 / bgm.mp3 있으면 깔기

필요 파일(이 스크립트와 같은 폴더): 1003-01_cut2.png ~ 1003-01_cut7.png, LUMIVANI_background.png
BGM: 파일명이 bgm.mp3로 끝나는 파일 1개 (예: ju_party_bgm.mp3) — 없거나 여러 개면 멈춤
권장: python -m pip install pillow edge-tts  (Pillow = 떨림 없는 확대, edge-tts = 나레이션)
출력: 1003-01_final.mp4
"""
import os, subprocess, shutil, sys, importlib.util, glob

os.chdir(os.path.dirname(os.path.abspath(__file__)))
VID = "1003-01"
WORK = "work_" + VID
os.makedirs(WORK, exist_ok=True)

W, H = 720, 1280
TOP_H, VID_H, BOT_H = 300, 772, 208           # 상단 제목 바 / 영상 영역 / 하단 채널 바
FPS = 30
TITLE_LINES = ["SAVE YOUR TRAVEL PHOTOS", "WITH AI"]
TITLE_COLORS = ["&H00FFFFFF", "&H00C9A0FF"]   # 흰색 / 연핑크 (BGR)
LOGO_FILE = "LUMIVANI_background.png"   # 하단 바에 넣는 채널 로고 이미지 (1600x900)
LOGO_CROP_Y = 105                       # 720폭으로 줄였을 때 로고+슬로건이 하단 바 가운데 오도록 자르는 위치
SRC_NOTE = "Images made with Nano Banana Pro (Google Flow)"

NARRATION = True        # edge-tts가 있으면 나레이션 생성, 없으면 자동으로 건너뜀
VOICE, RATE = "en-US-AriaNeural", "+0%"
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

# before→after 전환 이펙트 (빛줄기가 왼쪽→오른쪽으로 쓸고 지나가며 after가 드러남)
REVEAL_SEC = 0.9                 # 전환 시간
REVEAL_FEATHER = 28              # 경계 부드러움(px)
REVEAL_GLOW = (120, 255, 235)    # 빛줄기 색 (루미바니 청록 계열)

# cut6·cut7 확대 영역 (원본 1024px 기준: x, y, 한 변)
ZOOM_CAFE = (180, 384, 640)

def img(n): return f"{VID}_cut{n}.png"

# (컷이름, 길이(초), 종류, 이미지들, 자막, 나레이션)
CUTS = [
    ("1",  3.0, "single",  [img(3)],          ["3 QUICK AI FIXES"],             "Save your travel photos with AI."),
    ("2",  3.0, "single",  [img(2)],          ["1. TOO MANY PEOPLE?"],          "Too many people in your shot?"),
    ("3",  3.5, "reveal",  [img(3), img(2)],          ["ASK AI: REMOVE THE CROWD"],     "Ask AI to remove the crowd."),
    ("3b", 3.0, "compare", [img(2), img(3)],  ["CROWD: GONE"],             "Before, and after."),
    ("4",  3.0, "single",  [img(4)],          ["2. GRAY SKY RUINED IT?"],       "Gray sky ruined the view?"),
    ("5",  3.5, "reveal",  [img(5), img(4)],          ["ASK AI: FIX THE SKY"],          "Ask AI to fix the sky."),
    ("5b", 3.0, "compare", [img(4), img(5)],  ["SKY: FIXED"],             "Before, and after."),
    ("6",  3.0, "single",  [img(6)],          ["3. TOO DARK TO POST?"],         "Too dark to post?"),
    ("7",  3.5, "reveal",  [img(7), img(6)],          ["ASK AI: BRIGHTEN IT"],          "Ask AI to brighten it."),
    ("7b", 3.0, "compare", [img(6), img(7)],  ["LIGHT: FIXED"],             "Before, and after."),
    ("8",  4.0, "outro",   [img(3), img(5), img(7)], ["SAVE THIS FOR", "YOUR NEXT TRIP"], "Save this for your next trip."),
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
    if path in (img(6), img(7)):
        x, y, s = ZOOM_CAFE
        return f"crop={s}:{s}:{x}:{y},"
    return ""

# ------------------------------------------------------------------ 컷 렌더링 (영상 영역 720x772)
def _box(src_w, path, z):
    """확대 배율 z일 때 원본에서 잘라올 영역 (소수점 좌표)"""
    if path in (img(6), img(7)):
        x0, y0, side = ZOOM_CAFE
    else:
        x0, y0, side = 0, 0, src_w
    cx, cy = x0 + side / 2, y0 + side / 2
    bw, bh = side * W / VID_H / z, side / z
    return (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)

def _ease(t): return t * t * (3 - 2 * t)          # smoothstep 가감속

def render_single(path, L, out, z0=1.0, z1=1.05, before=None):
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
    n, nr = int(L * FPS), int(REVEAL_SEC * FPS)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{VID_H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    for i in range(n):
        z = z0 + (z1 - z0) * _ease(i / max(n - 1, 1))
        frame = src.resize((W, VID_H), Image.LANCZOS, box=_box(src.width, path, z))
        if bsrc is not None and i < nr:
            p = _ease(i / max(nr - 1, 1))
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
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0: sys.exit(f"ffmpeg 실패: {out}")

COMPARE_ANIM = 0.6      # after 화면 → 비교 화면 전환 시간(초): after 사진이 오른쪽 칸으로 줄어들며 이동
OUTRO_BLEND = 0.5       # 비교 화면 → 아웃트로 전환 시간(초): 이전 화면에서 부드럽게 겹쳐 바뀜
BG_RGB = (17, 17, 17)   # 비교 화면 배경색

def _src_square(path, src_w):
    """이미지에서 실제로 쓰는 정사각형 영역 (cut6·7은 확대 영역)"""
    return ZOOM_CAFE if path in (img(6), img(7)) else (0, 0, src_w)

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
    """아웃트로: after 3장 세로 3분할. 직전 비교 화면에서 검은 화면 없이 부드럽게 겹쳐 바뀜."""
    from PIL import Image
    third = W // 3
    final = Image.new("RGB", (W, VID_H))
    for k, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        sqim = _crop_resize(im, p, VID_H, VID_H, 1.0)
        final.paste(sqim.crop(((VID_H - third) // 2, 0, (VID_H - third) // 2 + third, VID_H)), (k * third, 0))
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

# ------------------------------------------------------------------ 자막 (ASS)
def ts(s): return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"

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
Style: Src,Arial,16,&H00909090,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    title = "\\N".join(f"{{\\c{c}}}{t}" for t, c in zip(TITLE_LINES, TITLE_COLORS))
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{title}")
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Src,,0,0,0,,{{\\pos({W//2},{TOP_H-18})}}{SRC_NOTE}")
    label_y = TOP_H + (VID_H - 356) // 2 - 26
    for (name, L, kind, _, subs, _), s0 in zip(CUTS, starts):
        e0 = s0 + L
        ev.append(f"Dialogue: 1,{ts(s0)},{ts(e0)},Body,,0,0,0,," + "\\N".join(subs))   # 컷 경계에서 자막이 끊기지 않고 바로 교체
        if kind == "compare":
            la = s0 + COMPARE_ANIM                     # 칸 이동이 끝난 뒤 라벨 등장
            ev.append(f"Dialogue: 1,{ts(la)},{ts(e0)},Label,,0,0,0,,{{\\fad(150,0)\\pos(178,{label_y})}}BEFORE")
            ev.append(f"Dialogue: 1,{ts(la)},{ts(e0)},Label,,0,0,0,,{{\\fad(150,0)\\pos(542,{label_y})\\c&H0080FF80&}}AFTER")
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

def make_audio(starts, total):
    """나레이션(선택) + BGM(선택). 둘 다 없으면 무음 트랙."""
    # edge-tts 실행 방법: 명령어가 PATH에 있으면 그대로, 없으면 'python -m edge_tts'로 (Git Bash에서 흔함)
    if shutil.which("edge-tts"):
        tts = ["edge-tts"]
    elif importlib.util.find_spec("edge_tts"):
        tts = [sys.executable, "-m", "edge_tts"]
    else:
        tts = None
    voice = NARRATION and (tts is not None or os.path.exists(f"{WORK}/n{CUTS[0][0]}.wav"))
    if NARRATION and not voice:
        print("   [안내] edge-tts가 없어 나레이션 없이 만듭니다 (pip install edge-tts)")
    bgm = BGM_PATH
    inputs = ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
    fc, vlabels, idx, wavs = "", [], 1, []
    if voice:
        for (name, L, *_ , text), s0 in zip(CUTS, starts):
            mp3, wav = f"{WORK}/n{name}.mp3", f"{WORK}/n{name}.wav"
            if os.path.exists(wav):      # 2026-10-12: 예전에 만든 Aria 나레이션 재사용(edge-tts 403 대응)
                print(f"   [나레이션] 기존 파일 재사용: {wav}")
            else:
                run([*tts, "--voice", VOICE, "--rate", RATE, "--text", text, "--write-media", mp3])
                run(["ffmpeg", "-y", "-i", mp3, "-af",
                     "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                     "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                     "-ar", "44100", "-ac", "2", wav])
            d = duration(wav)
            if d > L - 0.3:
                print(f"   [경고] 컷 {name} 나레이션 {d:.2f}s > 컷 {L}s — 문장을 줄이거나 컷을 늘리세요")
            ms = int((s0 + 0.2) * 1000)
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
        fc += ("[voice][bgm]" if voice else "[0:a][bgm]") + "amix=inputs=2:normalize=0"
    else:
        fc += "[voice]anull" if voice else "[0:a]anull"
    fc += f",atrim=0:{total:.2f}[a]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[a]",
         "-c:a", "aac", "-b:a", "160k", f"{WORK}/audio.m4a"])

# ------------------------------------------------------------------ 메인
def main():
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None: sys.exit(f"{tool} 없음")
    for c in CUTS:
        for p in c[3]:
            if not os.path.exists(p): sys.exit(f"[missing] {p}")
    if not os.path.exists(LOGO_FILE): sys.exit(f"[missing] {LOGO_FILE}")
    global BGM_PATH
    BGM_PATH = find_bgm()          # 영상 렌더링 전에 먼저 확인 (문제 있으면 바로 멈춤)

    starts, t = [], 0.0
    for c in CUTS:
        starts.append(round(t, 2)); t += c[1]
    total = round(t, 2)
    print(f"총 길이 {total:.1f}s")
    if not 30 <= total <= 40: sys.exit("30~40초 규칙 밖 — CUTS 길이 조정 필요")
    bad = [c[0] for c in CUTS if not 2 <= c[1] <= 4]
    if bad: sys.exit(f"컷 길이 2~4초 규칙 밖: {bad}")

    segs, prev_compare = [], None
    for (name, L, kind, paths, *_ ) in CUTS:
        out = f"{WORK}/seg_{name}.mp4"
        {"single": lambda: render_single(paths[0], L, out),
         "reveal": lambda: render_single(paths[0], L, out, z0=1.05, z1=1.10, before=paths[1]),
         "compare": lambda: render_compare(paths, L, out),
         "outro": lambda: render_outro(paths, L, out, prev=prev_compare)}[kind]()
        if kind == "compare": prev_compare = paths
        segs.append(out)

    # 한글·공백 경로 대비: UTF-8로 쓰고, 목록 파일과 같은 폴더 기준 상대 경로만 기록
    with open(f"{WORK}/list.txt", "w", encoding="utf-8") as f:
        for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt",
         "-c", "copy", f"{WORK}/video_area.mp4"])

    make_ass(starts, total)
    make_audio(starts, total)

    ass = f"{WORK}/subs.ass".replace("\\", "/").replace(":", "\\:")
    fc = (f"[0:v]pad={W}:{H}:0:{TOP_H}:black[p];"
          f"[2:v]scale={W}:-2,crop={W}:{BOT_H}:0:{LOGO_CROP_Y}[logo];"
          f"[p][logo]overlay=0:{H-BOT_H},ass={ass}[v]")
    run(["ffmpeg", "-y", "-i", f"{WORK}/video_area.mp4", "-i", f"{WORK}/audio.m4a",
         "-loop", "1", "-i", LOGO_FILE,
         "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart",
         f"{VID}_final.mp4"])
    print(f"\n완료: {VID}_final.mp4 ({total:.1f}s)")

if __name__ == "__main__":
    main()
