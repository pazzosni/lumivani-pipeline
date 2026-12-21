# 칸마다: 사진 단서 + 카카오맵 주변 후보(칸 사진 중심에서 거리) 를 한 줄씩 -> brief.txt
import csv, re, math, glob, sys
sys.path.insert(0, ".")
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
rows = list(csv.DictReader(open(OUT + r"\worklist.csv", encoding="utf-8-sig")))
cands = {r["cluster"]+r["sub"]: r for r in csv.DictReader(open(OUT + r"\store_candidates.csv", encoding="utf-8-sig"))}
exec(open("plan_search.py", encoding="utf-8").read().split("def wc")[0].split("import csv, urllib.parse, json")[1])  # MAP, kws()
clue = {}
for f in glob.glob("clues/out_*_rows.csv"):
    for r in csv.DictReader(open(f, encoding="utf-8-sig")): clue[r["row_id"]] = r
places = {}  # card -> {name: (dx,dy,cat,addr,set(kw))}
for line in open("kakao_raw.txt", encoding="utf-8"):
    m = re.match(r"(\S+) (\S+) n\d*: ?(.*)", line.strip())
    if not m: continue
    card, kw, body = m.groups()
    for it in body.split(" ; "):
        mm = re.match(r"(-?\d+),(-?\d+) (.+?) / (.*)", it.strip())
        if not mm: continue
        dx, dy, nc, addr = mm.groups()
        name, cat = nc.rsplit(" ", 1) if " " in nc else (nc, "")
        p = places.setdefault(card, {}).setdefault(name, [int(dx), int(dy), cat, addr, set()])
        p[4].add(kw)
out = []
for r in rows:
    if r["pre"] and not r["guess"]: continue
    c = cands[r["cluster"]]; lat0, lon0 = float(c["lat"]), float(c["lon"])
    ox = (float(r["lon"]) - lon0) * 111320 * math.cos(math.radians(lat0)); oy = (float(r["lat"]) - lat0) * 110950
    near = []
    for name, (dx, dy, cat, addr, ks) in places.get(r["cluster"], {}).items():
        d = math.hypot(dx - ox, dy - oy)
        if d <= 65: near.append((round(d), name, cat, addr))
    near.sort()
    cl = clue.get(r["id"], {})
    out.append(f"## {r['id']} n{r['n']} kw={' '.join(kws(r['place'], r['dishes']))} pre={r['pre']}\n  food: {cl.get('food_summary','')}\n  clue: {cl.get('best_clue','')}  same:{cl.get('same_as','')}\n  near: " + " ; ".join(f"{d}m {n}({ct}) {a}" for d, n, ct, a in near[:9]))
open("brief.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(out))
