# 사진_원본을 읽기만 해서 photos.csv / videos.csv / sheets/*.jpg / sheets.csv 를 만든다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\scan.py
import csv, os, re, shutil, sys, time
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

# ---- 이어서 스캔 ----
# photos.csv 에 이미 있는 파일은 건너뛰고, 새 파일 중 60초 동안 크기가 안 변한 것만
# 마지막 id 다음 번호로 덧붙인다. 시트도 마지막 시트 다음 번호부터 새로 만든다.
# 기존 id·시트는 절대 다시 매기지 않는다.
STABLE_SEC = 60
PHOTO_COLS = ["id", "file", "datetime", "lat", "lon", "w", "h"]

def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def append_csv(path, cols, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        if new:
            wr.writeheader()
        wr.writerows(rows)

def list_files():
    files = []
    for root, dirs, names in os.walk(SRC):
        dirs[:] = [d for d in dirs if not d.startswith("_") and not d.startswith("가게")]  # _확인필요, 가게(정리된 사진) 등은 건너뜀
        for n in names:
            files.append(os.path.relpath(os.path.join(root, n), SRC))
    return sorted(files)

def stable_only(cands):
    """60초 간격으로 크기를 두 번 재서 같은(0보다 큰) 파일만 돌려준다."""
    if not cands:
        return [], []
    size = lambda r: os.path.getsize(os.path.join(SRC, r)) if os.path.exists(os.path.join(SRC, r)) else -1
    before = {r: size(r) for r in cands}
    print(f"새 파일 {len(cands)}개, {STABLE_SEC}초 동안 크기 변화 확인 중...", flush=True)
    time.sleep(STABLE_SEC)
    ok = [r for r in cands if before[r] > 0 and size(r) == before[r]]
    return ok, [r for r in cands if r not in ok]

def make_sheets(photos, start_no, errors):
    sheets_dir = os.path.join(OUT, "sheets")
    os.makedirs(sheets_dir, exist_ok=True)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 32)  # 숫자 높이 약 28px
    rows = []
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
        name = f"sheet_{start_no + s // PER:04d}.jpg"
        sheet.save(os.path.join(sheets_dir, name), "JPEG", quality=70)
        rows.append({"sheet": name, "first_id": chunk[0]["id"], "last_id": chunk[-1]["id"]})
        print(f"{name} {chunk[0]['id']}-{chunk[-1]['id']}", flush=True)
    return rows

MOVE_VIDEOS = True  # 복사 끝남(2026-12-21 사용자 확인). 영상은 스캔 때마다 delete로
DELETE_DIR = r"H:\LUMIVANI\LOCAL\delete"  # 사진_원본 밖이라 스캔 대상이 아님

def move_video(rel):
    """동영상을 delete 폴더로 옮긴다(지우지 않음). 같은 이름이 있으면 _1, _2 ..."""
    os.makedirs(DELETE_DIR, exist_ok=True)
    stem, ext = os.path.splitext(os.path.basename(rel))
    dst = os.path.join(DELETE_DIR, stem + ext)
    n = 1
    while os.path.exists(dst):
        dst = os.path.join(DELETE_DIR, f"{stem}_{n}{ext}")
        n += 1
    shutil.move(os.path.join(SRC, rel), dst)
    return {"original": os.path.join(SRC, rel), "new": dst,
            "moved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

def main():
    photos_csv = os.path.join(OUT, "photos.csv")
    videos_csv = os.path.join(OUT, "videos.csv")
    sheets_csv = os.path.join(OUT, "sheets.csv")
    old = read_csv(photos_csv)
    old_vids = read_csv(videos_csv)
    old_sheets = read_csv(sheets_csv)
    known = {p["file"] for p in old} | {v["file"] for v in old_vids}
    last_id = max((int(p["id"]) for p in old), default=0)
    next_sheet = max((int(s["sheet"][6:10]) for s in old_sheets), default=0) + 1

    # 새 사진 + 사진_원본에 남아 있는 모든 동영상(동영상은 기록 여부와 상관없이 delete로 옮김)
    cands = [r for r in list_files()
             if (r not in known and os.path.splitext(r)[1].lower() in IMG_EXT)
             or os.path.splitext(r)[1].lower() in VID_EXT]
    ready, waiting = stable_only(cands)

    photos, videos, errors, moved = [], [], [], []
    for rel in ready:
        ext = os.path.splitext(rel)[1].lower()
        full = os.path.join(SRC, rel)
        if ext in IMG_EXT:
            try:
                dt, lat, lon, w, h = meta(full)
            except Exception as e:
                errors.append((rel, str(e)))  # 다음 실행 때 다시 시도
                continue
            if not dt:
                dt = name_dt(os.path.basename(rel))
            photos.append({"file": rel, "datetime": dt, "lat": lat, "lon": lon, "w": w, "h": h})
        else:
            if rel not in known:
                mt = datetime.fromtimestamp(os.path.getmtime(full)).strftime("%Y-%m-%d %H:%M:%S")
                videos.append({"file": rel, "mtime": mt})
            if not MOVE_VIDEOS:
                continue
            try:
                moved.append(move_video(rel))
            except Exception as e:
                errors.append((rel, "move: " + str(e)))

    # 이번에 새로 붙는 사진끼리만 촬영시각 순으로 번호를 이어 붙인다
    photos.sort(key=lambda p: (p["datetime"] == "", p["datetime"], p["file"]))
    for i, p in enumerate(photos, last_id + 1):
        p["id"] = i

    if photos:
        append_csv(photos_csv, PHOTO_COLS, photos)
        append_csv(sheets_csv, ["sheet", "first_id", "last_id"], make_sheets(photos, next_sheet, errors))
    if videos:
        append_csv(videos_csv, ["file", "mtime"], videos)
    if moved:
        append_csv(os.path.join(OUT, "moved_videos.csv"), ["original", "new", "moved_at"], moved)

    print("added_images", len(photos), f"(id {last_id + 1}-{last_id + len(photos)})" if photos else "")
    print("added_gps", sum(1 for p in photos if p["lat"] != ""))
    print("added_videos", len(videos))
    print("moved_videos", len(moved))
    print("still_copying", len(waiting))
    print("total_images", last_id + len(photos))
    print("errors", len(errors))
    for e in errors[:20]:
        print("  ", e)

if __name__ == "__main__":
    main()
