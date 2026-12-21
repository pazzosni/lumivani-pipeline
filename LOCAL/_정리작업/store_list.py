# 가게목록.csv: 가게별 (동네, 가게이름, 등급, 방문일 수, 사진 수, 근거) + 미확인 칸 목록
import csv, html, os, re, sys
from collections import OrderedDict
sys.argv = ["x"]; exec(open("organize.py", encoding="utf-8").read().split("page = open")[0])  # town(), photos, guess
page = open(r"H:\LUMIVANI\LOCAL\가게_확인표.html", encoding="utf-8").read()
shops, unk = OrderedDict(), []
for m in re.finditer(r'<input type="text"[^>]*>', page):
    a = {k: html.unescape(v) for k, v in re.findall(r'data-([a-z]+)="([^"]*)"', m.group(0))}
    ids = a["ids"].split(); g = guess.get(a["id"])
    SPLIT = {"40|2026-11-13 19:49": ("역전할머니맥주 별내별가람역점", ["1984", "1985", "1986", "1988", "1989"])}
    if a["id"] in SPLIT:  # 한 방문에 두 가게(사용자 입력)
        nm2, ids2 = SPLIT[a["id"]]; ids = [i for i in ids if i not in ids2]
        s2 = shops.setdefault(nm2, {"town": "별내", "grades": set(), "days": set(), "n": 0, "why": []})
        s2["grades"].add("사용자"); s2["days"].add("2026-11-13"); s2["n"] += len(ids2); s2["why"].append("사용자 입력 (만석회관 다음 2차)")
    days = {photos[i]["datetime"][:10] for i in ids}
    if not a.get("pre"):
        unk.append(["", "(미확인) 묶음 " + a["id"], "미확인", len(days), len(ids), g["why"] if g else ""]); continue
    grade = g["grade"] if g else "기존"
    why = g["why"] if g else "날짜로 미리 채운 가게(이전 작업)"
    t = town(a["cluster"], float(a["lat"]), float(a["lon"]))
    s = shops.setdefault(a["pre"], {"town": t, "grades": set(), "days": set(), "n": 0, "why": []})
    s["grades"].add(grade); s["days"] |= days; s["n"] += len(ids)
    if why not in s["why"]: s["why"].append(why)
rank = {"기존": 0, "사용자": 0, "A": 1, "B": 2}
out = [[s["town"], name, min(s["grades"], key=lambda x: rank[x]), len(s["days"]), s["n"], s["why"][0]] for name, s in shops.items()]
out.sort(key=lambda r: (r[0], r[1]))
with open("가게목록.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["동네", "가게이름", "등급", "방문일수", "사진수", "근거"]); w.writerows(out + unk)
from collections import Counter
print("가게", len(out), Counter(r[2] for r in out), "미확인칸", len(unk), "미확인사진", sum(r[4] for r in unk))
for r in sorted(out, key=lambda r: -r[4])[:12]: print(r[:5])
