# w5 첫 프레임 의자 모양을 손으로 잰 조각(등받이·기둥·좌판·다리·가로대)으로 그려 노란 테두리 + 빛 번짐 → _build/glow_w5.png
# (색으로 자동 따기는 목도리·바닥·털까지 잡혀서 버림) 좌표는 _build/geo/w5_grid.png 에서 잼(1080x1920 기준)
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
W, H = 1080, 1920
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
d.rounded_rectangle((75, 1062, 502, 1182), radius=26, fill=255)                         # 등받이 윗판
d.polygon([(105, 1130), (152, 1130), (138, 1848), (93, 1848)], fill=255)                # 왼쪽 기둥(앞)
d.polygon([(420, 1130), (466, 1130), (468, 1852), (424, 1852)], fill=255)               # 오른쪽 기둥(앞)
d.rounded_rectangle((100, 1428, 506, 1522), radius=30, fill=255)                        # 좌판
d.polygon([(166, 1520), (212, 1520), (205, 1790), (166, 1790)], fill=255)               # 뒤 다리 왼쪽
d.polygon([(458, 1520), (500, 1520), (500, 1792), (466, 1792)], fill=255)               # 뒤 다리 오른쪽
d.rectangle((150, 1608, 470, 1650), fill=255)                                           # 가로대
m = np.asarray(m) > 127
ring = nd.binary_dilation(m, iterations=12) & ~nd.binary_dilation(m, iterations=3)
line = np.asarray(Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3))).astype(float) / 255
glow = np.asarray(Image.fromarray((nd.binary_dilation(m, iterations=10) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))).astype(float) / 255
ga = np.clip(glow * 1.15, 0, 1) * (1 - m * .8)
alpha = np.clip(np.maximum(ga, line), 0, 1)
col = np.zeros((H, W, 3)); col[:] = (255, 205, 30); col[line > .35] = (255, 240, 130)
out = np.dstack([col, alpha * 255]).astype(np.uint8)
yy, xx = np.nonzero(alpha > .02); bx = (int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1)
Image.fromarray(out).crop(bx).save(sys.argv[2]); print("glow box", bx, "center", ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2))
chk = Image.open(sys.argv[1]).convert("RGBA"); chk.alpha_composite(Image.fromarray(out)); chk.convert("RGB").resize((540, 960)).save(sys.argv[2].replace(".png", "_check.jpg"))
