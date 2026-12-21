# 가게_확인표.html 의 칸마다 좌표·음식·가게종류를 뽑아 worklist.csv 로 (가게 이름 추정 작업용)
import csv, re, html, os
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
s = open(r"H:\LUMIVANI\LOCAL\가게_확인표.html", encoding="utf-8").read()
labels = {r["id"]: r for r in csv.DictReader(open(os.path.join(OUT, "labels.csv"), encoding="utf-8-sig"))}
photos = {r["id"]: r for r in csv.DictReader(open(os.path.join(OUT, "photos.csv"), encoding="utf-8-sig"))}
rows = []
for m in re.finditer(r'<input type="text"[^>]*>', s):
    a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', m.group(0)))
    a = {k: html.unescape(v) for k, v in a.items()}
    ids = a["ids"].split()
    dishes, places = [], []
    for i in ids:
        for v, lst in ((labels[i]["dish"], dishes), (labels[i].get("place", ""), places)):
            if v and v not in lst: lst.append(v)
    days = sorted({photos[i]["datetime"][:10] for i in ids})
    # 사진별 좌표 중심(칸의 사진만)
    pts = [(float(photos[i]["lat"]), float(photos[i]["lon"])) for i in ids if photos[i]["lat"]]
    lat = sum(p[0] for p in pts) / len(pts) if pts else a["lat"]; lon = sum(p[1] for p in pts) / len(pts) if pts else a["lon"]
    rows.append({"id": a["id"], "cluster": a["cluster"], "visit": a["visit"], "pre": a.get("pre", ""), "guess": a.get("guess", ""),
                 "lat": round(float(lat), 6), "lon": round(float(lon), 6), "n": len(ids), "days": " ".join(days),
                 "place": ", ".join(places[:3]), "dishes": ", ".join(dishes[:6]), "ids": " ".join(ids)})
with open(os.path.join(OUT, "worklist.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
todo = [r for r in rows if not r["pre"]]
print(len(rows), "todo", len(todo))
for r in todo: print(r["id"], r["lat"], r["lon"], r["n"], "|", r["place"], "|", r["dishes"], "|", r["days"][:40])
