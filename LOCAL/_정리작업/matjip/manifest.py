# 별내 A 가게 + 기존 4곳: 방문별 사진 목록(옮긴 뒤 경로)
import csv, os, collections, json
O = r"H:\LUMIVANI\LOCAL\_정리작업"
log = {r[3]: r[1] for r in csv.reader(open(os.path.join(O, "moved_log.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[2] == "가게정리"}
photos = {p["id"]: p for p in csv.DictReader(open(os.path.join(O, "photos.csv"), encoding="utf-8-sig"))}
guess = {g["row_id"]: g for g in csv.DictReader(open(os.path.join(O, "가게_추정.csv"), encoding="utf-8-sig"))}
L = [r for r in csv.DictReader(open(os.path.join(O, "가게목록.csv"), encoding="utf-8-sig")) if r["동네"] == "별내" and r["등급"] in ("A", "기존")]
names = {r["가게이름"]: r["등급"] for r in L}
shops = collections.OrderedDict((r["가게이름"], {}) for r in sorted(L, key=lambda r: -int(r["사진수"])))
for i, new in log.items():
    if not os.path.exists(new): continue
    shopdir = os.path.basename(os.path.dirname(os.path.dirname(new)))
    if not shopdir.startswith("별내_"): continue
    nm = [n for n in names if n.split(" (")[0].replace("/", "·") == shopdir[3:]]
    if not nm: continue
    g = next((g for g in guess.values() if i in g["ids"].split()), None)
    grade = g["grade"] if g else "기존"
    if names[nm[0]] == "A" and grade != "A": continue
    day = photos[i]["datetime"][:10]
    shops[nm[0]].setdefault(day, []).append({"id": i, "path": new, "time": photos[i]["datetime"][11:16]})
out = {k: v for k, v in shops.items() if v}
json.dump(out, open(os.path.join(O, "matjip", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, {d: len(p) for d, p in sorted(v.items())})
print(len(out), sum(len(p) for v in out.values() for p in v.values()))
