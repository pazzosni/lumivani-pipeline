# clusters.csv 의 큰 묶음(12, 14, 18, 30, 32)을 반경 25m로 다시 나누고 (clusters_v2.csv),
# 음식 Y 사진이 있는 모든 묶음의 가게 후보 목록을 만든다 (store_candidates.csv).
# 여행 묶음(1~11, 48~56)과 labels.csv 의 exclude 가 있는 사진은 후보에서 뺀다. 사진 이동·삭제는 하지 않는다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\cluster_v2.py
import csv, math, os, string
from datetime import datetime, timedelta

OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
SPLIT = ["12", "14", "18", "30", "32"]
TRAVEL = {str(n) for n in list(range(1, 12)) + list(range(48, 57))}
RADIUS_M = 25
VISIT_GAP = timedelta(minutes=90)

def read(name):
    with open(os.path.join(OUT, name), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write(name, cols, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(rows)

photos = {int(p["id"]): p for p in read("photos.csv")}
labels = {int(r["id"]): r for r in read("labels.csv")}
pt = lambda i: (float(photos[i]["lat"]), float(photos[i]["lon"]))
dt = lambda i: datetime.strptime(photos[i]["datetime"], "%Y-%m-%d %H:%M:%S")

def dist_m(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))

def link(ids, radius):
    parent = {i: i for i in ids}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    order = sorted(ids, key=lambda i: pt(i)[0])
    for k, a in enumerate(order):
        for b in order[k + 1:]:
            if pt(b)[0] - pt(a)[0] > radius / 111000:
                break
            if dist_m(pt(a), pt(b)) <= radius:
                parent[find(a)] = find(b)
    groups = {}
    for i in ids:
        groups.setdefault(find(i), []).append(i)
    return sorted(groups.values(), key=lambda g: (-len(g), min(g)))

def visits(g):
    out, prev = [], None
    for i in sorted(g, key=dt):
        t = dt(i)
        if prev is None or t - prev > VISIT_GAP or t.date() != prev.date():
            out.append(t.strftime("%Y-%m-%d %H:%M"))
        prev = t
    return out

def summary(g):
    g = sorted(g, key=dt)
    food_y = [i for i in g if labels[i]["food"] == "Y"]
    pool = [i for i in food_y if labels[i]["person"] == "N"] or food_y
    reps = sorted({pool[0], pool[len(pool) // 2], pool[-1]}, key=pool.index) if pool else []
    dishes = []
    for i in food_y:
        d = labels[i]["dish"]
        if d and d != "음식" and d not in dishes:
            dishes.append(d)
    return {
        "lat": round(sum(pt(i)[0] for i in g) / len(g), 6),
        "lon": round(sum(pt(i)[1] for i in g) / len(g), 6),
        "photos": len(g), "food_y": len(food_y),
        "visits": " | ".join(visits(g)), "n_visits": len(visits(g)),
        "rep_ids": " ".join(map(str, reps)), "dishes": ", ".join(dishes[:6]),
        "ids": " ".join(map(str, g)),
    }

def sub_name(k):
    s = ""
    k += 1
    while k:
        k, r = divmod(k - 1, 26)
        s = string.ascii_lowercase[r] + s
    return s

# 이전 clusters_v2.csv 의 하위묶음 글자를 유지한다 (확인표 입력 키가 바뀌지 않게)
prev = {}
if os.path.exists(os.path.join(OUT, "clusters_v2.csv")):
    for r in read("clusters_v2.csv"):
        prev.setdefault(r["cluster"], {})[r["sub"]] = set(r["ids"].split())

def stable_names(cluster, groups):
    old = dict(prev.get(cluster, {}))
    names, used = {}, set()
    for k, g in sorted(enumerate(groups), key=lambda kg: -len(kg[1])):
        best = max(((len(set(map(str, g)) & ids), sub) for sub, ids in old.items() if sub not in used), default=(0, None))
        if best[0] > 0:
            names[k] = best[1]; used.add(best[1])
    n = 0
    for k in range(len(groups)):
        if k not in names:
            while sub_name(n) in used or sub_name(n) in old:
                n += 1
            names[k] = sub_name(n); used.add(names[k])
    return [(names[k], g) for k, g in enumerate(groups)]

def assign_stable(cluster, ids):
    """이전 하위묶음은 그대로 두고, 새 사진만 25m 안의 가장 가까운 기존 하위묶음에 붙인다.
    어디에도 안 붙는 새 사진끼리는 새 하위묶음(다음 글자)으로 만든다."""
    old = prev.get(cluster)
    if not old:
        return [(sub_name(k), g) for k, g in enumerate(link(ids, RADIUS_M))]
    sid = {i: sub for sub, s_ids in old.items() for i in s_ids}
    groups = {sub: [] for sub in old}
    rest = []
    for i in ids:
        if str(i) in sid:
            groups[sid[str(i)]].append(i)
    members = [(i, sub) for sub, g in groups.items() for i in g]
    for i in ids:
        if str(i) in sid:
            continue
        best = min(((dist_m(pt(i), pt(j)), sub) for j, sub in members), default=(1e9, None))
        if best[0] <= RADIUS_M:
            groups[best[1]].append(i)
        else:
            rest.append(i)
    n = 0
    for g in link(rest, RADIUS_M) if rest else []:
        while sub_name(n) in groups:
            n += 1
        groups[sub_name(n)] = g
    return [(sub, g) for sub, g in groups.items() if g]

v2, cands = [], []
for c in read("clusters.csv"):
    if c["cluster"] == "nogps":
        continue
    ids = [int(x) for x in c["ids"].split()]
    if c["cluster"] in SPLIT:
        parts = assign_stable(c["cluster"], ids)
        for sub, g in parts:
            v2.append({"cluster": c["cluster"], "sub": sub, **summary(g)})
    else:
        parts = [("", ids)]
    if c["cluster"] in TRAVEL:
        continue
    for sub, g in parts:
        # 여행·집밥·배달·판단보류(exclude 값이 있는 사진)는 가게 후보에서 뺀다
        keep = [i for i in g if labels[i].get("exclude", "") == ""]
        if not keep:
            continue
        s = summary(keep)
        if s["food_y"]:
            places = []
            for i in keep:
                pl = labels[i].get("place", "")
                if pl and pl not in places:
                    places.append(pl)
            cands.append({"cluster": c["cluster"], "sub": sub, "place": ", ".join(places[:4]), **s})

cols = ["cluster", "sub", "lat", "lon", "photos", "food_y", "n_visits", "visits", "rep_ids", "dishes", "ids"]
write("clusters_v2.csv", cols, v2)
write("store_candidates.csv", cols[:2] + ["place"] + cols[2:], cands)

for c in SPLIT:
    rows = [r for r in v2 if r["cluster"] == c]
    print(f"cluster {c}: {len(rows)}개로 나뉨, 1장짜리 {sum(r['photos'] == 1 for r in rows)}개")
print("store_candidates", len(cands))
