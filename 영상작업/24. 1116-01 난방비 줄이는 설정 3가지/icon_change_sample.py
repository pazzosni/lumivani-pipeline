# 바뀌는 아이콘 샘플 (1116-01): 온도조절기 68°F → 60°F, 배경 흐림 B(강하게), 팝 + 틱 소리
import os, subprocess, wave, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from icon_pop_sample import cover, with_shadow, ease, pop_scale, BG, FONT, W, H, FPS
DUR, T_IN, T_CH0, T_CH1, T_HOLD_END, T_OUT_END = 3.6, 0.5, 1.2, 1.65, 2.5, 2.72
ICON_W, BLUR = 520, 22
ORANGE, TEAL = (255, 150, 40), (64, 205, 190)
def mix(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
def thermostat(size, u):
    """u=0 → 68°F(주황), u=1 → 60°F(청록)"""
    S = size * 3; c = S // 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(S * 0.46)
    d.ellipse((c - r, c - r, c + r, c + r), fill=(245, 247, 250, 255), outline=(190, 196, 205, 255), width=S // 60)
    r2 = int(S * 0.36)
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(28, 44, 58, 255))
    for i in range(25):
        a = math.radians(135 + i * 270 / 24); ra, rb = S * 0.40, S * (0.435 if i % 4 == 0 else 0.42)
        d.line((c + ra * math.cos(a), c + ra * math.sin(a), c + rb * math.cos(a), c + rb * math.sin(a)), fill=(120, 128, 140, 255), width=S // 110)
    col = mix(ORANGE, TEAL, u)
    end = 315 - 95 * u                       # 호가 줄어듦(온도 내림)
    r3 = int(S * 0.29); box = (c - r3, c - r3, c + r3, c + r3)
    d.arc(box, 135, 45, fill=(70, 90, 108, 255), width=S // 22)
    d.arc(box, 135, end, fill=col + (255,), width=S // 22)
    a = math.radians(end); kx, ky = c + r3 * math.cos(a), c + r3 * math.sin(a); k = S // 26
    d.ellipse((kx - k, ky - k, kx + k, ky + k), fill=(255, 255, 255, 255))
    val = round(68 - 8 * u)
    f = ImageFont.truetype(FONT, int(S * 0.20)); t = f"{val}°"
    tw = f.getlength(t); d.text((c - tw / 2 + S * 0.012, c - S * 0.13), t, font=f, fill=(255, 255, 255, 255))
    f2 = ImageFont.truetype(FONT, int(S * 0.062)); t2 = "F"
    d.text((c - f2.getlength(t2) / 2, c + S * 0.10), t2, font=f2, fill=col + (255,))
    return im.resize((size, size), Image.LANCZOS)
def state(t):
    if t < T_IN: return 0, 0, 0
    if t < T_HOLD_END: return ease((t - T_IN) / 0.22), 0.25 + 0.75 * pop_scale((t - T_IN) / 0.45), min(1, (t - T_IN) / 0.08)
    if t < T_OUT_END:
        u = ease((t - T_HOLD_END) / (T_OUT_END - T_HOLD_END)); return 1 - u, 1 - 0.2 * u, 1 - u
    return 0, 0, 0
def wav(path):
    sr = 44100; x = np.zeros(int(sr * DUR))
    def add(t0, s): k = int(sr * t0); x[k:k + len(s)] += s
    tt = np.arange(int(sr * 0.16)) / sr; f = 300 + 620 * np.exp(-tt * 38); ph = 2 * np.pi * np.cumsum(f) / sr
    s = np.sin(ph) * np.exp(-tt * 30) * 0.55 + np.sin(ph * 2) * np.exp(-tt * 55) * 0.15; s[:40] *= np.linspace(0, 1, 40); add(T_IN, s)
    for i in range(8):                       # 숫자가 내려갈 때 "틱틱틱"(점점 낮아짐)
        t1 = np.arange(int(sr * 0.035)) / sr
        add(T_CH0 + (T_CH1 - T_CH0) * i / 8, np.sin(2 * np.pi * (1500 - 70 * i) * t1) * np.exp(-t1 * 120) * 0.22)
    t2 = np.arange(int(sr * 0.22)) / sr      # 다 바뀌면 맑은 "딩"
    add(T_CH1, (np.sin(2 * np.pi * 1320 * t2) + 0.5 * np.sin(2 * np.pi * 1980 * t2)) * np.exp(-t2 * 16) * 0.22)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
if __name__ == "__main__":
    tmp = os.path.expanduser("~/iconchg_tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    bg = cover(Image.open(BG).convert("RGB")); cache = {}
    for i in range(int(DUR * FPS)):
        t = i / FPS; b, sc, al = state(t)
        fr = bg.filter(ImageFilter.GaussianBlur(BLUR * b)) if b > 0.01 else bg.copy()
        if al > 0:
            u = round(ease((t - T_CH0) / (T_CH1 - T_CH0)), 2)
            if u not in cache: cache[u] = with_shadow(thermostat(ICON_W, u))
            bump = 1 + 0.06 * math.sin(math.pi * min(1, max(0, (t - T_CH1) / 0.25))) if t >= T_CH1 else 1   # 다 바뀐 순간 살짝 통
            ic = cache[u]; s = sc * bump
            ic = ic.resize((max(2, round(ic.width * s)), max(2, round(ic.height * s))), Image.LANCZOS)
            if al < 1: ic.putalpha(ic.split()[3].point(lambda v: int(v * al)))
            fr = fr.convert("RGBA"); fr.alpha_composite(ic, ((W - ic.width) // 2, int(H * 0.47) - ic.height // 2)); fr = fr.convert("RGB")
        fr.save(os.path.join(tmp, f"f_{i:04d}.jpg"), quality=92)
    wp = os.path.join(tmp, "a.wav"); wav(wp); out = os.path.join(HERE if (HERE := os.path.dirname(os.path.abspath(__file__))) else ".", "_sample_iconchange_68to60.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f_%04d.jpg"), "-i", wp,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
    for n, i in (("a", int(1.0 * FPS)), ("b", int(2.0 * FPS))): shutil.copy(os.path.join(tmp, f"f_{i:04d}.jpg"), os.path.join(os.path.dirname(out), f"_sample_iconchange_{n}.jpg"))
    print("done")
