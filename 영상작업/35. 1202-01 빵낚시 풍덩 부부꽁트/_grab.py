# 사용: python3 _grab.py s2  → 다운로드 폴더 최신 PNG(.tmp 포함)를 1202-01_s2.jpg 로, 반짝이 지운 판을 Seedance_올릴그림/첫장면_1202-01_s2.jpg 로
import sys, os, glob, numpy as np, cv2
sys.path.insert(0, '..'); import wm_clean
from PIL import Image
name = sys.argv[1]; dl = os.path.expanduser('~/mnt/Downloads')
fs = sorted(glob.glob(dl + '/*'), key=os.path.getmtime, reverse=True)
src = None
for f in fs[:6]:
    with open(f, 'rb') as fh:
        if fh.read(8) == b'\x89PNG\r\n\x1a\n': src = f; break
im = Image.open(src).convert('RGB'); a = np.asarray(im).copy(); h, w = a.shape[:2]
g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32); d = g - cv2.GaussianBlur(g, (0, 0), 20)
s = w / 1536.0; cx, cy, r = w - 255.5 * s, h - 255.5 * s, 52 * s; sc = 1.0  # 2K 다운로드본 반짝이 고정 위치(k1에서 실측)
im.save(f'1202-01_{name}.jpg', quality=95)
if sc > 0.45:
    st = wm_clean._star(h, w, cx, cy, r + 3); m = cv2.dilate(st, np.ones((9, 9), np.uint8)) * 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
c = Image.fromarray(a); c.save(f'Seedance_올릴그림/첫장면_1202-01_{name}.jpg', quality=95)
box = (int(cx - 90), int(cy - 90), int(cx + 90), int(cy + 90))
chk = Image.new('RGB', (360, 180)); chk.paste(im.crop(box), (0, 0)); chk.paste(c.crop(box), (180, 0)); chk.save(f'preview/wm_{name}.jpg')
c.resize((w // 4, h // 4)).save(f'preview/small_{name}.jpg', quality=88)
print('src', os.path.basename(src), (w, h), 'star', round(cx), round(cy), r, round(sc, 2))
