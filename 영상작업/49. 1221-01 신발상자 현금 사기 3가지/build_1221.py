# -*- coding: utf-8 -*-
"""
build_1221.py — LUMIVANI 1221-01 「신발상자 현금 사기 3가지」 조립 (뉴스 꽁트 영상판, build_1221.py 구조 그대로)
HOOK(로컬 Wan 2.2 클립 2개 이음 + make_hook_1221.py 효과음, 글자·말 없음) → 바니 "Nope." 정지 → NEWS → TIP 1·2·3 → CTA. 띠 없는 전체 화면, 자막은 가운데 아래
사용(편 폴더에서):
  python build_1221.py tts                 나레이션 + 타임라인
  PREVIEW="11,13" python build_1221.py     그 시점 그림만 preview 폴더에
  CHUNK=0/4 python build_1221.py           영상 조각 하나(0~3을 각각)
  python build_1221.py audio               조각 잇기 + 소리 → final
"""
import os, sys, json, math, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import icon_fx as fx
from icon_fx import ease, pop, put, scale, pill
EP = "1221-01"; W, H, FPS = 1080, 1920, 30; SR = 24000
WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final"); os.makedirs(WORK, exist_ok=True); os.makedirs(FIN, exist_ok=True)
CLIP = os.path.join(HERE, "hook_클립", "hook_wan.mp4")
HOOK_IN, HOOK_OUT = 0.0, 7.0                 # 클립에서 쓰는 구간(초). 1/30초로 나누어떨어지게
HOOK_LEN = HOOK_OUT - HOOK_IN
NOPE_LEN = 1.25
BGM_DB = 12.0                                 # 3번 driving-ambition (기본 12dB)
LUFS = -14.5                                  # 최종 음량 목표(1216은 -21.9로 작았음), 최대 -1dBTP
SOURCE = "Source: FTC Consumer Alert (Dec 17)"
TEAL, YELLOW, RED = fx.TEAL, fx.YELLOW, fx.RED
LINES = [("nope", "", "Nope."),
  ("news", "Nobody official will ask for|your *cash in a shoebox.*", "Nobody official will ask for your cash in a shoebox."),
  ("news", "The FTC warns scammers are posing as its *own chairman,*|telling people to *mail all their money.*", "The F T C warns scammers are posing as its own chairman, telling people to mail all their money."),
  ("t1", "Number one. The FTC will *never* tell you to *mail cash,*", "Number one. The F T C will never tell you to mail cash,"),
  ("t1", "or *hand it to a courier.*", None),
  ("t2", "Number two. A *surprise call* or *pop-up* with a number?", None),
  ("t2", "*Hang up.* Find the real number|on the *official .gov site.*", "Hang up. Find the real number on the official dot gov site."),
  ("t3", "Number three. Search the name|plus the word *\"scam,\"*", "Number three. Search the name, plus the word, scam."),
  ("t3", "and *report it* at|*ReportFraud.ftc.gov*", "And report it at, report fraud dot F T C dot gov."),
  ("cta", "*Share this* with your family now.", None),
  ("cta", "Stay safe. Stay smart *with Lumivani.*", None)]
# 대사 번호 → (그림, 가운데 x, 가운데 y, 확대 시작, 끝)
SHOTS = {1: ("k1", .4, .62, 1.14, 1.0), 2: ("k1", .45, .55, 1.0, 1.06), 3: ("t1", .47, .22, 1.0, 1.04), 4: ("t1", .47, .22, 1.04, 1.08),
         5: ("t2", .5, .22, 1.0, 1.04), 6: ("t2", .5, .22, 1.04, 1.08), 7: ("t3", .5, .22, 1.0, 1.04), 8: ("t3", .5, .22, 1.04, 1.08), 9: ("cta", .5, .5, 1.0, 1.05)}
ICONS = {3: ("nocash", .5, 540, 455), 5: ("hangup", .3, 540, 440), 7: ("searchscam", .3, 540, 500)}   # 대사 → (종류, 몇 초 뒤, x, y). 얼굴을 가리지 않게 머리 위
ICON_K = .72                                  # 아이콘 크기
BADGE = {"news": ("TODAY'S NEWS", RED, (255, 255, 255)), "t1": ("TIP 1", YELLOW, (0, 0, 0)), "t2": ("TIP 2", YELLOW, (0, 0, 0)), "t3": ("TIP 3", YELLOW, (0, 0, 0))}
SUMMARY = ["Never mail cash", "Hang up, find the .gov", "Search + report it"]
CAP_Y = 1395; SPLIT = {1: .45, 2: .55, 6: .42, 7: .55, 8: .35}          # 긴 대사에서 앞부분이 차지하는 비율
FB = os.path.join(UP, "fonts", "Inter-Bold.otf"); FX = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
PHONE = (.30, .56)                            # k1 그림에서 신발상자 가운데 (SCAM 도장 자리)
BANI = (.5, .36)                              # 멈춤 정지 그림(1221-01_nope.png)에서 바니 얼굴 — 바니가 움직이는 영상은 눈이 가늘어져 정지 그림으로 대신

def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
    st = k.get_voice_style("af_heart") * .5 + k.get_voice_style("af_bella") * .5
    t = HOOK_LEN + .22; L = []
    for i, (seg, cap, say) in enumerate(LINES):
        if seg == "nope": s, sr = k.create("Nope.", voice=k.get_voice_style("af_bella"), speed=.85, lang="en-us")
        else: s, sr = k.create(say or cap.replace("*", ""), voice=st, speed=1.22, lang="en-us")
        ix = np.where(np.abs(s) > .01)[0]; s = s[max(0, ix[0] - int(.03 * sr)):ix[-1] + int(.08 * sr)]
        sf.write(os.path.join(WORK, f"l{i}.wav"), s, sr); d = len(s) / sr
        if i == 1: t = HOOK_LEN + NOPE_LEN + .15
        elif i > 1: t += .38 if seg != LINES[i - 1][0] else .16
        L.append(dict(i=i, seg=seg, cap=cap, start=round(t, 3), dur=round(d, 3))); t += d
    total = t + .45
    S = [dict(id="hook", start=0.0), dict(id="nope", start=HOOK_LEN), dict(id="news", start=HOOK_LEN + NOPE_LEN)]
    for q in ("t1", "t2", "t3", "cta"): S.append(dict(id=q, start=next(l["start"] for l in L if l["seg"] == q) - .2))
    for j, s in enumerate(S): s["end"] = S[j + 1]["start"] if j + 1 < len(S) else total
    json.dump(dict(total=total, segs=S, lines=L), open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for l in L: print(f"{l['seg']:<5}{l['start']:6.2f} +{l['dur']:.2f} {l['cap']}")
    print("total", round(total, 2))

_im = {}
def src(n):
    if n not in _im:
        if n == "last":
            p = os.path.join(WORK, "last.png")
            if not os.path.exists(p): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(HOOK_OUT - .06), "-i", CLIP, "-frames:v", "1", p], check=True)
        else: p = os.path.join(HERE, f"{EP}_{n}.png")
        im = Image.open(p).convert("RGB"); k = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * k * 1.4), math.ceil(im.height * k * 1.4)), Image.LANCZOS)
        _im[n] = im
    return _im[n]
def view(n, cx, cy, z):
    im = src(n); b = min(im.width / W, im.height / H); w, h = W * b / z, H * b / z
    x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h)), (x, y, w, h, im.width, im.height)
def at(v, p): return (p[0] * v[4] - v[0]) / v[2] * W, (p[1] * v[5] - v[1]) / v[3] * H

def caption(text, size=66):
    f = ImageFont.truetype(FX, size); sp = f.getlength(" "); acc = False; words = []
    for w in text.split(" "):
        runs = []; cur = ""
        for ch in w:
            if ch == "*":
                if cur: runs.append((cur, acc)); cur = ""
                acc = not acc
            else: cur += ch
        if cur: runs.append((cur, acc))
        words.append(runs)
    wl = lambda w: sum(f.getlength(t) for t, _ in w)
    full = sum(map(wl, words)) + sp * (len(words) - 1); lines = [words]
    if full > 880:                                               # 두 줄: 길이가 비슷하게 나뉘는 자리
        best = min(range(1, len(words)), key=lambda i: abs(sum(map(wl, words[:i])) - sum(map(wl, words[i:]))))
        lines = [words[:best], words[best:]]
    if size > 50 and max(sum(map(wl, l)) + sp * (len(l) - 1) for l in lines) > 930: return caption(text, size - 2)   # 넘치면 글자를 조금 줄임
    im = Image.new("RGBA", (W, 86 * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        lw = sum(map(wl, l)) + sp * (len(l) - 1); x = (W - lw) / 2
        if lw > 960: print("자막 너무 넓음:", text)
        for w in l:
            for t, a in w:
                d.text((x, 10 + j * 86), t, font=f, fill=((255, 226, 60) if a else (255, 255, 255)) + (255,), stroke_width=8, stroke_fill=(0, 0, 0, 255)); x += f.getlength(t)
            x += sp
    return im

def rows():
    out = []
    f = ImageFont.truetype(FX, 50)
    for i, t in enumerate(SUMMARY):
        w = 830; im = Image.new("RGBA", (w, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 103), radius=52, fill=(12, 16, 20, 225)); d.ellipse((14, 14, 90, 90), fill=YELLOW + (255,))
        fx.ctext(d, 52, 51, str(i + 1), ImageFont.truetype(FX, 48), (0, 0, 0, 255)); d.text((112, 21), t, font=f, fill=(255, 255, 255, 255))
        if 112 + f.getlength(t) > w - 20: print("요약 넘침", t)
        out.append(im)
    return out

def setup():
    T = json.load(open(os.path.join(HERE, "timeline.json"))); L, S, total = T["lines"], T["segs"], T["total"]
    caps = {l["i"]: [caption(c) for c in l["cap"].split("|")] for l in L if l["cap"]}; rw = rows()
    f = ImageFont.truetype(FB, 32); w = int(f.getlength(SOURCE) + 48); card = Image.new("RGBA", (w, 62), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w - 1, 61), radius=16, fill=(10, 12, 14, 215)); d.text((24, 11), SOURCE, font=f, fill=(240, 242, 245, 255))
    shots = []
    for i, s in sorted(SHOTS.items()):
        first = i == 0 or L[i]["seg"] != L[i - 1]["seg"]; shots.append([HOOK_LEN + NOPE_LEN if i == 1 else L[i]["start"] - (.2 if first else .08), *s])
    for j, s in enumerate(shots): s.append(shots[j + 1][0] if j + 1 < len(shots) else total)
    cst = next(s for s in S if s["id"] == "cta")["start"]

    def render(t):
        seg = next((s for s in reversed(S) if s["start"] <= t + 1e-6), S[0]); u0 = t - seg["start"]
        if seg["id"] == "nope":                                  # 화면 정지 + 진짜 바니로 확 당김
            k = ease(u0 / .16); z = 1.0 + .04 * k + .04 * u0; cx, cy = .5 + (BANI[0] - .5) * k, .5 + (BANI[1] - .5 + .03) * k
            if .16 < u0 < .42: cx += .006 * math.sin(u0 * 90) * (1 - (u0 - .16) / .26)
            im, _ = view("nope", cx, cy, z); im = ImageEnhance.Color(im).enhance(1 - .25 * k); fr = im.convert("RGBA")
            if u0 > .2:
                n = fx.cached("nope", lambda: big("NOPE.", 250)); q = (u0 - .2) / .13; put(fr, scale(n, 1.9 - .9 * ease(q)), W / 2, 1560, min(1, q * 1.6))
            return fr.convert("RGB")
        sh = next(s for s in reversed(shots) if s[0] <= t + 1e-6); u = (t - sh[0]) / max(.1, sh[6] - sh[0])
        punch = .05 * math.exp(-(t - sh[0]) * 9); im, v = view(sh[1], sh[2], sh[3], sh[4] + (sh[5] - sh[4]) * ease(u) + punch); fr = im.convert("RGBA")
        if seg["id"] == "news":                                  # 상자 위에 SCAM 도장
            q = (u0 - 1.75) / .12
            if q > 0: x, y = at(v, PHONE); put(fr, scale(fx.stamp("SCAM", 96), 2 - ease(q)), max(330, min(x, W - 320)), y, min(1, q * 1.5))
            put(fr, card, W / 2, 1600, ease((u0 - .3) / .25) * (1 - ease((t - seg["end"] + .2) / .2)))
        for i, (kind, dt, x, y) in ICONS.items():
            q = t - L[i]["start"] - dt
            if 0 <= q <= fx.DUR[kind]:
                lay = Image.new("RGBA", (round(W / ICON_K), 1000), (0, 0, 0, 0)); fx.popup(lay, kind, q, lay.width / 2, 500); put(fr, scale(lay, ICON_K), x, y)
        if seg["id"] in BADGE:
            b = BADGE[seg["id"]]; put(fr, scale(pill(b[0], 54, b[1], b[2]), .6 + .4 * pop((u0 - .08) / .35)), W / 2, 235, ease((u0 - .08) / .12) * (1 - ease((t - seg["end"] + .15) / .15)))
        if seg["id"] == "cta":
            for i, r in enumerate(rw):
                q = t - (cst + .25 + i * .38)
                if q > 0:
                    put(fr, r, W / 2 - 30 - (1 - ease(q / .22)) * 70, 260 + i * 122, ease(q / .2))
                    if q > .2: put(fr, scale(fx.check(84), .4 + .6 * pop((q - .2) / .3)), W / 2 + 400, 260 + i * 122)
        for j, l in enumerate(L):
            if l["i"] not in caps: continue
            st = l["start"] - .06; en = L[j + 1]["start"] - .06 if j + 1 < len(L) else total + 1
            if st <= t < en:
                cs = caps[l["i"]]; c = cs[0]
                if len(cs) > 1:                                  # 긴 대사: 자막을 둘로 나눠 차례로(SPLIT = 앞부분 비율)
                    m = l["start"] + l["dur"] * SPLIT[l["i"]]
                    if t < m: en = m
                    else: st, c = m, cs[1]
                put(fr, scale(c, .94 + .06 * ease((t - st) / .1)), W / 2, CAP_Y, ease((t - st) / .08) * (1 - ease((t - en + .08) / .08)))
        if 0 <= t - sh[0] < .1 and seg["id"] != "news": fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - (t - sh[0]) / .1)))))
        return fr.convert("RGB")
    return render, T

def big(t, s):
    f = ImageFont.truetype(FX, s); w = int(f.getlength(t) + 80); im = Image.new("RGBA", (w, int(s * 1.35)), (0, 0, 0, 0))
    fx.ctext2 = None; d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=f, stroke_width=18)
    d.text(((w - b[0] - b[2]) / 2, (im.height - b[1] - b[3]) / 2), t, font=f, fill=YELLOW + (255,), stroke_width=18, stroke_fill=(0, 0, 0, 255)); return fx.shadowed(im, 16)

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", "-video_track_timescale", "30000"]
def hook_video():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(HOOK_IN), "-i", CLIP, "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5,fps={FPS},setsar=1", "-frames:v", str(round(HOOK_LEN * FPS)), "-an", *ENC, os.path.join(WORK, "p_hook.mp4")], check=True)

def chunk(a, n):
    render, T = setup(); f0 = round(HOOK_LEN * FPS); f1 = math.ceil(T["total"] * FPS); e = np.linspace(f0, f1, n + 1).astype(int)
    tmp = os.path.join(WORK, f"tmp{a}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, tmp], stdin=subprocess.PIPE)
    for i in range(e[a], e[a + 1]): p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, os.path.join(WORK, f"p_{a}.mp4")); print("chunk", a, e[a + 1] - e[a])

def audio():
    import soundfile as sf
    T = json.load(open(os.path.join(HERE, "timeline.json"))); total = T["total"]; rs = np.random.default_rng(10); tr = np.zeros(int((total + .5) * SR), np.float32)
    def add(t0, s): i = int(t0 * SR); s = s[:len(tr) - i]; tr[i:i + len(s)] += s.astype(np.float32)
    sp = []
    for l in T["lines"]: s, _ = sf.read(os.path.join(WORK, f"l{l['i']}.wav"), dtype="float32"); sp.append(s); add(l["start"], s)
    pk = np.abs(tr).max(); tr *= .85 / pk; ndb = 20 * math.log10(np.sqrt(np.mean((np.concatenate(sp) * .85 / pk) ** 2)))
    x = np.arange(int(.2 * SR)) / SR; scr = np.convolve(rs.standard_normal(len(x)), np.ones(4) / 4, "same") * np.sin(np.pi * x / .2) * (.6 + .4 * np.sin(2 * np.pi * 38 * x)) * .22
    add(HOOK_LEN, scr); x = np.arange(int(.4 * SR)) / SR; add(HOOK_LEN + .22, np.sin(2 * np.pi * (110 * x - 60 * x ** 2)) * np.exp(-x * 11) * .4)          # 멈춤 '찍' + '둥'
    ns = HOOK_LEN + NOPE_LEN + 1.75; add(ns + .08, np.sin(2 * np.pi * (150 * x - 90 * x ** 2)) * np.exp(-x * 14) * .35)                                       # SCAM 도장
    for i, (kind, dt, _, _) in ICONS.items(): add(T["lines"][i]["start"] + dt, fx.sfx(SR, kind) * .55)
    sf.write(os.path.join(WORK, "voice.wav"), np.clip(tr, -.97, .97), SR)
    def rms(p, ss, d):
        o = os.path.join(WORK, "pr.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-i", p, "-t", str(d), "-ac", "1", "-ar", str(SR), o], check=True)
        b, _ = sf.read(o); return 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9), 20 * math.log10(np.abs(b).max() + 1e-9)
    bgm = glob.glob(os.path.join(HERE, "*bgm.mp3"))[0]; b0 = HOOK_LEN + NOPE_LEN; g = ndb - BGM_DB - rms(bgm, 0, total - b0)[0]
    hr, hp = rms(CLIP, HOOK_IN, HOOK_LEN); hg = min(ndb - 2.5 - hr, 14); print(f"나레이션 {ndb:.1f}dB / 훅 {hr:.1f}dB(최대 {hp:.1f}) → {hg:+.1f} / BGM {g:+.1f}")
    open(os.path.join(WORK, "parts.txt"), "w").write("".join(f"file '{n}'\n" for n in ["p_hook.mp4"] + [f"p_{a}.mp4" for a in range(len(glob.glob(os.path.join(WORK, 'p_[0-9].mp4'))))]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(WORK, "parts.txt"), "-c", "copy", os.path.join(WORK, "v.mp4")], check=True)
    ms = int(b0 * 1000); mix = os.path.join(WORK, "mix.mov"); out = os.path.join(FIN, os.environ.get("OUT", f"{EP}_final.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(WORK, "v.mp4"), "-i", os.path.join(WORK, "voice.wav"), "-ss", str(HOOK_IN), "-t", str(HOOK_LEN), "-i", CLIP, "-i", bgm, "-filter_complex",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[n];[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={hg:.2f}dB,alimiter=limit=0.45:level=false,afade=t=in:d=0.03,afade=t=out:st={HOOK_LEN - .08:.2f}:d=0.08[h];"
        f"[3:a]aresample=48000,atrim=0:{total - b0:.3f},volume={g:.2f}dB,afade=t=in:d=0.4,afade=t=out:st={total - b0 - .8:.3f}:d=0.8,adelay={ms}|{ms}[b];"
        f"[n][h][b]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95:level=false,atrim=0:{total:.3f}[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_f32le", "-t", f"{total:.3f}", mix], check=True)
    def measure(p):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
        return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
    g2 = LUFS - measure(mix)[0]
    for _ in range(4):                                                        # 키운 뒤 제한기를 거치면 조금 작아지므로 몇 번 맞춤
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mix, "-c:v", "copy", "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP (더한 값 {g2:+.1f}dB)"); print("done", out)

if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else ""
    if m == "tts": tts()
    elif m == "hook": hook_video()
    elif m == "audio": audio()
    elif os.environ.get("CHUNK"): chunk(*map(int, os.environ["CHUNK"].split("/")))
    elif os.environ.get("PREVIEW"):
        r, _ = setup(); os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for t in map(float, os.environ["PREVIEW"].split(",")): r(t).save(os.path.join(HERE, "preview", f"t{t:05.2f}.jpg"), quality=88)
