# 가게 후보(여행 제외) 음식 Y/? 사진만 모아 크게(320px) 보는 확인용 시트. 읽기만 함.
import csv, os
from PIL import Image, ImageDraw, ImageFont, ImageOps
SRC = r"H:\LUMIVANI\LOCAL\사진_원본"; OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
TRAVEL = {str(n) for n in list(range(1, 12)) + list(range(48, 57))} | {"nogps"}
COLS, ROWS, CELL = 5, 6, 320
P = {p["id"]: p for p in csv.DictReader(open(os.path.join(OUT, "photos.csv"), encoding="utf-8-sig"))}
L = list(csv.DictReader(open(os.path.join(OUT, "labels.csv"), encoding="utf-8-sig")))
ids = [r["id"] for r in L if r["food"] in ("Y", "?") and r["cluster"] not in TRAVEL]
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 30)
rows = []
for s in range(0, len(ids), COLS * ROWS):
    chunk = ids[s:s + COLS * ROWS]
    sheet = Image.new("RGB", (COLS * CELL, ROWS * CELL), (40, 40, 40)); dr = ImageDraw.Draw(sheet)
    for k, i in enumerate(chunk):
        x0, y0 = (k % COLS) * CELL, (k // COLS) * CELL
        with Image.open(os.path.join(SRC, P[i]["file"])) as im:
            im.draft("RGB", (CELL * 2, CELL * 2)); im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((CELL - 4, CELL - 4)); sheet.paste(im, (x0 + (CELL - im.width) // 2, y0 + (CELL - im.height) // 2))
        l, t, r, b = dr.textbbox((0, 0), i, font=font)
        dr.rectangle([x0, y0, x0 + r - l + 10, y0 + b - t + 10], fill="white"); dr.text((x0 + 5 - l, y0 + 5 - t), i, font=font, fill="black")
    name = f"review_{s // (COLS * ROWS) + 1:03d}.jpg"
    sheet.save(os.path.join(OUT, "review", name), "JPEG", quality=75)
    rows.append({"sheet": name, "ids": " ".join(chunk)})
with open(os.path.join(OUT, "review", "review_sheets.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["sheet", "ids"]); w.writeheader(); w.writerows(rows)
print(len(ids), "photos", len(rows), "sheets")
