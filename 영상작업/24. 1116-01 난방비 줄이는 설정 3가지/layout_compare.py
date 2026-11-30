# 배치 비교 그림: 지금 배치(1113-01) vs 고친 배치(제목을 아래로) — 폰에서 잘리는 범위 표시
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
src = Image.open(os.path.expanduser("~/lay/1113-01_final.png")).convert("RGB")
W, H = src.size
# 고친 배치: 제목 +174 / 그림 영역 위 68픽셀 덜 보임 / 그 아래 전부 +62
new = Image.new("RGB", (W, H), (0, 0, 0))
new.paste(src.crop((0, 60, W, 226)), (0, 234))            # 제목 두 줄: 71~215 → 245~389
new.paste(src.crop((0, 280, W, 1438)).resize((W, 1090), Image.LANCZOS), (0, 410))   # 그림 영역 1158→1090(미리보기라 살짝 눌러서 표시, 실제는 위아래를 조금 덜 보여 줌)
new.paste(src.crop((0, 1438, W, 1858)), (0, 1500))        # 자막·로고: +62
def guide(im, label):
    im = im.convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, 150), fill=(255, 40, 40, 110)); d.rectangle((0, H - 150, W, H), fill=(255, 40, 40, 110))   # 유튜브 검색 화면에서 잘림
    d.rectangle((0, 100, W, 230), fill=(60, 140, 255, 90))                                                            # 인스타 계정 이름이 덮는 띠
    d.line((0, 100, W, 100), fill=(60, 140, 255, 255), width=4); d.line((0, H - 100, W, H - 100), fill=(60, 140, 255, 255), width=4)
    im.alpha_composite(ov); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 34)
    d.text((16, 8), "YT CUT 150px", font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(160, 0, 0))
    d.text((16, 108), "IG CUT 100px + NAME BAR", font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 60, 160))
    d.text((W - 16 - f.getlength(label), H - 60), label, font=f, fill=(255, 221, 51), stroke_width=5, stroke_fill=(0, 0, 0))
    return im.convert("RGB")
a, b = guide(src, "NOW"), guide(new, "NEW")
out = Image.new("RGB", (W * 2 + 40, H), (40, 40, 40)); out.paste(a, (0, 0)); out.paste(b, (W + 40, 0))
out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(os.path.join(HERE, "_layout_compare.jpg"), quality=90)
new.save(os.path.join(HERE, "_layout_new_plain.jpg"), quality=92)
print("ok")
