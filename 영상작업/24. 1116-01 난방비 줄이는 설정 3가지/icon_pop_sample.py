# 아이콘 팝업 연출 샘플 (1116-01) — 배경 부드러운 흐림(어둡게 X) + 가운데 아이콘 + 팝 소리
# 사용: python3 icon_pop_sample.py  → _sample_iconpop_AB.mp4 (A=흐림 약하게, B=흐림 강하게)
import os, subprocess, wave, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(HERE, "..", "23. 1113-01 추수감사절 전 냉동고 정리 3가지", "1113-01_s3c.jpg")
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
W, H, FPS = 1080, 1920, 24
DUR = 3.2
T_IN, T_HOLD_END, T_OUT_END = 0.5, 1.75, 2.0   # 등장 시작 / 머묾 끝 / 사라짐 끝
ICON_W = 520                                   # 아이콘 폭(화면 폭의 약 48%)

def cover(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def thermostat_icon(size):
    S = size * 4; c = S // 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(S * 0.46)
    d.ellipse((c - r, c - r, c + r, c + r), fill=(245, 247, 250, 255), outline=(190, 196, 205, 255), width=S // 60)
    r2 = int(S * 0.36)
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(28, 44, 58, 255))
    # 눈금
    for i in range(25):
        a = math.radians(135 + i * 270 / 24)
        r_a, r_b = S * 0.40, S * (0.435 if i % 4 == 0 else 0.42)
        d.line((c + r_a * math.cos(a), c + r_a * math.sin(a), c + r_b * math.cos(a), c + r_b * math.sin(a)),
               fill=(120, 128, 140, 255), width=S // 110)
    # 주황 호(설정 온도)
    r3 = int(S * 0.29)
    d.arc((c - r3, c - r3, c + r3, c + r3), 135, 300, fill=(255, 150, 40, 255), width=S // 22)
    d.arc((c - r3, c - r3, c + r3, c + r3), 300, 45, fill=(70, 90, 108, 255), width=S // 22)
    a = math.radians(300); kx, ky = c + r3 * math.cos(a), c + r3 * math.sin(a); k = S // 28
    d.ellipse((kx - k, ky - k, kx + k, ky + k), fill=(255, 255, 255, 255))
    # 가운데 불꽃 모양(난방 표시)
    f = S * 0.11
    d.polygon([(c, c - f * 1.25), (c + f * 0.8, c + f * 0.25), (c + f * 0.45, c + f * 0.95), (c - f * 0.45, c + f * 0.95), (c - f * 0.8, c + f * 0.25)],
              fill=(255, 150, 40, 255))
    d.ellipse((c - f * 0.8, c - f * 0.1, c + f * 0.8, c + f * 1.1), fill=(255, 150, 40, 255))
    d.ellipse((c - f * 0.38, c + f * 0.3, c + f * 0.38, c + f * 1.0), fill=(255, 220, 120, 255))
    return im.resize((size, size), Image.LANCZOS)

def with_shadow(icon):
    pad = 80
    base = Image.new("RGBA", (icon.width + pad * 2, icon.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    a = icon.split()[3].point(lambda v: int(v * 0.45))
    sh.paste((0, 0, 0, 255), (pad, pad + 18), a)
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    base.alpha_composite(sh); base.alpha_composite(icon, (pad, pad))
    return base

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop_scale(u):            # 0→1: 작게 시작해 통 하고 커졌다가 자리 잡음
    u = max(0.0, min(1.0, u))
    return 1 - math.exp(-7 * u) * math.cos(11 * u) * (1 - u * 0.0)

def state(t):
    """(흐림 정도 0~1, 아이콘 크기 배율, 아이콘 불투명도)"""
    if t < T_IN: return 0, 0, 0
    if t < T_HOLD_END:
        return ease((t - T_IN) / 0.22), 0.25 + 0.75 * pop_scale((t - T_IN) / 0.45), min(1, (t - T_IN) / 0.08)
    if t < T_OUT_END:
        u = ease((t - T_HOLD_END) / (T_OUT_END - T_HOLD_END))
        return 1 - u, 1 - 0.2 * u, 1 - u
    return 0, 0, 0

def render(tag, radius, tmp):
    bg = cover(Image.open(BG).convert("RGB"))
    icon = with_shadow(thermostat_icon(ICON_W))
    font = ImageFont.truetype(FONT, 110)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        b, sc, al = state(t)
        fr = bg.filter(ImageFilter.GaussianBlur(radius * b)) if b > 0.01 else bg.copy()
        if al > 0:
            ic = icon.resize((max(2, round(icon.width * sc)), max(2, round(icon.height * sc))), Image.LANCZOS)
            if al < 1: ic.putalpha(ic.split()[3].point(lambda v: int(v * al)))
            fr = fr.convert("RGBA"); fr.alpha_composite(ic, ((W - ic.width) // 2, int(H * 0.47) - ic.height // 2)); fr = fr.convert("RGB")
        d = ImageDraw.Draw(fr)
        d.text((60, 60), tag, font=font, fill=(255, 221, 51), stroke_width=8, stroke_fill=(0, 0, 0))
        fr.save(os.path.join(tmp, f"{tag}_{i:04d}.jpg"), quality=92)

def pop_wav(path):
    sr = 44100; n = int(sr * DUR); x = np.zeros(n)
    m = int(sr * 0.16); tt = np.arange(m) / sr
    f = 300 + 620 * np.exp(-tt * 38)                      # 높은 음에서 빠르게 내려오는 "팝"
    ph = 2 * np.pi * np.cumsum(f) / sr
    s = np.sin(ph) * np.exp(-tt * 30) * 0.55 + np.sin(ph * 2) * np.exp(-tt * 55) * 0.15
    s[:40] *= np.linspace(0, 1, 40)
    k = int(sr * T_IN); x[k:k + m] += s
    m2 = int(sr * 0.10); t2 = np.arange(m2) / sr           # 사라질 때 아주 작은 "슉"
    s2 = np.sin(2 * np.pi * (500 - 1800 * t2) * t2) * np.exp(-t2 * 40) * 0.12
    k2 = int(sr * T_HOLD_END); x[k2:k2 + m2] += s2
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    tmp = os.path.expanduser("~/iconpop_tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    wav = os.path.join(tmp, "pop.wav"); pop_wav(wav)
    parts = []
    for tag, radius in (("A", 9), ("B", 22)):
        render(tag, radius, tmp)
        out = os.path.join(tmp, f"{tag}.mp4"); parts.append(out)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, f"{tag}_%04d.jpg"),
                        "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    final = os.path.join(tmp, "AB.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", final], check=True)
    shutil.copy(final, os.path.join(HERE, "_sample_iconpop_AB.mp4"))
    for tag in "AB":
        shutil.copy(os.path.join(tmp, f"{tag}_0024.jpg"), os.path.join(HERE, f"_sample_iconpop_{tag}.jpg"))
    print("done")
