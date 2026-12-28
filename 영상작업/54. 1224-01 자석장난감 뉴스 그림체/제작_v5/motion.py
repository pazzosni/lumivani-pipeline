# 0.2초 간격 여러 장 비교: v4 위, v5 아래. motion.py 나갈jpg 시작시각 장수 간격 너비 [여러 시작시각...]
import sys, io, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
out, starts, n, dt, wd = sys.argv[1], [float(x) for x in sys.argv[2].split(",")], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); F = ImageFont.truetype("../../fonts/Inter-Bold.otf", 28)
def g(a): v, t = a; return Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"../final/1224-01_final_{v}.mp4", "-frames:v", "1", "-vf", "crop=1080:1180:0:240", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout)).convert("RGB")
jobs = [(v, s + i * dt) for s in starts for v in ("v4", "v5") for i in range(n)]
with ThreadPoolExecutor(8) as ex: im = list(ex.map(g, jobs))
h = wd * 1180 // 1080; S = Image.new("RGB", ((wd + 6) * n, (h + 42) * len(starts) * 2), (18, 18, 22)); d = ImageDraw.Draw(S)
for q, ((v, t), a) in enumerate(zip(jobs, im)): x, y = q % n * (wd + 6) + 3, q // n * (h + 42); d.text((x + 6, y + 5), f"{v}  {t:.2f}s", (255, 222, 40) if v == "v4" else (120, 255, 150), F); S.paste(a.resize((wd, h), Image.LANCZOS), (x, y + 40))
S.save(out, quality=90)
