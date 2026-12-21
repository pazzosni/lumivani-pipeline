# w5 첫 프레임에서 나무색(의자)만 골라 노란 테두리 + 바깥 빛 번짐 그림을 만든다 → _build/glow_w5.png (+ 확인용 glow_check.jpg)
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, box = sys.argv[1], tuple(map(int, sys.argv[2].split(",")))     # 의자가 있는 칸 x0,y0,x1,y1
im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(float) / 255
hsv = np.asarray(im.convert("HSV")).astype(float)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
wood = (h > 14) & (h < 31) & (s > .55) & (s < .93) & (v > .25) & (v < .78)
m = np.zeros_like(wood); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = wood[y0:y1, x0:x1]
m = nd.binary_opening(m, iterations=2); m = nd.binary_closing(m, iterations=3)
lab, n = nd.label(m); sz = nd.sum(m, lab, range(1, n + 1))
keep = np.isin(lab, [i + 1 for i, z in enumerate(sz) if z > 1500]); m = keep
print("chair px", int(m.sum()), "bbox", nd.find_objects(m.astype(int))[0])
ring = nd.binary_dilation(m, iterations=9) & ~nd.binary_dilation(m, iterations=2)
H, W = m.shape
line = Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
glow = Image.fromarray((nd.binary_dilation(m, iterations=8) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))
ga = np.asarray(glow).astype(float) / 255 * .85; la = np.asarray(line).astype(float) / 255
ga = ga * (1 - m * .85)                                                 # 의자 위는 빛을 얇게(의자가 보이게)
alpha = np.clip(np.maximum(ga, la), 0, 1)
col = np.zeros((H, W, 3)); col[:] = (255, 214, 40); col[la > .3] = (255, 236, 120)
out = np.dstack([col, alpha * 255]).astype(np.uint8)
yy, xx = np.nonzero(alpha > .02); bx = (xx.min(), yy.min(), xx.max() + 1, yy.max() + 1)
Image.fromarray(out).crop(bx).save(sys.argv[3]); print("glow box", bx)
chk = im.convert("RGBA"); chk.alpha_composite(Image.fromarray(out)); chk.convert("RGB").resize((540, 960)).save(sys.argv[3].replace(".png", "_check.jpg"))
