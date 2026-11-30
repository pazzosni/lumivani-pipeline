#!/usr/bin/env python3
"""
A편 자동 조립 (v4.1 — 가변 클립 길이 + 요약 페이드 겹침(배경 노출 제거)) — 나레이션 우선 타임라인
  1) 문장별 TTS를 자연 속도로 생성 → 실제 길이 측정
  2) 클립(10초)마다 문장 사이 공백을 균등 분배 (속도 보정 없음, 잘라내기 없음)
  3) 사진 전환·자막 시작을 그 문장 시작 시각에 맞춤
  4) 클립 길이는 나레이션 길이에 맞춰 가변 (문장 간 GAP 1.0s, 클립 끝 TAIL 1.5s). Flow 클립은 그 길이로 늘리거나 잘라 씀

필요 파일: clip1.mp4 clip2.mp4 clip3.mp4 / before.png / after1.png after2.png after3.png
(선택) before2.png — 합성용 두 번째 원본
출력: A_final.mp4
"""
import os, subprocess, shutil, sys

W, H = 720, 1280
VOICE = "en-US-AriaNeural"
RATE = "+0%"          # 자연 속도 — 전 구간 동일
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # 스크립트가 있는 폴더(A_remake)에서 작업
WORK = "work"
os.makedirs(WORK, exist_ok=True)

# 클립별 문장. (key, narration, subtitle_lines, style)
SCRIPT = {
    1: [("hook",  "AI photo edits you need to try in 2026.", ["AI PHOTO EDITS", "YOU NEED TO TRY IN 2026"], "Hook"),
        ("free",  "Free, in the Gemini app.",                 ["FREE, IN THE GEMINI APP"], "Body"),
        ("one",   "One, change the background to a real place.", ["ONE. CHANGE THE BACKGROUND", "TO A REAL PLACE"], "Body")],
    2: [("two",   "Two, merge photos into one.",              ["TWO. MERGE PHOTOS INTO ONE"], "Body"),
        ("upload","Upload separate photos, get one group shot.", ["UPLOAD SEPARATE PHOTOS,", "GET ONE GROUP SHOT"], "Body")],
    3: [("three", "Three, change the outfit.",                ["THREE. CHANGE THE OUTFIT"], "Body"),
        ("recap", "Background, merge, outfit.",               ["BACKGROUND, MERGE, OUTFIT"], "Body"),
        ("cta",   "Which one first?",                         ["WHICH ONE FIRST?"], "Body")],
}
FIRST_GAP = 0.25   # 클립 시작 후 첫 문장까지 최소 여백

# ---------------------------------------------------------------- 레이아웃 (상단 제목 바 / 영상 / 하단 채널 바)
TOP_H, VID_H, BOT_H = 300, 772, 208          # 합계 1280 (레퍼런스 비율 23.5 / 60 / 16.5)
TITLE_LINES = ["AI PHOTO EDITS", "YOU NEED TO TRY IN 2026"]
TITLE_COLORS = ["&H00FFFFFF", "&H00C9A0FF"]   # 1줄 흰색, 2줄 연핑크 (BGR)
CHANNEL = "LUMIVANI"

def run(cmd):
    print(">>", " ".join(cmd))
    subprocess.run(cmd, check=True)

def need(*files):
    for f in files:
        if not os.path.exists(f):
            sys.exit(f"[missing] {f}")

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True).stdout
    return float(out.strip())

# ---------------------------------------------------------------- 1. 나레이션 + 타임라인
def build_timeline():
    """문장별 TTS 생성 후 시작 시각 계산. 반환: {key: (abs_start, abs_end)}"""
    # 1) TTS 생성 → 앞뒤 무음 제거한 wav로 변환 → 실제 말 길이 측정
    D = {}
    for c, lines in SCRIPT.items():
        for key, text, _, _ in lines:
            mp3 = f"{WORK}/{key}.mp3"; wav = f"{WORK}/{key}.wav"
            run(["edge-tts", "--voice", VOICE, "--rate", RATE, "--text", text, "--write-media", mp3])
            run(["ffmpeg", "-y", "-i", mp3, "-af",
                 "silenceremove=start_periods=1:start_threshold=-45dB,"
                 "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                 "apad=pad_dur=0.15",
                 "-ar", "44100", "-ac", "2", wav])
            D[key] = duration(wav)
    # 2) 클립 길이를 나레이션에 맞춰 가변으로 결정 (문장 사이 공백 GAP, 클립 끝 여백 TAIL)
    GAP, TAIL = 1.0, 1.5
    T = {}; SEG = {}; t = FIRST_GAP
    for c, lines in SCRIPT.items():
        seg_start = t - FIRST_GAP
        for i, (key, *_) in enumerate(lines):
            d = D[key]
            T[key] = (round(t, 2), round(t + d, 2))
            t += d + (GAP if i < len(lines) - 1 else TAIL)
        SEG[c] = (round(seg_start, 2), round(t, 2))
        print(f"   clip{c}: {SEG[c][0]:.2f}–{SEG[c][1]:.2f}s (길이 {SEG[c][1]-SEG[c][0]:.2f}s)")
        t = SEG[c][1] + FIRST_GAP
    total = SEG[3][1]
    print(f"   총 길이 {total:.2f}s")
    if not 25 <= total <= 35:
        sys.exit(f"총 길이 {total:.2f}s — 25~35초 규격 밖. GAP/TAIL 조정 필요")
    for key in D:
        print(f"   {key:6s} {D[key]:.2f}s  @ {T[key][0]:.2f}–{T[key][1]:.2f}")
    return T, SEG

def make_audio(T, total):
    """total초 무음 위에 각 문장을 정확한 시각에 배치"""
    inputs = ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
    fc = ""
    mix = "[0:a]"
    for i, key in enumerate(T, start=1):
        inputs += ["-i", f"{WORK}/{key}.wav"]
        fc += f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(T[key][0]*1000)}|{int(T[key][0]*1000)}[a{i}];"
        mix += f"[a{i}]"
    fc += f"{mix}amix=inputs={len(T)+1}:normalize=0,atrim=0:{total:.2f}[a]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[a]",
         "-c:a", "aac", "-b:a", "160k", f"{WORK}/narration.m4a"])

# ---------------------------------------------------------------- 2. 영상 세그먼트
def bg_chain(clip, L):
    d = duration(clip)
    factor = L / d if d < L else 1.0
    print(f"   {clip}: {d:.2f}s -> {L:.2f}s (x{factor:.3f})")
    return (f"setpts={factor:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps=30,trim=0:{L:.2f},setpts=PTS-STARTPTS")

def dim(a, b, strong=False):
    br, sat, blur = (-0.4, 0.2, 14) if strong else (-0.22, 0.45, 10)
    return (f"eq=brightness={br}:saturation={sat}:enable='between(t,{a},{b})',"
            f"gblur=sigma={blur}:enable='between(t,{a},{b})'")

def img(punch=False, fade_in=None, fade_out=None):
    if punch:
        f = (f"scale=w={int(W*1.06)}:h={int(H*1.06)}:force_original_aspect_ratio=decrease,"
             f"crop='min(iw,{W})':'min(ih,{H})',format=rgba,fps=30")
    else:
        f = f"scale=w={W}:h={H}:force_original_aspect_ratio=decrease,format=rgba,fps=30"
    if fade_in is not None:  f += f",fade=t=in:st={fade_in}:d=0.3:alpha=1"
    if fade_out is not None: f += f",fade=t=out:st={fade_out}:d=0.3:alpha=1"
    return f

OV = "overlay=x=(W-w)/2:y=(H-h)/2"

def seg1(T, SEG, out):
    """0~10: 훅(결과물 3장) → 배경 노출 → 'One' 시작에 before, +2.2s after, +4.5s 펀치"""
    need("clip1.mp4", "before.png", "after1.png", "after2.png", "after3.png")
    s0, s1 = SEG[1]; L = s1 - s0
    h0, h1 = T["hook"][0] - s0, T["hook"][1] - s0     # 훅 구간(상대)
    t_one = T["one"][0] - s0
    t_bf, t_af, t_pu = t_one - 0.3, t_one + 2.2, t_one + 4.5
    step = (h1 - h0) / 3
    fc = (f"[0:v]{bg_chain('clip1.mp4', L)},{dim(0, t_bf, strong=True)},{dim(t_bf, L)}[bg];"
          f"[2:v]{img()}[x1];[3:v]{img()}[x2];[4:v]{img()}[x3];"
          f"[1:v]{img()}[bf];"
          f"[2:v]{img(fade_in=t_af-0.3)}[af];"
          f"[2:v]{img(punch=True)}[ap];"
          f"[bg][x1]{OV}:enable='between(t,0,{h0+step:.2f})'[v1];"
          f"[v1][x2]{OV}:enable='between(t,{h0+step:.2f},{h0+2*step:.2f})'[v2];"
          f"[v2][x3]{OV}:enable='between(t,{h0+2*step:.2f},{t_bf:.2f})'[v3];"
          f"[v3][bf]{OV}:enable='between(t,{t_bf:.2f},{t_af:.2f})'[v4];"
          f"[v4][af]{OV}:enable='between(t,{t_af-0.3:.2f},{t_pu:.2f})'[v5];"
          f"[v5][ap]{OV}:enable='gte(t,{t_pu:.2f})'[v]")
    run(["ffmpeg", "-y", "-i", "clip1.mp4",
         "-loop", "1", "-t", f"{L:.2f}", "-i", "before.png",
         "-loop", "1", "-t", f"{L:.2f}", "-i", "after1.png",
         "-loop", "1", "-t", f"{L:.2f}", "-i", "after2.png",
         "-loop", "1", "-t", f"{L:.2f}", "-i", "after3.png",
         "-filter_complex", fc, "-map", "[v]", "-t", f"{L:.2f}", "-pix_fmt", "yuv420p", "-an", out])

def seg_edit(clip, before_list, after, out, L, t_after, t_punch, t_end=None, recap=None):
    if t_end is None: t_end = L
    """before(0~t_after) → after(~t_punch) → 펀치(~t_end). t_*는 클립 내 상대 시각"""
    need(clip, after, *before_list)
    inputs = ["-i", clip]
    for b in before_list: inputs += ["-loop", "1", "-t", f"{L:.2f}", "-i", b]
    inputs += ["-loop", "1", "-t", f"{L:.2f}", "-i", after]
    ai = len(before_list) + 1
    fc = f"[0:v]{bg_chain(clip, L)},{dim(0, L)}[bg];"
    if len(before_list) == 1:
        fc += f"[1:v]{img()}[bf];"
    else:
        half = W // 2 - 6
        fc += (f"[1:v]scale=w={half}:h={H}:force_original_aspect_ratio=decrease,fps=30[b1];"
               f"[2:v]scale=w={half}:h={H}:force_original_aspect_ratio=decrease,fps=30[b2];"
               f"[b1][b2]hstack=shortest=1,format=rgba[bf];")
    fc += (f"[{ai}:v]{img(fade_in=t_after-0.3)}[af];[{ai}:v]{img(punch=True)}[ap];"
           f"[bg][bf]{OV}:enable='lt(t,{t_after:.2f})'[v1];"
           f"[v1][af]{OV}:enable='between(t,{t_after-0.3:.2f},{t_punch:.2f})'[v2];"
           f"[v2][ap]{OV}:enable='between(t,{t_punch:.2f},{t_end:.2f})'[v3];")
    if recap:
        # t_end 이후: 결과 3장 세로 3분할 요약 (CTA "Which one first?"와 대응)
        ri = ai + 1
        for r in recap: inputs += ["-loop", "1", "-t", f"{L:.2f}", "-i", r]
        third = W // 3   # 240*3 = 720, 틈 없음
        fc += "".join(f"[{ri+k}:v]scale=w={third}:h={H}:force_original_aspect_ratio=increase,crop={third}:{H},fps=30[r{k}];" for k in range(3))
        fc += (f"[r0][r1][r2]hstack=inputs=3,format=rgba,fade=t=in:st={t_end-0.3:.2f}:d=0.3:alpha=1[rc];"
               f"[v3][rc]{OV}:enable='gte(t,{t_end-0.3:.2f})'[v]")
    else:
        fc += "[v3]null[v]"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-t", f"{L:.2f}",
         "-pix_fmt", "yuv420p", "-an", out])

# ---------------------------------------------------------------- 3. 자막
def ts(s): return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"

def make_ass(T, SEG):
    total = SEG[3][1]
    vid_bottom_margin = BOT_H + int(VID_H * 0.18)       # 영상 영역 아래쪽 1/5 지점에 자막
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Arial,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,88,100,0,0,1,0,0,8,24,24,{(TOP_H - 52*2 - 14)//2},1
Style: Channel,Arial,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,6,0,1,0,0,2,30,30,{(BOT_H - 44)//2},1
Style: Body,Arial,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,40,40,{vid_bottom_margin},1
Style: Src,Arial,17,&H00B0B0B0,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,3,20,16,14,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    keys = list(T.keys()); ev = []
    # 상단 제목 / 하단 채널명: 영상 전체 구간 고정
    title = "\\N".join(f"{{\\c{c}}}{line}" for line, c in zip(TITLE_LINES, TITLE_COLORS))
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{title}")
    ev.append(f"Dialogue: 0,{ts(0)},{ts(total)},Channel,,0,0,0,,{CHANNEL}")
    # 나레이션 자막: 전부 영상 영역 하단 Body 스타일 (훅은 제목 바가 대신함)
    for c, lines in SCRIPT.items():
        for key, _, subs, style in lines:
            s0 = T[key][0]; i = keys.index(key)
            e0 = T[keys[i + 1]][0] if i + 1 < len(keys) else total
            if key != "cta": e0 = min(e0, SEG[c][1])
            ev.append(f"Dialogue: 0,{ts(s0)},{ts(e0)},Body,,0,0,0,," + "\\N".join(subs))
    ev.append(f"Dialogue: 0,{ts(3.0)},{ts(total-0.1)},Src,,0,0,0,,Made with Nano Banana 2 (Google Gemini)")
    with open(f"{WORK}/subs.ass", "w", encoding="utf-8") as f:
        f.write(head + "\n".join(ev) + "\n")

def apply_layout(src, dst):
    """가로 꽉 채우고 위아래를 잘라 영상 영역(VID_H)에 넣은 뒤, 위아래 검은 바 추가"""
    y0 = (H - VID_H) // 2
    run(["ffmpeg", "-y", "-i", src, "-vf",
         f"crop={W}:{VID_H}:0:{y0},pad={W}:{H}:0:{TOP_H}:black",
         "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", dst])

# ---------------------------------------------------------------- 메인
def main():
    for tool in ("ffmpeg", "ffprobe", "edge-tts"):
        if shutil.which(tool) is None:
            sys.exit(f"{tool} 없음")

    T, SEG = build_timeline()
    total = SEG[3][1]
    print("타임라인:", {k: v for k, v in T.items()})
    make_audio(T, total)

    seg1(T, SEG, f"{WORK}/seg1.mp4")
    # 클립2: 'Upload' 시작 직전에 단체사진 등장, 'Upload' 끝에 펀치
    b2 = ["before.png", "before2.png"] if os.path.exists("before2.png") else ["before.png"]
    s2 = SEG[2][0]; L2 = SEG[2][1] - s2
    t_up = T["upload"][0] - s2
    seg_edit("clip2.mp4", b2, "after2.png", f"{WORK}/seg2.mp4", L=L2,
             t_after=t_up - 0.2, t_punch=T["upload"][1] - s2)
    # 클립3: 'Three' 끝나면 드레스 등장, 'recap' 시작에 펀치, 'cta' 시작에 3분할 요약
    s3 = SEG[3][0]; L3 = SEG[3][1] - s3
    seg_edit("clip3.mp4", ["before.png"], "after3.png", f"{WORK}/seg3.mp4", L=L3,
             t_after=T["three"][1] - s3 + 0.2, t_punch=T["recap"][0] - s3,
             t_end=T["cta"][0] - s3, recap=["after1.png", "after2.png", "after3.png"])

    with open(f"{WORK}/video.txt", "w") as f:
        for i in (1, 2, 3):
            f.write(f"file '{os.path.abspath(WORK)}/seg{i}.mp4'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/video.txt", "-c", "copy", f"{WORK}/video_nosub.mp4"])

    apply_layout(f"{WORK}/video_nosub.mp4", f"{WORK}/video_layout.mp4")
    make_ass(T, SEG)
    ass = f"{WORK}/subs.ass".replace("\\", "/").replace(":", "\\:")
    run(["ffmpeg", "-y", "-i", f"{WORK}/video_layout.mp4", "-i", f"{WORK}/narration.m4a",
         "-vf", f"ass={ass}", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "A_final.mp4"])
    print("\n완료: A_final.mp4")

if __name__ == "__main__":
    main()
