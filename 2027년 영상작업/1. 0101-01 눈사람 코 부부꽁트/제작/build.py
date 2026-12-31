# -*- coding: utf-8 -*-
"""0101-01 조립. 자막과 배경음악만.
build.py clips [c1,c2]  클립 → 30fps 컷(1배속) + 떨림검사   /  build.py make  조립  /  build.py sheet 이름.jpg 시작 끝 [간격]  /  build.py thumb 초
속도는 바꾸지 않는다. 클립이 없거나 모자라면 멈춘다."""
import os, sys, json, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); TOOL = r"H:\LUMIVANI\tools\떨림방지"; CV = [r"D:\AI\ai-toolkit\env\python.exe", "-X", "utf8"]   # cv2가 있는 파이썬
CL = os.environ.get("CLIPS", os.path.join(H, "클립")); B = os.environ.get("WORK", os.path.join(H, "_build")); FIN = os.environ.get("FINAL", os.path.join(H, "..", "final")); os.makedirs(B, exist_ok=True)
FONT = os.path.join(H, "Inter-ExtraBold.otf"); W, HH, FPS, LUFS = 1080, 1920, 30, -15.0
D = json.load(open(os.path.join(H, "cuts.json"), encoding="utf-8")); C = D["컷"]; N = [round(c["dur"] * FPS) for c in C]; ST = {c["id"]: sum(N[:i]) / FPS for i, c in enumerate(C)}; TOTAL = sum(N) / FPS
FF = ["ffmpeg", "-y", "-v", "error"]; k = lambda c: os.path.join(B, "k_%s.mp4" % c["id"]); OUT = os.path.join(FIN, "0101-01_final.mp4")
def one(c):   # fps 30(기본): 뽑은 장을 그대로 한 장씩 쓴다. 16: 컷길이맞추기로 30fps로 편다. in은 화면 시간(초)
    n = round(c["dur"] * FPS); src = os.path.join(CL, c["file"])
    if c.get("fps", 30) == 30:
        i = round(c.get("in", 0) * FPS); a = subprocess.run(FF + ["-r", str(FPS), "-i", src, "-vf", f"trim=start_frame={i}:end_frame={i + n},setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", k(c)], capture_output=True, text=True, encoding="utf-8")
        if not a.returncode:
            g = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", k(c)], capture_output=True, text=True, check=True).stdout.strip().strip(","))
            if g != n: return c["id"], 1, f"클립이 모자랍니다: {g}장, 필요 {n}장"
    else: a = subprocess.run(CV + [os.path.join(TOOL, "컷길이맞추기.py"), src, k(c), "--sec", str(c["dur"]), "--in", str(c.get("in", 0)), "--speed", "1.0"], capture_output=True, text=True, encoding="utf-8")
    if a.returncode: return c["id"], 1, (a.stdout + a.stderr)[-400:]
    r = subprocess.run(CV + [os.path.join(TOOL, "떨림검사.py"), k(c), "--cuts", "0"], capture_output=True, text=True, encoding="utf-8"); return c["id"], r.returncode, r.stdout.strip().split("\n")[-1] + r.stderr[-300:]
def clips(only=None):   # 컷마다 따로라 4개씩 같이 돌린다
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, [c for c in C if not only or c["id"] in only]))
    for r in R: print(*r, flush=True)
    bad = [r[0] for r in R if r[1]]; print("불합격:", bad or "없음"); return bad
def cap(t):
    f = ImageFont.truetype(FONT, 76); w = f.getlength(t)
    if w > 900: f = ImageFont.truetype(FONT, int(76 * 900 / w))
    o = Image.new("RGBA", (W, 170)); ImageDraw.Draw(o).text((W / 2, 85), t, font=f, fill="white", anchor="mm", stroke_width=9, stroke_fill=(16, 18, 26)); return o
def part(i):   # 컷 하나. 자막은 ffmpeg가 얹는다
    c, n = C[i], N[i]; o = os.path.join(B, "p_%s.mp4" % c["id"]); base = f"[0:v]scale={W}:{HH}:flags=lanczos,unsharp=5:5:0.35[v]"; inp = ["-i", k(c)]
    if c.get("cap"):
        t = os.path.join(B, "t_%s.png" % c["id"]); cap(c["cap"]).save(t); inp += ["-loop", "1", "-framerate", str(FPS), "-i", t]
        base += f";[1:v]format=rgba{',fade=t=in:st=%s:d=0.1:alpha=1' % c['at'] if c['at'] else ''}[t];[v][t]overlay=0:{c.get('y', 1330)}:enable='gte(t,{c['at']})'"
    else: base += ";[v]null"
    subprocess.run(FF + inp + ["-filter_complex", base + ",format=yuv420p[o]", "-map", "[o]", "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "17", o], check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", o], capture_output=True, text=True, check=True).stdout.strip().strip(",")); assert got == n, (c["id"], got, n); return o
def video(out):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: P = list(ex.map(part, range(len(C))))
    l = os.path.join(B, "l.txt"); open(l, "w", encoding="utf-8").write("".join("file '%s'\n" % os.path.basename(p) for p in P)); subprocess.run(FF + ["-f", "concat", "-i", l, "-c", "copy", out], check=True)
def loud(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]; return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def audio(out):
    sr = 48000; m, = glob.glob(os.path.join(H, "*_bgm.mp3")); q = D["quiet"]; t0, t1 = ST[q[0]] + q[1], ST[q[2]] + q[3]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(D["bgm_from"]), "-t", str(TOTAL), "-i", m, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    t = np.arange(len(x)) / sr; g = np.where((t < t0) | (t >= t1), 1., 0.); g *= np.clip((t0 + .03 - t) / .03, 0, 1) + (t >= t1); g *= np.where(t >= t1, np.clip((t - t1) / .02, 0, 1), 1) * np.clip((TOTAL - t) / .4, 0, 1)
    subprocess.run(FF + ["-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", out], input=(x * g[:, None]).astype(np.float32).tobytes(), check=True)
def make():
    miss = [c["id"] for c in C if not os.path.exists(k(c))]
    if miss: sys.exit("먼저 clips: " + ",".join(miss))
    v, w = os.path.join(B, "v.mp4"), os.path.join(B, "a.wav"); video(v); audio(w); gain = LUFS - loud(w)[0]
    for _ in range(5):
        subprocess.run(FF + ["-i", v, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", OUT], check=True); I, P = loud(OUT)
        if abs(I - LUFS) < .3: break
        gain += LUFS - I
    mob = os.path.join(B, "0101-01_mobile.mp4"); br = int(4.6e6 * 8 / TOTAL / 1000) - 128
    subprocess.run(FF + ["-i", OUT, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{br}k", "-maxrate", f"{br * 2}k", "-bufsize", f"{br * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mob], check=True)
    print("%.2f초 / %.1f LUFS / %.1f dBTP / %.1fMB / 휴대폰 %.1fMB" % (TOTAL, I, P, os.path.getsize(OUT) / 1e6, os.path.getsize(mob) / 1e6), {a: round(b, 2) for a, b in ST.items()})
def sheet(name, a, b, step=1 / 6):
    n = int((b - a) / step + 1e-6) + 1; subprocess.run(FF + ["-ss", str(a), "-t", str(b - a), "-i", OUT, "-vf", f"fps={1 / step},scale=300:-1,tile=6x{-(-n // 6)}", "-frames:v", "1", os.path.join(H, "preview", name)], check=True)
if __name__ == "__main__":
    q = sys.argv[1:]
    if q[0] == "clips": sys.exit(bool(clips(q[1].split(",") if len(q) > 1 else None)))
    if q[0] == "make": make()
    if q[0] == "sheet": sheet(q[1], *map(float, q[2:]))
    if q[0] == "thumb":   # 자막 없는 컷에서 그대로 뽑는다
        t = float(q[1]); c = [c for c in C if ST[c["id"]] <= t + 1e-6][-1]; assert not (c.get("cap") and t - ST[c["id"]] >= c["at"]), "자막이 있는 순간입니다"
        subprocess.run(FF + ["-ss", str(t), "-i", OUT, "-frames:v", "1", "-q:v", "2", os.path.join(FIN, "0101-01_thumb.jpg")], check=True)
