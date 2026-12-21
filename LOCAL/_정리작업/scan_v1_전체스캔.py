# 사진_원본을 읽기만 해서 photos.csv / videos.csv / sheets/*.jpg / sheets.csv 를 만든다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\scan.py
import csv, os, re, sys
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF = True
except ImportError:
    HEIF = False

SRC = r"H:\LUMIVANI\LOCAL\사진_원본"
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
IMG_EXT = {".jpg", ".jpeg", ".png"} | ({".heic", ".heif"} if HEIF else set())
VID_EXT = {".mp4", ".mov", ".m4v", ".avi", ".3gp", ".mkv", ".webm"}
COLS, ROWS, CELL = 6, 8, 240
PER = COLS * ROWS

def norm_dt(s):
    s = str(s).strip().replace("\x00", "")
    for fmt in ("%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y:%m:%d %H:%M"):
        try:
            return datetime.strptime(s[:19] if len(s) >= 19 else s, fmt).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            pass
    return ""

def name_dt(name):
    m = re.search(r"(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})[ _-]?(\d{2})?[-_.]?(\d{2})?[-_.]?(\d{2})?", name)
    if not m:
        return ""
    y, mo, d, h, mi, se = (int(x) if x else 0 for x in m.groups())
    try:
        return datetime(y, mo, d, h, mi, se).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return ""

def to_deg(v, ref):
    try:
        d, m, s = (float(x) for x in v)
        val = d + m / 60 + s / 3600
        if ref in ("S", "W"):
            val = -val
        return round(val, 6)
    except Exception:
        return ""

def meta(path):
    with Image.open(path) as im:
        w, h = im.size
        ex = im.getexif()
        sub = ex.get_ifd(0x8769)
        dt = norm_dt(sub.get(0x9003, "")) or norm_dt(ex.get(0x0132, ""))
        lat = lon = ""
        gps = ex.get_ifd(0x8825)
        if gps and 2 in gps and 4 in gps:
            lat = to_deg(gps[2], gps.get(1, "N"))
            lon = to_deg(gps[4], gps.get(3, "E"))
            if lat == 0 and lon == 0:
                lat = lon = ""
        if ex.get(0x0112) in (5, 6, 7, 8):
            w, h = h, w
    return dt, lat, lon, w, h

def main():
    files = []
    for root, _, names in os.walk(SRC):
        for n in names:
            files.append(os.path.relpath(os.path.join(root, n), SRC))
    files.sort()

    photos, videos, errors = [], [], []
    for rel in files:
        ext = os.path.splitext(rel)[1].lower()
        full = os.path.join(SRC, rel)
        if ext in IMG_EXT:
            try:
                dt, lat, lon, w, h = meta(full)
            except Exception as e:
                errors.append((rel, str(e)))
                continue
            if not dt:
                dt = name_dt(os.path.basename(rel))
            photos.append({"file": rel, "datetime": dt, "lat": lat, "lon": lon, "w": w, "h": h})
        elif ext in VID_EXT:
            mt = datetime.fromtimestamp(os.path.getmtime(full)).strftime("%Y-%m-%d %H:%M:%S")
            videos.append({"file": rel, "mtime": mt})

    # 촬영시각 순 (시각 없는 사진은 맨 뒤), 같으면 파일명 순
    photos.sort(key=lambda p: (p["datetime"] == "", p["datetime"], p["file"]))
    for i, p in enumerate(photos, 1):
        p["id"] = i

    with open(os.path.join(OUT, "photos.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=["id", "file", "datetime", "lat", "lon", "w", "h"])
        wr.writeheader(); wr.writerows(photos)
    with open(os.path.join(OUT, "videos.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=["file", "mtime"])
        wr.writeheader(); wr.writerows(videos)

    sheets_dir = os.path.join(OUT, "sheets")
    os.makedirs(sheets_dir, exist_ok=True)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 32)  # 숫자 높이 약 28px
    sheet_rows = []
    for s in range(0, len(photos), PER):
        chunk = photos[s:s + PER]
        sheet = Image.new("RGB", (COLS * CELL, ROWS * CELL), (40, 40, 40))
        dr = ImageDraw.Draw(sheet)
        for k, p in enumerate(chunk):
            x0, y0 = (k % COLS) * CELL, (k // COLS) * CELL
            try:
                with Image.open(os.path.join(SRC, p["file"])) as im:
                    im.draft("RGB", (CELL * 2, CELL * 2))
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((CELL, CELL), Image.LANCZOS)
                    sheet.paste(im, (x0 + (CELL - im.width) // 2, y0 + (CELL - im.height) // 2))
            except Exception as e:
                errors.append((p["file"], "thumb: " + str(e)))
            label = str(p["id"])
            l, t, r, b = dr.textbbox((0, 0), label, font=font)
            dr.rectangle([x0, y0, x0 + (r - l) + 10, y0 + (b - t) + 10], fill="white")
            dr.text((x0 + 5 - l, y0 + 5 - t), label, font=font, fill="black")
        n = s // PER + 1
        name = f"sheet_{n:04d}.jpg"
        sheet.save(os.path.join(sheets_dir, name), "JPEG", quality=70)
        sheet_rows.append({"sheet": name, "first_id": chunk[0]["id"], "last_id": chunk[-1]["id"]})
        print(f"{name} {chunk[0]['id']}-{chunk[-1]['id']}", flush=True)
    with open(os.path.join(OUT, "sheets.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=["sheet", "first_id", "last_id"])
        wr.writeheader(); wr.writerows(sheet_rows)

    dated = [p["datetime"] for p in photos if p["datetime"]]
    print("images", len(photos))
    print("gps", sum(1 for p in photos if p["lat"] != ""))
    print("no_datetime", len(photos) - len(dated))
    print("videos", len(videos))
    print("sheets", len(sheet_rows))
    print("earliest", min(dated) if dated else "-", "latest", max(dated) if dated else "-")
    print("heic_support", HEIF)
    print("errors", len(errors))
    for e in errors[:20]:
        print("  ", e)

if __name__ == "__main__":
    main()
