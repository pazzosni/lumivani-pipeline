# 가게_확인표.html 의 칸(가게 이름 있는 칸 / 미확인 칸)대로 사진_원본 사진을 폴더로 옮긴다.
#   이름 있음: 사진_원본\가게\[동네]_[가게]\[YYYY-MM-DD]\[음식]_[원래파일명]
#   미확인  : 사진_원본\가게_미확인\[묶음]\[YYYY-MM-DD]\[원래파일명]
# 이동만 한다(삭제·덮어쓰기 없음, 같은 이름이면 _1). moved_log.csv 에 reason=가게정리 로 남긴다.
# 미리보기가 기본, --go 를 붙이면 실제로 옮긴다. 되돌리기: undo_moves.py
import csv, glob, html, os, re, shutil, sys
from datetime import datetime
SRC = r"H:\LUMIVANI\LOCAL\사진_원본"
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
GO = "--go" in sys.argv
photos = {p["id"]: p for p in csv.DictReader(open(os.path.join(OUT, "photos.csv"), encoding="utf-8-sig"))}
labels = {p["id"]: p for p in csv.DictReader(open(os.path.join(OUT, "labels.csv"), encoding="utf-8-sig"))}
food = {}
for f in glob.glob(os.path.join(OUT, "identify", "clues", "out_?.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8-sig")): food[r["photo_id"]] = r["food"]
guess = {g["row_id"]: g for g in csv.DictReader(open(os.path.join(OUT, "가게_추정.csv"), encoding="utf-8-sig"))}

def town(card, lat, lon):
    fixed = {"116": "부산", "107": "포천", "93": "안산", "38": "안산", "37": "시흥", "95": "가평", "100": "연천", "44": "중구", "24": "광진"}
    if card in fixed: return fixed[card]
    if card.startswith("32"): return "의정부"
    if 37.70 <= lat and 127.09 <= lon <= 127.13: return "별내면"
    if 37.635 <= lat <= 37.70 and 127.095 <= lon <= 127.145: return "별내"
    if 37.52 <= lat <= 37.56 and 127.11 <= lon <= 127.16: return "천호"
    if 37.60 <= lat <= 37.67 and 127.05 <= lon <= 127.09: return "노원"
    if 37.49 <= lat <= 37.52 and 127.02 <= lon <= 127.07: return "강남"
    if 37.47 <= lat < 37.50 and 127.00 <= lon <= 127.02: return "서초"
    return "기타"

def clean(s, n=20):
    s = re.sub(r'[\\/:*?"<>|]', "·", s).strip().strip(".")
    return s[:n].strip()

def dish(i):
    f = re.split(r"[(,;]", food.get(i, ""))[0].strip()
    if f and len(f) <= 14: return clean(f, 14)
    d = labels.get(i, {}).get("dish", "")
    return clean(d, 14) if d and d not in ("음식",) else "음식"

page = open(r"H:\LUMIVANI\LOCAL\가게_확인표.html", encoding="utf-8").read()
plan = []
for m in re.finditer(r'<input type="text"[^>]*>', page):
    a = {k: html.unescape(v) for k, v in re.findall(r'data-([a-z]+)="([^"]*)"', m.group(0))}
    rid, card, name = a["id"], a["cluster"], a.get("pre", "")
    g = guess.get(rid)
    for i in a["ids"].split():
        p = photos[i]; src = os.path.join(SRC, p["file"])
        if not os.path.exists(src): continue
        day = p["datetime"][:10]
        if name:
            shop = clean(name.split(" (")[0], 30)
            lat = float(p["lat"] or a["lat"]); lon = float(p["lon"] or a["lon"])
            folder = os.path.join(SRC, "가게", f"{town(card, lat, lon)}_{shop}", day)
            base = f"{dish(i)}_{os.path.basename(p['file'])}"
        else:
            folder = os.path.join(SRC, "가게_미확인", card, day)
            base = os.path.basename(p["file"])
        plan.append((src, folder, base, i, rid))
print("옮길 사진", len(plan), "| 가게", sum("\\가게\\" in f for _, f, *_ in plan), "| 미확인", sum("가게_미확인" in f for _, f, *_ in plan))
shops = sorted({os.path.basename(os.path.dirname(f)) for _, f, *_ in plan if "\\가게\\" in f})
print("가게 폴더", len(shops)); print(" / ".join(shops))
if GO:
    log = os.path.join(OUT, "moved_log.csv"); new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new: w.writerow(["original", "new", "reason", "id", "moved_at"])
        for src, folder, base, i, rid in plan:
            os.makedirs(folder, exist_ok=True)
            dst = os.path.join(folder, base); stem, ext = os.path.splitext(dst); k = 1
            while os.path.exists(dst): dst = f"{stem}_{k}{ext}"; k += 1
            shutil.move(src, dst)
            w.writerow([src, dst, "가게정리", i, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    print("옮김", len(plan))
