# labels.csv 에 exclude(travel/home/delivery/?) 와 place, reason 열을 붙이고,
# 새로 판정한 사진(labels_parts/part_0054 이후)을 기존 묶음 번호를 바꾸지 않고 덧붙인다.
#  - 기존 묶음 80m 안이면 그 묶음, 아니면 새 묶음 번호(100부터), GPS 없으면 nogps
# 그 다음 cluster_v2.py 를 돌리면 clusters_v2.csv / store_candidates.csv 가 새로 만들어진다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\finalize.py
# 주의: cluster.py 를 다시 돌리면 묶음 번호가 새로 매겨지고 exclude 열이 사라진다. 쓰지 말 것.
import csv, glob, math, os, shutil

OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
TRAVEL_CL = {str(n) for n in list(range(1, 12)) + list(range(48, 57))}
TRIP_DATES = [("2024-07-11", "2024-07-31"), ("2026-02-17", "2026-02-22")]  # 캐나다·뉴욕, 통영·여수
RADIUS_M = 80
COLS = ["id", "food", "dish", "person", "note", "cluster", "exclude", "place", "reason"]

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

def dist_m(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))

def in_korea(lat, lon):
    return 33 <= lat <= 39 and 124 <= lon <= 132

photos = {p["id"]: p for p in read(os.path.join(OUT, "photos.csv"))}
lab_path = os.path.join(OUT, "labels.csv")
if not os.path.exists(os.path.join(OUT, "labels_v1.csv")):
    shutil.copy(lab_path, os.path.join(OUT, "labels_v1.csv"))
    shutil.copy(os.path.join(OUT, "clusters.csv"), os.path.join(OUT, "clusters_v1.csv"))
labels = {r["id"]: r for r in read(lab_path)}

# 새로 판정한 사진 덧붙이기 (이미 있으면 건너뜀)
new_ids = []
for f in sorted(glob.glob(os.path.join(OUT, "labels_parts", "part_*.csv"))):
    for r in read(f):
        if r["id"] not in labels:
            r.setdefault("cluster", "")
            labels[r["id"]] = r
            new_ids.append(r["id"])

# 집밥·배달 판정 결과
review = {}
for f in sorted(glob.glob(os.path.join(OUT, "review", "exclude_*.csv"))):
    for r in read(f):
        review[r["id"]] = r

def gps(i):
    p = photos[i]
    return (float(p["lat"]), float(p["lon"])) if p["lat"] != "" else None

# 새 음식 사진을 기존 묶음에 붙이기
clusters = read(os.path.join(OUT, "clusters.csv"))
members = {c["cluster"]: c["ids"].split() for c in clusters}
anchor = [(i, c["cluster"]) for c in clusters if c["cluster"] != "nogps" for i in c["ids"].split()]
next_no = max(int(c["cluster"]) for c in clusters if c["cluster"].isdigit()) + 1
next_no = max(next_no, 100)
for i in new_ids:
    r = labels[i]
    if r["food"] not in ("Y", "?"):
        continue
    g = gps(i)
    if g is None:
        r["cluster"] = "nogps"
    else:
        best = min(((dist_m(g, gps(a)), c) for a, c in anchor), default=(1e9, None))
        if best[0] <= RADIUS_M:
            r["cluster"] = best[1]
        else:
            r["cluster"] = str(next_no); next_no += 1
        anchor.append((i, r["cluster"]))
    members.setdefault(r["cluster"], []).append(i)

# 롯데리아 매장 = 32번 묶음의 하위묶음 a (25m). 같은 동네 다른 식당(32b 회전초밥 등)은 직장으로 보지 않는다
LOTTERIA = set()
if os.path.exists(os.path.join(OUT, "clusters_v2.csv")):
    for c in read(os.path.join(OUT, "clusters_v2.csv")):
        if c["cluster"] == "32" and c["sub"] == "a":
            LOTTERIA = set(c["ids"].split())

# 사용자 지시(2026-12-21): 국내 여행지 등 가게 이름을 알아낼 수 없는 묶음은 제외
# 카카오맵 50m 안 같은 종류 가게가 여럿이거나 시장·축제라 하나로 못 좁힌 곳
UNKNOWN = {
    "19": "축제 부스, 가게 없음", "35": "소래포구 시장 안", "81": "칼국수집 여러 곳",
    "94": "오이도 조개구이집 여러 곳", "101": "의정부역 술집 밀집", "102": "의정부역 음식점 밀집",
    "112": "해운대 국밥집 여러 곳",
}

# 가게 이름 추정(2026-12-21)에서 롯데리아로 확인된 사진 = 직장
WORK_IDS = set()
if os.path.exists(os.path.join(OUT, "가게_추정.csv")):
    for g in read(os.path.join(OUT, "가게_추정.csv")):
        if g["grade"] == "직장": WORK_IDS |= set(g["ids"].split())

# exclude 채우기
for i, r in labels.items():
    r.setdefault("exclude", ""); r.setdefault("place", ""); r.setdefault("reason", "")
    if r["food"] not in ("Y", "?"):
        r["exclude"] = ""; continue
    g, d = gps(i), photos[i]["datetime"][:10]
    trip = any(a <= d <= b for a, b in TRIP_DATES)
    if r["cluster"] in TRAVEL_CL or (g and not in_korea(*g)) or (g is None and trip):
        r["exclude"], r["reason"] = "travel", r.get("reason") or "여행"
    elif i in review:
        rv = review[i]
        r["exclude"], r["place"], r["reason"] = rv["exclude"], rv["place"], rv["reason"]
    elif r["exclude"] == "travel":
        r["exclude"] = ""  # 제외 여행은 해외·통영(여수)뿐. 국내 다른 여행지 식당은 가게 후보로 둔다
    # 새 사진은 part 파일의 exclude 값을 그대로 둔다
    # 사용자 확인(2026-12-21): 14번 묶음 = 집, 32번 묶음(롯데리아) = 직장, 편의점 = 직장
    if r["exclude"] != "travel":
        text = " ".join(r.get(k, "") for k in ("note", "place", "reason", "dish"))
        if i in LOTTERIA or i in WORK_IDS or "롯데리아" in text or "편의점" in text:
            r["exclude"], r["reason"] = "work", r.get("reason") or "직장"
        elif r["cluster"] == "14":
            r["exclude"], r["reason"] = "home", r.get("reason") or "집(14번)"
        elif r["cluster"] in UNKNOWN and r["exclude"] == "":
            r["exclude"], r["reason"] = "unknown", "가게 이름 확인 불가(" + UNKNOWN[r["cluster"]] + ")"

rows = sorted(labels.values(), key=lambda r: int(r["id"]))
write(lab_path, COLS, rows)

# clusters.csv 의 ids/사진 수를 새 사진까지 반영 (번호는 그대로)
known = {c["cluster"] for c in clusters}
for c in clusters:
    c["ids"] = " ".join(members[c["cluster"]]); c["photos"] = len(members[c["cluster"]])
for k, ids in members.items():
    if k not in known:
        clusters.append({"cluster": k, "lat": "", "lon": "", "photos": len(ids), "visits": "", "rep_ids": "",
                         "dishes": "", "ids": " ".join(ids)})
for c in clusters:  # 새 묶음 중심 좌표
    if c["lat"] == "" and c["cluster"] != "nogps":
        pts = [gps(i) for i in c["ids"].split()]
        c["lat"] = round(sum(p[0] for p in pts) / len(pts), 6); c["lon"] = round(sum(p[1] for p in pts) / len(pts), 6)
write(os.path.join(OUT, "clusters.csv"), ["cluster", "lat", "lon", "photos", "visits", "rep_ids", "dishes", "ids"], clusters)

food = [r for r in rows if r["food"] in ("Y", "?")]
cnt = lambda v: sum(1 for r in food if r["exclude"] == v)
print("labeled", len(rows), "new", len(new_ids))
print("food Y", sum(r["food"] == "Y" for r in rows), "N", sum(r["food"] == "N" for r in rows), "?", sum(r["food"] == "?" for r in rows))
print("person Y", sum(r["person"] == "Y" for r in rows))
print("exclude travel", cnt("travel"), "home", cnt("home"), "delivery", cnt("delivery"), "work", cnt("work"), "?", cnt("?"), "keep", cnt(""))
print("new clusters", sorted({r["cluster"] for r in rows if r["id"] in new_ids and r["cluster"]}))
