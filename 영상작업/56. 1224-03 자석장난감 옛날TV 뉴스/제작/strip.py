# 입 프레임 줄 아래에 같은 시간축의 소리 그림(스펙트로그램)+파형: run.py strip.py 이름_NN 시작 끝 [밀기초]
import sys, numpy as np, soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import spectrogram
from sync import *
name, a, z = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); sh = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else LAG
name, _, sub = name.partition(":"); n = sub or name.rsplit("_", 1)[0]; q = S[n]; F = rd(os.path.join(H, "후보v2", name + ".mp4")); i0 = max(0, round((a - q["t0"] - sh) * 16)); i1 = min(len(F), round((z - q["t0"] - sh) * 16)); tr = track(F[:i1]); M = mouths(F[:i1], tr); s, r = sf.read(os.path.join(H, "_build", "s_%s.wav" % q.get("src", n)))
c = int(sys.argv[5]) if len(sys.argv) > 5 else 14; cw = 140; ch = 93; Z = Image.new("RGB", (c * cw, -(-(i1 - i0) // c) * (ch + 175)), (16, 16, 20)); d = ImageDraw.Draw(Z)
f, t, P = spectrogram(s, r, nperseg=240, noverlap=216, nfft=1024); P = np.log10(P + 1e-9); P = np.clip((P - P.max() + 5) / 5, 0, 1)[:200][::-1]                   # 0~4.7kHz
for k, i in enumerate(range(i0, i1)):
    x, y = k % c * cw, k // c * (ch + 175); Z.paste(Image.fromarray(M[i]).resize((cw - 2, ch), Image.LANCZOS), (x, y)); u = i / 16 + sh; T = np.clip(np.searchsorted(t, u - 1 / 32 + np.arange(cw) / cw / 16), 0, len(t) - 1); Z.paste(Image.fromarray((P[:, T] * 255).astype(np.uint8)).resize((cw, 110)), (x, y + ch + 2)); w_ = s[np.clip(((u - 1 / 32 + np.arange(cw) / cw / 16) * r).astype(int), 0, len(s) - 1)]
    for j, v in enumerate(w_): d.line([x + j, y + ch + 135 - 20 * abs(v), x + j, y + ch + 135 + 20 * abs(v)], (90, 200, 120))
    d.text((x + 2, y + ch + 157), "%.2f" % (q["t0"] + u), (255, 255, 255), font_size=14); d.line([x + cw // 2, y + ch, x + cw // 2, y + ch + 112], (255, 90, 90))
Z.save(os.path.join(H, "preview", "strip_%s.jpg" % (name + sub)), quality=92)
