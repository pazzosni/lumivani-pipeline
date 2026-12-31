# -*- coding: utf-8 -*-
"""1231-02 조립. shots.json 의 컷 순서대로 30fps 컷을 만들고(1.0배속) 자막과 음악만 얹는다. 효과음·목소리 없음.
build.py cuts [컷,컷] : 클립 → _build/k_이름.mp4 (컷길이맞추기) + 떨림검사
build.py make         : 자막·음악 얹기 → final/   (ai-toolkit 파이썬으로 실행)"""
import os, sys, json, subprocess, math
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "_build"); FIN = os.path.join(H, "..", "final"); os.makedirs(B, exist_ok=True)
S = json.load(open(os.path.join(H, "shots.json"), encoding="utf8")); C = S["cuts"]; FPS = 30
TOOL = r"H:\LUMIVANI\tools\떨림방지"; XB = os.path.join(H, "..", "..", "..", "fonts", "Inter-ExtraBold.otf")
run = lambda a, **k: subprocess.run(a, check=True, **k); FF = ["ffmpeg", "-y", "-loglevel", "error"]
NF = [round(c["sec"] * FPS) for c in C]; ST = [sum(NF[:i]) / FPS for i in range(len(C) + 1)]; TOTAL = ST[-1]
def cut(c):
    k = os.path.join(B, f"k_{c['id']}.mp4"); src = os.path.join(H, "후보영상_v2", c["file"] + ".mp4"); a = c.get("at", 0) / 16
    t = os.path.join(B, f"t_{c['id']}.mp4"); run(FF + ["-i", src, "-vf", f"trim=start_frame={c.get('at', 0)}:end_frame={c.get('at', 0) + round(c['sec'] * 16) + 1},setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "6", "-r", "16", t])
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(TOOL, "컷길이맞추기.py"), t, k, "--sec", f"{c['sec']:.4f}"], capture_output=True, text=True, encoding="utf8", errors="replace")
    q = subprocess.run([sys.executable, "-X", "utf8", os.path.join(TOOL, "떨림검사.py"), k, "--cuts", "0"], capture_output=True, text=True, encoding="utf8", errors="replace")
    return (r.stdout + r.stderr)[-300:] + (q.stdout + q.stderr)[-200:]
def cap(txt, fs, small=False):                 # *강조* 는 노랑. 줄바꿈은 |
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); return im, d
def caption(c):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = c.get("y", 1330)
    for ln in c["cap"].split("|"):
        fs = c.get("fs", 84); f = ImageFont.truetype(XB, fs); w = d.textlength(ln.replace("*", ""), f)
        while w > 960: fs -= 2; f = ImageFont.truetype(XB, fs); w = d.textlength(ln.replace("*", ""), f)
        x = 540 - w / 2; hot = False
        for p in ln.split("*"):
            d.text((x, y), p, font=f, fill=(255, 214, 0) if hot else "white", anchor="lm", stroke_width=9, stroke_fill=(12, 12, 16)); x += d.textlength(p, f); hot = not hot
        y += int(fs * 1.22)
    if c.get("src"): d.text((540, y - 6), c["src"], font=ImageFont.truetype(XB, 34), fill="white", anchor="mm", stroke_width=5, stroke_fill=(12, 12, 16))
    p = os.path.join(B, f"cap_{c['id']}_{c.get('n', 0)}.png"); im.save(p); return p
def part(i):
    c = C[i]; o = os.path.join(B, f"c{i}.mp4"); caps = c.get("caps") or ([dict(cap=c["cap"], **{k: c[k] for k in ("y", "fs", "src", "from") if k in c})] if c.get("cap") else [])
    a = FF + ["-i", os.path.join(B, f"k_{c['id']}.mp4")]; v = "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[v0]"
    for n, q in enumerate(caps):
        q = dict(q, id=c["id"], n=n); a += ["-loop", "1", "-r", "30", "-t", f"{c['sec']:.4f}", "-i", caption(q)]; s = q.get("from", 0); e = q.get("to", 99)
        v += f";[{n+1}:v]format=rgba,fade=t=in:st={s}:d=0.1:alpha=1[p{n}];[v{n}][p{n}]overlay=0:0:enable='between(t,{s},{e})':shortest=0[v{n+1}]"
    run(a + ["-filter_complex", v, "-map", f"[v{len(caps)}]", "-frames:v", str(NF[i]), "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", o])
def meas(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def make():
    with ThreadPoolExecutor(5) as ex: list(ex.map(part, range(len(C))))
    open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'c{i}.mp4'\n" for i in range(len(C)))); v = os.path.join(B, "v.mp4"); run(FF + ["-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", v])
    ix = {c["id"]: i for i, c in enumerate(C)}; m = S["bgm"]; t = lambda q: ST[ix[q[0]]] + q[1]; off, on = t(m["off"]), t(m["on"])   # 음악: 처음~off, 멈춤, on~끝
    a = f"[0:a]atrim={m['ss']}:{m['ss'] + off + .06:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={off:.3f}:d=0.06[a];[1:a]atrim={m['ss2']}:{m['ss2'] + TOTAL - on:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={TOTAL - on - .7:.3f}:d=0.7,adelay={int(on * 1000)}:all=1[b];[a][b]amix=2:normalize=0:duration=longest,apad=whole_dur={TOTAL:.3f}[o]"
    w = os.path.join(B, "mix.wav"); bg = os.path.join(H, m["file"]); run(FF + ["-i", bg, "-i", bg, "-filter_complex", a, "-map", "[o]", "-t", f"{TOTAL:.3f}", "-ar", "48000", "-ac", "2", w])
    out = os.path.join(FIN, "1231-02_final.mp4"); mob = os.path.join(FIN, "1231-02_mobile.mp4"); g = -15 - meas(w)[0]
    for _ in range(5):
        run(FF + ["-i", v, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out]); I, P = meas(out)
        if abs(I + 15) < .2: break
        g += -15 - I
    br = int(5.2e6 * 8 / TOTAL / 1000) - 128; run(FF + ["-i", out, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-b:v", f"{br}k", "-maxrate", f"{br*2}k", "-bufsize", f"{br*2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mob])
    print(f"길이 {TOTAL:.2f}초 / {I} LUFS / {P} dBTP / {os.path.getsize(out)/1e6:.1f}MB / 휴대폰 {os.path.getsize(mob)/1e6:.1f}MB", {c['id']: round(s, 2) for c, s in zip(C, ST)})
if __name__ == "__main__":
    if sys.argv[1] == "cuts":
        k = sys.argv[2].split(",") if len(sys.argv) > 2 else None; L = [c for c in C if not k or c["id"] in k]
        with ThreadPoolExecutor(4) as ex:
            for c, r in zip(L, ex.map(cut, L)): print("==", c["id"], r)
    else: make()
