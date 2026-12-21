# labels_parts/*.csv 를 합쳐 labels.csv 를 만들고, 음식(Y/?) 사진을 GPS 80m 기준으로 묶어 clusters.csv 를 만든다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\cluster.py
import csv, glob, math, os
from datetime import datetime, timedelta

OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
RADIUS_M = 80
VISIT_GAP = timedelta(hours=2)

# 사람이 주인공이고 음식이 같이 찍힌 사진: 판정자마다 N/? 가 갈려서 ? 로 통일
PEOPLE_WITH_FOOD = {684, 694, 695, 696, 785, 786, 798, 799, 800, 802, 820, 821, 832, 833, 834,
                    1753, 1754, 1768, 1770, 1785, 1845, 2074, 2077, 2079, 2084, 2086, 2093, 2110}

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(rows)

def dist_m(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))

def main():
    photos = {int(p["id"]): p for p in read(os.path.join(OUT, "photos.csv"))}
    labels = {}
    for f in sorted(glob.glob(os.path.join(OUT, "labels_parts", "*.csv"))):
        for r in read(f):
            labels[int(r["id"])] = r
    for i in PEOPLE_WITH_FOOD:
        if i in labels and labels[i]["food"] == "N":
            labels[i]["food"] = "?"
            labels[i]["note"] = ("사람과 음식 " + labels[i]["note"]).strip()
    missing = sorted(set(photos) - set(labels))

    food = [i for i in sorted(labels) if labels[i]["food"] in ("Y", "?")]
    gps = [i for i in food if photos[i]["lat"] != ""]
    nogps = [i for i in food if photos[i]["lat"] == ""]

    # 80m 안이면 같은 곳 (연결된 것끼리 한 묶음)
    parent = {i: i for i in gps}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    pt = {i: (float(photos[i]["lat"]), float(photos[i]["lon"])) for i in gps}
    order = sorted(gps, key=lambda i: pt[i][0])
    lat_win = RADIUS_M / 111000
    for a_idx, a in enumerate(order):
        for b in order[a_idx + 1:]:
            if pt[b][0] - pt[a][0] > lat_win:
                break
            if dist_m(pt[a], pt[b]) <= RADIUS_M:
                parent[find(a)] = find(b)
    groups = {}
    for i in gps:
        groups.setdefault(find(i), []).append(i)

    def dt(i):
        return datetime.strptime(photos[i]["datetime"], "%Y-%m-%d %H:%M:%S")

    groups = sorted(groups.values(), key=lambda g: min(dt(i) for i in g))
    clusters, cl_of = [], {}
    for n, g in enumerate(groups, 1):
        g.sort(key=dt)
        visits, start, prev = [], None, None
        for i in g:
            t = dt(i)
            if prev is None or t - prev > VISIT_GAP or t.date() != prev.date():
                visits.append(t.strftime("%Y-%m-%d %H:%M"))
            prev = t
        # 대표: 음식 Y·사람 없음 우선, 앞·가운데·끝에서 하나씩
        pool = [i for i in g if labels[i]["food"] == "Y" and labels[i]["person"] == "N"] or \
               [i for i in g if labels[i]["food"] == "Y"] or g
        reps = sorted({pool[0], pool[len(pool) // 2], pool[-1]}, key=pool.index)
        dishes = []
        for i in g:
            d = labels[i]["dish"]
            if d and d != "음식" and d not in dishes:
                dishes.append(d)
        clusters.append({
            "cluster": n,
            "lat": round(sum(pt[i][0] for i in g) / len(g), 6),
            "lon": round(sum(pt[i][1] for i in g) / len(g), 6),
            "photos": len(g),
            "visits": " | ".join(visits),
            "rep_ids": " ".join(map(str, reps)),
            "dishes": ", ".join(dishes[:6]),
            "ids": " ".join(map(str, g)),
        })
        for i in g:
            cl_of[i] = n
    if nogps:
        clusters.append({"cluster": "nogps", "lat": "", "lon": "", "photos": len(nogps), "visits": "",
                         "rep_ids": " ".join(map(str, nogps[:3])), "dishes": "", "ids": " ".join(map(str, nogps))})
        for i in nogps:
            cl_of[i] = "nogps"

    rows = []
    for i in sorted(labels):
        r = labels[i]
        rows.append({"id": i, "food": r["food"], "dish": r["dish"], "person": r["person"], "note": r["note"],
                     "cluster": cl_of.get(i, "")})
    write(os.path.join(OUT, "labels.csv"), ["id", "food", "dish", "person", "note", "cluster"], rows)
    write(os.path.join(OUT, "clusters.csv"),
          ["cluster", "lat", "lon", "photos", "visits", "rep_ids", "dishes", "ids"], clusters)

    cnt = lambda k, v: sum(1 for r in rows if r[k] == v)
    print("labeled", len(rows), "missing_labels", len(missing), (missing[0], missing[-1]) if missing else "")
    print("food Y", cnt("food", "Y"), "N", cnt("food", "N"), "?", cnt("food", "?"))
    print("person Y", cnt("person", "Y"))
    print("clusters", len(groups), "nogps", len(nogps))
    sizes = sorted((c["photos"] for c in clusters if c["cluster"] != "nogps"), reverse=True)
    print("singletons", sizes.count(1), "top sizes", sizes[:10])

if __name__ == "__main__":
    main()
