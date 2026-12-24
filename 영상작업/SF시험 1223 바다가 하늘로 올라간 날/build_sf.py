# -*- coding: utf-8 -*-
"""SF시험 조립. python.exe -X utf8 build_sf.py   (컷 고르기는 cuts.json: [{"f":영상,"a":시작초(보간본),"step":화면 길이}])
끝 장면이 첫 장면으로 겹쳐 들어가므로 반복 재생이 이어진다. 음성 없음, 소리는 전부 직접 합성."""
import json, os, subprocess, re
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
W = "_작업"; os.makedirs(W, exist_ok=True); os.makedirs("final", exist_ok=True)
C = json.load(open("cuts.json", encoding="utf-8")); N = len(C); SR = 48000
CAP = ["그날, 바다가 하늘로 올라갔다.", "사람들은 물이 사라진 줄만 알았다.", "하지만 깊은 곳에 살던 것들도 함께 올라갔다.",
       "그것은 우리의 얼굴을 하고 있었다.", "등 위에는 누군가 아직 살고 있었다.", "그리고 처음으로, 바다가 나를 내려다봤다."]
TR = [("fade", .5), ("fadeblack", .9), ("fade", .5), ("fade", .5), ("fadeblack", .6), ("fade", .6)]   # i컷 → 다음 컷, 마지막은 → 첫 장면
D0 = TR[-1][1]; st = [c["step"] for c in C]; TOTAL = sum(st)
off = np.cumsum(st)                     # 자르기 전 i번째 전환 시작
begin = [0] + [off[i] - D0 + TR[i][1] for i in range(N - 1)]    # 완성본에서 컷이 다 드러나는 때
def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
def smooth(f):
    o = os.path.join(W, "보간_" + os.path.splitext(os.path.basename(f))[0] + ".mp4")
    if not os.path.exists(o):
        ff("-i", f, "-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB", "-r", "30", "-an", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", o)
    return o
def caps():
    fo = ImageFont.truetype(r"C:\Windows\Fonts\NotoSerifKR-VF.ttf", 47); fo.set_variation_by_axes([500])
    for i, t in enumerate(CAP):
        im = Image.new("RGBA", (1080, 1920)); m = Image.new("L", im.size); d = ImageDraw.Draw(m); x = (1080 - d.textlength(t, font=fo)) / 2
        assert x > 60, t
        d.text((x, 1694 if i == 2 else 1606), t, font=fo, fill=255)
        from PIL import ImageFilter
        sh = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 3)))
        yy, xx = np.mgrid[0:1920, 0:1080]; gl = np.clip(1 - np.hypot((xx - 540) / 620, (yy - 1640) / 150), 0, 1) ** .8 * [40, 40, 40, 40, 190, 70][i]
        im.paste((0, 0, 0, 255), mask=Image.fromarray(np.maximum(gl, np.asarray(sh)).astype(np.uint8))); im.paste((240, 240, 236, 255), mask=m); im.save(os.path.join(W, f"cap{i}.png"))
def shadow():
    y, x = np.mgrid[0:1920:4, 0:1800:4]; e = np.clip(1.25 - np.hypot((x - 900) / 800, (y - 1150) / 1150), 0, 1); e = e * e * (3 - 2 * e)
    im = Image.fromarray((e * 105).astype(np.uint8)).resize((1800, 1920), Image.BICUBIC); o = Image.new("RGBA", im.size, (4, 10, 14, 0)); o.putalpha(im); o.save(os.path.join(W, "shadow.png"))
def dark(i, L):   # 검은 전환: xfade fadeblack 은 갑자기 꺼져서 앞뒤 컷을 직접 어둡게 한다
    o = ""
    if i < N and TR[i][0] == "fadeblack": h = TR[i][1] / 2; o += f",fade=out:st={L - 2 * h:.3f}:d={h:.3f}"
    if 0 < i <= N and TR[i - 1][0] == "fadeblack": h = TR[i - 1][1] / 2; o += f",fade=in:st={h:.3f}:d={h:.3f}"
    return o
def video():
    a = []; f = []; shadow()
    for i in range(N + 1):
        c = C[i % N]; L = st[i] + TR[i][1] if i < N else D0
        a += ["-i", smooth(c["f"])]
        f.append(f"[{i}:v]trim={c['a']}:{c['a'] + L:.4f},setpts=PTS-STARTPTS,fps=30,settb=AVTB,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p{',' + c['fx'] if c.get('fx') else ''}{dark(i, L)}[{'q' if c.get('shadow') else 'c'}{i}]")
        if c.get("shadow"): f.append(f"[q{i}][{2 * N + 1}:v]overlay=x='-1800+2880*(t-0.6)/{L - 1.1:.3f}':y=0:shortest=1,format=yuv420p[c{i}]")
    p = "c0"
    for i in range(N):
        f.append(f"[{p}][c{i + 1}]xfade=transition=fade:duration={TR[i][1]}:offset={off[i]:.4f}[x{i}]"); p = f"x{i}"
    f.append(f"[{p}]trim={D0}:{D0 + TOTAL:.4f},setpts=PTS-STARTPTS,"
             "eq=contrast=1.05:saturation=0.9,colorbalance=bs=0.03:bm=0.025:gm=-0.02:rh=0.01,vignette=PI/5.5,noise=alls=7:allf=t+u[g]")
    p = "g"
    for i in range(N):
        s, e = (begin[i] + (.5 if i else .4)), (begin[i + 1] - TR[i][1] - .1 if i < N - 1 else TOTAL - .75)
        a += ["-loop", "1", "-t", f"{TOTAL:.3f}", "-r", "30", "-i", os.path.join(W, f"cap{i}.png")]
        f.append(f"[{N + 1 + i}:v]format=rgba,fade=in:st={s:.3f}:d=0.4:alpha=1,fade=out:st={e - .35:.3f}:d=0.35:alpha=1[k{i}]")
        f.append(f"[{p}][k{i}]overlay=enable='between(t,{s:.3f},{e:.3f})'[o{i}]"); p = f"o{i}"; print(f"자막 {i + 1}: {s:.2f}~{e:.2f}")
    a += ["-loop", "1", "-r", "30", "-t", "8", "-i", os.path.join(W, "shadow.png")]
    ff(*a, "-filter_complex", ";".join(f), "-map", f"[{p}]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(W, "v.mp4"))
def sound():
    r = np.random.default_rng(1223); n = int(TOTAL * SR); t = np.arange(n) / SR; ph = 2 * np.pi * t / TOTAL     # ph: 반복해도 이어지는 느린 흔들림
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), np.concatenate([x, x]))[n:]
    o = np.zeros((n, 2))
    for ch in (0, 1):
        w = r.standard_normal(n); s = .9 * ch
        o[:, ch] += bp(w, 180, 700) * (.10 + .05 * np.sin(3 * ph + s) + .03 * np.sin(7 * ph + 1 + s)) + bp(w, 900, 2600) * (.018 + .014 * np.sin(5 * ph + 2 + s))
        o[:, ch] += bp(r.standard_normal(n), 35, 120) * (.30 + .10 * np.sin(2 * ph + s))
    f0 = round(55 * TOTAL) / TOTAL; f1 = round(82.5 * TOTAL) / TOTAL
    o += ((np.sin(2 * np.pi * f0 * t) + .5 * np.sin(4 * np.pi * f0 * t) + .5 * np.sin(2 * np.pi * f1 * t)) * (.035 + .015 * np.sin(4 * ph)))[:, None]
    ir = r.standard_normal((int(2.4 * SR), 2)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    ev = np.zeros((n, 2))
    def put(at, s, pan=.5):
        ix = (int(at * SR) + np.arange(len(s))) % n; np.add.at(ev[:, 0], ix, s * (1 - pan) * 1.4); np.add.at(ev[:, 1], ix, s * pan * 1.4)
    def drop(a, f=900): x = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (f * x + f * 3.2 * x ** 2)) * np.exp(-x * 42) * np.minimum(1, x / .002) * a
    mid = off[1] - D0 + TR[1][1] / 2                    # 생물이 드러나기 시작하는 때 (검은 화면 한가운데)
    for _ in range(26):
        at = r.uniform(0, TOTAL)
        if not mid - 1.6 < at < mid + .1: put(at, drop(r.uniform(.05, .16), r.uniform(600, 1500)), r.uniform(.2, .8))
    x = np.arange(int(3.8 * SR)) / SR; e = np.sin(np.pi * np.minimum(1, x / 3.8)) ** .8 * np.minimum(1, x / .25)     # 생물 울음
    g = 2 * np.pi * np.cumsum(92 - 26 * x / 3.8 + 5 * np.sin(2 * np.pi * .7 * x)) / SR
    put(mid + .35, sum(np.sin(k * g) / k ** 1.1 for k in range(1, 8)) * e * .16)
    x = np.arange(int(2.2 * SR)) / SR; hit = np.sin(2 * np.pi * (38 * x + 9 * (1 - np.exp(-x * 9)))) * np.exp(-x * 2.4) * np.minimum(1, x / .006)
    put(mid, hit * .5); put(begin[5] + .2, hit * .3)
    x = np.arange(int(.5 * SR)) / SR                    # 컷 4 도자기 금 가는 소리
    for q in (1.6, 1.68, 1.83, 2.02): put(begin[3] + q, r.standard_normal(len(x)) * np.exp(-x * 160) * .16 + np.sin(2 * np.pi * r.uniform(2200, 3600) * x) * np.exp(-x * 60) * .05, r.uniform(.35, .65))
    wet = np.stack([fftconvolve(np.tile(ev[:, c], 2), ir[:, c])[n:2 * n] for c in (0, 1)], 1); o += ev + wet * .5
    gap = np.interp(t, [mid - .62, mid - .5, mid - .004, mid], [1, 0, 0, 1]); o *= gap[:, None]
    print("소리 비움 %.2f~%.2f" % (mid - .5, mid)); o /= np.abs(o).max() / .7
    wavfile.write(os.path.join(W, "a.wav"), SR, (o * 32767).astype(np.int16))
def lufs(f):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", s)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)[-1])
def mix():
    g = -15 - lufs(os.path.join(W, "a.wav"))[0]; o = "final/SF시험_v1.mp4"
    for _ in range(3):
        ff("-i", os.path.join(W, "v.mp4"), "-i", os.path.join(W, "a.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.66:level=false", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", o)
        i, p = lufs(o); print("소리 %.1f LUFS, 최고 %.1f dBFS" % (i, p))
        if abs(i + 15) < .3: break
        g += -15 - i
    ff("-i", o, "-c:v", "libx264", "-preset", "medium", "-b:v", "5M", "-maxrate", "6M", "-bufsize", "10M", "-c:a", "copy", "-movflags", "+faststart", "final/SF시험_v1_미리보기.mp4")
    print("길이 %.2f초, 미리보기 %.1fMB" % (TOTAL, os.path.getsize("final/SF시험_v1_미리보기.mp4") / 1e6))
if __name__ == "__main__":
    import sys
    sound()
    if "sound" not in sys.argv: caps(); video(); mix()
