# -*- coding: utf-8 -*-
r"""1222-02 「한눈팔면 깔때기」 조립 — 무대사 부부꽁트. 1221-01 v3식 연출(아이콘 팝업·효과음·컷 시작 당김 줌), 나레이션·0초 글자 없음.
사용(편 폴더에서): python -X utf8 build_1222b_v4.py          → final\1222-02_final_v4.mp4
                   python -X utf8 build_1222b_v4.py preview 0.5,1.2  → preview\t*.jpg"""
import os, sys, math, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sfx as S
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "_build_v4"); FIN = os.path.join(HERE, "final"); PRE = os.path.join(HERE, "preview")
W, H, FPS, SR, LUFS = 1080, 1920, 30, S.SR, -15.0
XB = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf"); EMO = r"C:\Windows\Fonts\seguiemj.ttf"
from cuts_v4 import CUTS, FX, BGM_DB, BGM_SS        # 컷표·팝업 위치는 cuts_v4.py 에서만 고침
NF = [round(c["dur"] * FPS) for c in CUTS]; ST = [sum(NF[:i]) / FPS for i in range(len(CUTS))]; TOTAL = sum(NF) / FPS
IDX = {c["id"]: i for i, c in enumerate(CUTS)}
def T(cid, dt): return ST[IDX[cid]] + dt
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def popk(u): return 0 if u <= 0 else (1 if u > 1.5 else 1 - math.exp(-7 * u) * math.cos(11 * u))
def scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.BICUBIC)
def put(o, im, cx, cy, a=1.):
    if a <= .004 or im.width < 3: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: o.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
# ---- 팝업 그림
def emo(ch, size):
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((80, 80), ch, font=ImageFont.truetype(EMO, 109), embedded_color=True, anchor="mm"); e = e.crop(e.getbbox()); return scale(e, size / max(e.size))
def heart(size):
    s = 4; n = size * s; t = np.linspace(0, 2 * np.pi, 200); x = 16 * np.sin(t) ** 3; y = -(13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t)); k = n * .4 / 16
    pts = [(n / 2 + a * k, n / 2 + b * k) for a, b in zip(x, y)]; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line(pts + pts[:2], fill=(255, 255, 255, 255), width=int(n * .09), joint="curve"); d.polygon(pts, fill=(240, 44, 88, 255)); d.ellipse((n * .24, n * .27, n * .37, n * .39), fill=(255, 190, 205, 255)); return im.resize((size, size), Image.LANCZOS)
def star(size):
    s = 4; n = size * s; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); c = n / 2; pts = []
    for i in range(8): r = c * (.95 if i % 2 == 0 else .2); a = i * math.pi / 4; pts.append((c + r * math.sin(a), c - r * math.cos(a)))
    ImageDraw.Draw(im).polygon(pts, fill=(255, 255, 255, 255)); g = im.filter(ImageFilter.GaussianBlur(n * .05)); g.alpha_composite(im); return g.resize((size, size), Image.LANCZOS)
def comic(txt, fs, col):                        # 만화 효과 글자 (뾰족 별 바탕)
    s = 2; f = ImageFont.truetype(XB, fs * s); tw = f.getlength(txt); w, h = int(tw + 190 * s), int(fs * 2.5 * s); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = 15; pts = []
    for i in range(n * 2): r = 1 if i % 2 == 0 else .74; a = math.pi * i / n + .1; pts.append((w / 2 + (w / 2 - 12) * r * math.cos(a), h / 2 + (h / 2 - 12) * r * math.sin(a)))
    d.polygon(pts, fill=col); d.line(pts + pts[:2], fill=(20, 20, 24), width=7 * s, joint="curve"); d.text((w / 2, h / 2), txt, font=f, fill="white", anchor="mm", stroke_width=6 * s, stroke_fill=(20, 20, 24)); return im.rotate(8, expand=True, resample=Image.BICUBIC).resize((int(w / s), int(h / s * 1.15)), Image.LANCZOS)
def caption(txt, fs):
    f = ImageFont.truetype(XB, fs); w = int(f.getlength(txt) + 80); im = Image.new("RGBA", (w, int(fs * 1.7)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((w / 2, im.height / 2), txt, font=f, fill="white", anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0)); return im
A = {"thunk": comic("THUNK!", 118, (255, 106, 0)), "tunk": comic("THUNK!", 96, (255, 106, 0)), "sweat": emo("💧", 130), "anger": emo("💢", 170), "heart": heart(190), "star": star(150), "bonk": comic("BONK!", 118, (255, 190, 0)), "respect": caption("RESPECT.", 128)}
def overlay(o, t):
    for f in FX:
        t0, t1 = T(f["cut"], f["at"]), T(f["cut"], f["at"] + f["len"])
        if not t0 <= t < t1: continue
        u = t - t0; a = ease(u / .06) * (1 if f.get("hold") else ease((t1 - t) / .12)); im = A[f["im"]]; k = f.get("k", 1.)
        if f["im"] == "heart": put(o, scale(im, k * popk(u / .3) * (1 + .08 * math.sin(u * 16))), f["x"] + 14 * math.sin(u * 5 + f["x"]), f["y"] - 70 * u, a)
        elif f["im"] == "star": put(o, scale(im, k * max(.02, math.sin(math.pi * min(1, u / f["len"])))), f["x"], f["y"], 1)
        elif f["im"] == "respect": put(o, im, f["x"], f["y"], ease(u / .25))
        else: put(o, scale(im, k * popk(u / .28)), f["x"], f["y"], a)
def clip_frames(c, n):
    """1.0배 재생. 16fps 원본 → 30fps. 움직임이 큰 구간은 원본 프레임 그대로(보간하면 눈이 뭉개짐), 작은 구간만 보간"""
    import cv2
    p = os.path.join(HERE, c["file"]); end = f"crop=iw*706/720:ih*1256/1280:iw*7/720:0,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.4"
    def rd(vf):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-vf", vf + end, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return [raw[i:i + W * H * 3] for i in range(0, len(raw) - W * H * 3 + 1, W * H * 3)]
    cutin = f"trim=start={c['in'] - .001:.4f},setpts=PTS-STARTPTS,"; src = rd(cutin); mid = rd(cutin + f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,")
    g = [cv2.resize(cv2.cvtColor(np.frombuffer(f, np.uint8).reshape(H, W, 3), cv2.COLOR_RGB2GRAY), (360, 640)) for f in src]; mv = []
    for x, y in zip(g, g[1:]): m = np.linalg.norm(cv2.calcOpticalFlowFarneback(x, y, None, .5, 4, 21, 3, 5, 1.1, 0), axis=2) * 2; mv.append(float(np.sort(m.ravel())[-m.size // 20:].mean()))
    out = []; kept = 0
    for k in range(n):
        q = k / FPS * 16; i = int(q + 1e-6); near = min(len(src) - 1, int(q + .5))
        if q > len(src) - 1 + .5: kept += 1
        fast = i >= len(mv) or max(mv[max(0, i - 1):i + 2]) > 5 or k >= len(mid); out.append(src[near] if fast else mid[k])
    if kept: print("  컷", c["id"], "끝 프레임 멈춤", kept, "장")
    return [Image.frombytes("RGB", (W, H), f) for f in out]
def view(im, c, dt):
    u = dt / c["dur"]; z = c.get("z0", 1.0) + (c.get("z1", c.get("z0", 1.0)) - c.get("z0", 1.0)) * ease(u) + c.get("punch", .05) * math.exp(-dt * 9)
    sx = sy = 0
    for q in c.get("shake", []):
        if dt >= q: k = 22 * math.exp(-(dt - q) * 12); sx += k * math.sin((dt - q) * 75); sy += k * math.cos((dt - q) * 62); z += .012 * math.exp(-(dt - q) * 9)
    w, h = W / z, H / z; cx, cy = c.get("c", (.5, .5)); x = min(max(cx * W - w / 2 + sx, 0), W - w); y = min(max(cy * H - h / 2 + sy, 0), H - h)
    return im if z < 1.0005 else im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
def frames(i):
    c = CUTS[i]
    for k, im in enumerate(clip_frames(c, NF[i])): dt = k / FPS; o = view(im, c, dt).convert("RGBA"); overlay(o, ST[i] + dt); yield ST[i] + dt, o.convert("RGB")
def cut_video(i):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(WORK, f"c{i}.mp4")], stdin=subprocess.PIPE)
    for _, o in frames(i): p.stdin.write(o.tobytes())
    p.stdin.close(); return p.wait()
def audio(wav):
    n = int(TOTAL * SR); o = np.zeros(n)
    def add(t0, s): i = int(t0 * SR); s = s[:max(0, n - i)]; o[i:i + len(s)] += s
    from cuts_v4 import SOUNDS
    for cid, dt, s in SOUNDS: add(T(cid, dt), s)
    cut = T("5", 0.0); o[:int(cut * SR)] += S.city(cut, .02)[:int(cut * SR)]
    r6 = T("6", 0); c = S.city(TOTAL - r6, .018); add(r6, c)
    m = sorted(glob.glob(os.path.join(HERE, "*_bgm.mp3")))
    if m:
        tmp = os.path.join(WORK, "bgm.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(BGM_SS), "-t", str(cut), "-i", m[0], "-ac", "1", "-ar", str(SR), tmp], check=True)
        b = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", tmp, "-f", "f64le", "-"], capture_output=True, check=True).stdout, np.float64); b = b / (np.sqrt(np.mean(b ** 2)) + 1e-9) * 10 ** (BGM_DB / 20); add(0, b)
    o[:240] *= np.linspace(0, 1, 240); k = int(.12 * SR); o[-k:] *= np.linspace(1, 0, k); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", wav], input=np.stack([o, o], 1).astype(np.float32).tobytes(), check=True)
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def prev(a):
    i, want = a
    for t, o in frames(i):
        if any(abs(t - q) < .5 / FPS for q in want): o.save(os.path.join(PRE, f"t{t:05.2f}.jpg"), quality=88)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    print("길이 %.2f초" % TOTAL, {c["id"]: round(s, 2) for c, s in zip(CUTS, ST)})
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        want = sorted(map(float, sys.argv[2].split(",")))
        with ProcessPoolExecutor(5) as ex: list(ex.map(prev, [(i, want) for i in range(len(CUTS)) if any(ST[i] <= t < ST[i] + NF[i] / FPS for t in want)]))
        sys.exit()
    only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(len(CUTS))
    with ProcessPoolExecutor(5) as ex: assert not any(ex.map(cut_video, only))
    open(os.path.join(WORK, "l.txt"), "w").write("".join(f"file 'c{i}.mp4'\n" for i in range(len(CUTS))))
    vid = os.path.join(WORK, "v.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(WORK, "l.txt"), "-c", "copy", vid], check=True)
    wav = os.path.join(WORK, "mix.wav"); audio(wav); out = os.path.join(FIN, "1222-02_final_v4.mp4"); g = LUFS - measure(wav)[0]
    for _ in range(6):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .3: break
        g += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP / {os.path.getsize(out) / 1e6:.1f}MB"); print("done", out)
