# 사용자가 내보낸 가게이름.csv(2026-12-21)를 반영: 바뀐/새로 채운 칸의 사진을 새 가게 폴더로 옮김(이동만, 덮어쓰기 없음, moved_log 기록)
import csv, os, shutil, sys
from datetime import datetime
O = r"H:\LUMIVANI\LOCAL\_정리작업"; SRC = r"H:\LUMIVANI\LOCAL\사진_원본"
GO = "--go" in sys.argv
P = {p["id"]: p for p in csv.DictReader(open(os.path.join(O, "photos.csv"), encoding="utf-8-sig"))}
cur = {}
for r in csv.reader(open(os.path.join(O, "moved_log.csv"), encoding="utf-8-sig")):
    if len(r) > 3: cur[r[3]] = r[1]          # 마지막 이동 위치
# row_id → (동네_가게, [사진 id] or None=전체, 사용자 원문)
CH = [
 ("30a|2026-06-20 20:05", "천호_금별맥주 천호로데오점", None, "금별맥주 천호점으로 추정"),
 ("40|2025-11-08 18:13", "별내_만석회관", None, "만석회관 별내점"),
 ("40|2026-10-25 18:23", "별내_만석회관", None, "만석회관 별내점"),
 ("40|2026-11-13 19:49", "별내_만석회관", ["1976","1977","1978","1979","1982","1983"], "만석회관 별내별가람역점, 역전할머니맥주 별내별가람역점"),
 ("40|2026-11-13 19:49", "별내_역전할머니맥주 별내별가람역점", ["1984","1985","1986","1988","1989"], "만석회관 별내별가람역점, 역전할머니맥주 별내별가람역점"),
 ("30b|2026-09-23 17:42", "천호_도리상회 천호본점", None, "도리상회 천호점"),
 ("16|2025-05-16 19:59", "노원_연어시장 석계본점", None, "연어시장 석계본점"),
 ("16|2026-10-17 18:28", "노원_연어시장 석계본점", None, "연어시장 석계본점"),
]
G = {g["row_id"]: g for g in csv.DictReader(open(os.path.join(O, "가게_추정.csv"), encoding="utf-8-sig"))}
plan = []
for rid, shop, ids, raw in CH:
    for i in (ids or G[rid]["ids"].split()):
        src = cur.get(i)
        if not src or not os.path.exists(src): print("없음", rid, i, src); continue
        day = P[i]["datetime"][:10]
        dst_dir = os.path.join(SRC, "가게", shop, day)
        if os.path.dirname(src) == dst_dir: continue
        plan.append((src, dst_dir, i, rid))
print("옮길 사진", len(plan))
for s, d, i, rid in plan: print(" ", rid, i, os.path.relpath(s, SRC), "->", os.path.relpath(d, SRC))
if GO:
    with open(os.path.join(O, "moved_log.csv"), "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        for src, d, i, rid in plan:
            os.makedirs(d, exist_ok=True)
            dst = os.path.join(d, os.path.basename(src)); stem, ext = os.path.splitext(dst); k = 1
            while os.path.exists(dst): dst = f"{stem}_{k}{ext}"; k += 1
            shutil.move(src, dst)
            w.writerow([src, dst, "사용자이름반영", i, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    # 비게 된 폴더만 정리(안에 아무것도 없을 때만)
    gone = []
    for src, *_ in plan:
        for dd in (os.path.dirname(src), os.path.dirname(os.path.dirname(src))):
            if os.path.isdir(dd) and not os.listdir(dd): os.rmdir(dd); gone.append(dd)
    print("옮김", len(plan), "빈 폴더 정리", gone)
