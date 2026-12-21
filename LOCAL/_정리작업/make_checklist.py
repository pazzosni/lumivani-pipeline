# store_candidates.csv 로 가게 이름 적는 확인표(H:\LUMIVANI\LOCAL\가게_확인표.html)를 만든다.
# 썸네일은 _정리작업\thumbs\ 에 320px 로 만든다. 사진_원본은 읽기만 한다.
# 실행: D:\anaconda3\python.exe H:\LUMIVANI\LOCAL\_정리작업\make_checklist.py
import csv, html, json, os
from datetime import datetime, timedelta
from PIL import Image, ImageOps

SRC = r"H:\LUMIVANI\LOCAL\사진_원본"
OUT = r"H:\LUMIVANI\LOCAL\_정리작업"
HTML = r"H:\LUMIVANI\LOCAL\가게_확인표.html"
THUMBS = os.path.join(OUT, "thumbs")
GAP = timedelta(minutes=90)

# 이미 아는 가게 (2026년 날짜). 방문 날짜가 맞으면 미리 채운다.
KNOWN = [
    ("취룡양꼬치양다리 (별내5로5번길 4-61)", ["2026-11-10", "2026-11-20", "2026-11-28"], "12"),
    ("계혁명 (별내5로5번길 1)", ["2026-11-24", "2026-11-27", "2026-12-01", "2026-12-04"], "12e"),
    ("홍익돈까스 남양주별내점", ["2026-11-26"], None),
    ("고메스퀘어 별내점 (로뎀타워)", ["2026-11-30"], "22"),
    ("장수촌삼계탕", ["2026-12-04"], "-"),  # 12/4 사진 중 삼계탕이 안 보여 자동으로 안 채움
]

# 카카오맵 50m 검색 + 사진 단서로 추정한 가게 (가게_추정.csv, 칸 id별). A/B = 노란 칸, 미확인 = 빈 칸 + 안내
GUESS = {}
with open(os.path.join(OUT, "가게_추정.csv"), newline="", encoding="utf-8-sig") as f:
    for g in csv.DictReader(f): GUESS[g["row_id"]] = g

def read(name):
    with open(os.path.join(OUT, name), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

photos = {p["id"]: p for p in read("photos.csv")}
labels = {r["id"]: r for r in read("labels.csv")}
cands = sorted(read("store_candidates.csv"), key=lambda c: -int(c["photos"]))
dt = lambda i: datetime.strptime(photos[i]["datetime"], "%Y-%m-%d %H:%M:%S")

def area(lat, lon):
    if 37.635 <= lat <= 37.69 and 127.095 <= lon <= 127.145: return "별내"
    if 37.59 <= lat < 37.635 and 127.14 <= lon <= 127.20: return "다산·삼패"
    if 37.52 <= lat <= 37.56 and 127.11 <= lon <= 127.16: return "강동·천호"
    if 37.46 <= lat <= 37.53 and 126.98 <= lon <= 127.08: return "서초·강남"
    return "기타"

def thumb(i):
    os.makedirs(THUMBS, exist_ok=True)
    dst = os.path.join(THUMBS, f"{int(i):05d}.jpg")
    if not os.path.exists(dst):
        with Image.open(os.path.join(SRC, photos[i]["file"])) as im:
            im.draft("RGB", (640, 640)); im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((320, 320)); im.save(dst, "JPEG", quality=80)
    return "_정리작업/thumbs/" + os.path.basename(dst)

def visits(ids):
    out = []
    for i in sorted(ids, key=dt):
        if out and dt(i) - dt(out[-1][-1]) <= GAP and dt(i).date() == dt(out[-1][-1]).date():
            out[-1].append(i)
        else:
            out.append([i])
    return out

def pick(ids, n):
    if len(ids) <= n: return ids
    return [ids[round(k * (len(ids) - 1) / (n - 1))] for k in range(n)]

def known_for(day, key):
    for name, days, hint in KNOWN:
        if day in days and (hint is None or hint == key or (len(hint) <= 2 and hint.isdigit() and key.startswith(hint) and not key[len(hint):].isdigit())):
            return name
    return ""

cards = []
for c in cands:
    key = c["cluster"] + c["sub"]
    ids = [i for i in c["ids"].split() if labels[i]["food"] == "Y" and labels[i].get("exclude", "") == ""]
    if not ids:
        ids = [i for i in c["ids"].split() if labels[i].get("exclude", "") == ""]
    lat, lon = float(c["lat"]), float(c["lon"])
    vs = visits(ids)
    places = [p for p in c["place"].split(", ") if p]
    mixed = len(vs) >= 2 and len(set(places)) >= 2
    rows = []
    if mixed:
        for v in vs:
            day = dt(v[0]).strftime("%Y-%m-%d")
            dishes = []
            for i in v:
                d = labels[i]["dish"]
                if d and d != "음식" and d not in dishes: dishes.append(d)
            kinds = []
            for i in v:
                p = labels[i].get("place", "")
                if p and p not in kinds: kinds.append(p)
            rows.append({"visit": dt(v[0]).strftime("%Y-%m-%d %H:%M"), "ids": v,
                         "thumbs": [(i, thumb(i)) for i in pick(v, 4)],
                         "hint": " · ".join(filter(None, [", ".join(kinds[:2]), ", ".join(dishes[:3])])),
                         "pre": known_for(day, key)})
    else:
        days = sorted({dt(v[0]).strftime("%Y-%m-%d") for v in vs})
        pre = ""
        for d in days:
            pre = pre or known_for(d, key)
        rows.append({"visit": "", "ids": ids, "thumbs": [(i, thumb(i)) for i in pick(ids, 6)], "hint": "", "pre": pre})
    days = sorted({dt(v[0]).strftime("%Y-%m-%d") for v in vs})
    for r in rows:
        g = GUESS.get(key + ("|" + r["visit"] if r["visit"] else ""))
        if not g or r["pre"]: continue
        if g["grade"] in ("A", "B", "사용자") and g["name"]:
            r["pre"], r["why"] = g["name"], (g["why"] if g["grade"] == "사용자" else f"추정 {g['grade']}: {g['why']}")
        elif g["grade"] == "미확인":
            r["unk"] = g["why"]
    cards.append({"key": key, "lat": lat, "lon": lon, "area": area(lat, lon), "place": ", ".join(places[:4]) or "-",
                  "dishes": c["dishes"], "n": c["photos"], "days": days, "mixed": mixed, "rows": rows})

e = html.escape
parts = []
for k, cd in enumerate(cards):
    link = f"https://map.kakao.com/link/map/{cd['key']},{cd['lat']},{cd['lon']}"
    dd = ", ".join(cd["days"]) if len(cd["days"]) <= 6 else f"{cd['days'][0]} ~ {cd['days'][-1]} ({len(cd['days'])}일)"
    h = [f'<section class="card" data-area="{e(cd["area"])}">',
         f'<header><b class="no">{e(cd["key"])}</b><span class="area">{e(cd["area"])}</span>'
         f'<span>{e(cd["place"])}</span><span class="muted">사진 {cd["n"]}장</span>'
         f'<a href="{e(link)}" target="_blank" rel="noopener">카카오맵 ↗</a></header>',
         f'<div class="meta">방문일: {e(dd)}<br>음식: {e(cd["dishes"])}</div>']
    if cd["mixed"]:
        h.append('<div class="muted small">여러 가게가 섞여 있을 수 있어서 방문일별로 따로 적게 했어요. 모르면 비워 두세요.</div>')
    for r in cd["rows"]:
        rid = cd["key"] + ("|" + r["visit"] if r["visit"] else "")
        imgs = "".join(f'<figure><img loading="lazy" src="{e(t)}" alt="{i}"><figcaption>{i}</figcaption></figure>'
                       for i, t in r["thumbs"])
        label = f'<div class="visit">{e(r["visit"])} <span class="muted">{e(r["hint"])}</span></div>' if r["visit"] else ""
        h.append(f'<div class="row">{label}<div class="imgs">{imgs}</div>'
                 f'<input type="text" placeholder="가게 이름" data-id="{e(rid)}" data-cluster="{e(cd["key"])}" '
                 f'data-visit="{e(r["visit"])}" data-lat="{cd["lat"]}" data-lon="{cd["lon"]}" '
                 f'data-ids="{" ".join(r["ids"])}" data-pre="{e(r["pre"])}" value="{e(r["pre"])}"'
                 + (f' data-guess="1"></div>' if r.get("why") else '></div>'))
        if r.get("why"):
            h[-1] = h[-1][:-6] + f'<div class="why">{e(r["why"])}</div></div>'
        elif r.get("unk"):
            h[-1] = h[-1][:-6] + f'<div class="why unk">미확인: {e(r["unk"])}</div></div>'
    h.append("</section>")
    parts.append("\n".join(h))

areas = ["전체", "별내", "다산·삼패", "강동·천호", "서초·강남", "기타"]
page = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>가게 확인표</title>
<style>
:root {{ --line:#ddd; --muted:#777; --accent:#1a6; }}
body {{ font-family: "Malgun Gothic", system-ui, sans-serif; margin:0; background:#f6f6f4; color:#222; }}
.top {{ position:sticky; top:0; z-index:2; background:#fff; border-bottom:1px solid var(--line); padding:10px 16px; display:flex; gap:12px; align-items:center; flex-wrap:wrap; }}
.top h1 {{ font-size:18px; margin:0 8px 0 0; }}
button {{ font:inherit; padding:6px 12px; border:1px solid var(--line); background:#fff; border-radius:6px; cursor:pointer; }}
button.on, button.primary {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
main {{ max-width:1100px; margin:0 auto; padding:16px; }}
.card {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:14px; }}
.card header {{ display:flex; gap:12px; align-items:baseline; flex-wrap:wrap; }}
.no {{ font-size:18px; }} .area {{ background:#eef6f0; color:#165; padding:1px 8px; border-radius:10px; }}
.muted {{ color:var(--muted); }} .small {{ font-size:13px; margin:4px 0; }}
.meta {{ font-size:13px; color:#444; margin:6px 0; }}
.row {{ border-top:1px dashed var(--line); padding-top:8px; margin-top:8px; }}
.visit {{ font-weight:bold; font-size:14px; margin-bottom:4px; }}
.imgs {{ display:flex; gap:6px; flex-wrap:wrap; }}
figure {{ margin:0; }} figure img {{ height:150px; border-radius:6px; display:block; cursor:zoom-in; }}
figcaption {{ font-size:11px; color:var(--muted); }}
input[type=text] {{ width:100%; box-sizing:border-box; margin-top:6px; padding:8px; font:inherit; border:1px solid #bbb; border-radius:6px; }}
input.filled {{ border-color:var(--accent); background:#f3fbf5; }}
input.guess {{ border-color:#d4a200; background:#fff6c8; }}
.why {{ font-size:12px; color:#8a6d00; margin-top:3px; }} .why.unk {{ color:#888; }}
#zoom {{ position:fixed; inset:0; background:rgba(0,0,0,.85); display:none; align-items:center; justify-content:center; z-index:9; }}
#zoom img {{ max-width:95vw; max-height:95vh; }}
</style></head><body>
<div class="top"><h1>가게 확인표</h1>
{''.join(f'<button class="area-btn{" on" if a == "전체" else ""}" data-a="{a}">{a}</button>' for a in areas)}
<span id="count" class="muted"></span>
<button class="primary" id="export">내보내기 (가게이름.csv)</button></div>
<main>
<p class="muted small">후보 {len(cards)}곳, 사진 많은 순서예요. 아는 가게는 이름을 적고, 모르면 비워 두세요. 적은 내용은 이 브라우저에 자동 저장돼요. 다 적으면 [내보내기]를 눌러 주세요. 미리 채운 칸(초록)은 날짜로 추정한 거라 틀리면 고쳐 주세요. 노란 칸은 카카오맵(반경 50m)과 사진 단서(영수증·로고·그릇·인테리어)로 찾은 추정 이름이에요. A = 글자 근거가 있거나 근처에 그 종류 가게가 하나뿐, B = 가장 가까운 같은 종류 가게(비슷한 후보 있음). 미확인 칸은 비워 뒀어요. 사진을 누르면 크게 보여요.</p>
{''.join(parts)}
</main>
<div id="zoom"><img alt=""></div>
<script>
const KEY = "lumivani_store_names_v1";
const saved = JSON.parse(localStorage.getItem(KEY) || "{{}}");
const inputs = [...document.querySelectorAll("input[data-id]")];
function mark(i) {{
  const g = i.dataset.guess && i.value.trim() === i.dataset.pre;
  i.classList.toggle("guess", !!g); i.classList.toggle("filled", !g && i.value.trim() !== "");
}}
inputs.forEach(i => {{
  if (saved[i.dataset.id] !== undefined) i.value = saved[i.dataset.id];
  mark(i);
  i.addEventListener("input", () => {{ saved[i.dataset.id] = i.value; localStorage.setItem(KEY, JSON.stringify(saved)); mark(i); count(); }});
}});
function count() {{ document.getElementById("count").textContent = `적은 칸 ${{inputs.filter(i => i.value.trim()).length}} / ${{inputs.length}}`; }}
count();
document.querySelectorAll(".area-btn").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll(".area-btn").forEach(x => x.classList.toggle("on", x === b));
  document.querySelectorAll(".card").forEach(c => c.style.display = (b.dataset.a === "전체" || c.dataset.area === b.dataset.a) ? "" : "none");
}}));
const q = s => '"' + String(s).replace(/"/g, '""') + '"';
document.getElementById("export").addEventListener("click", () => {{
  const lines = [["cluster", "visit", "name", "lat", "lon", "photo_ids"].join(",")];
  inputs.forEach(i => lines.push([i.dataset.cluster, i.dataset.visit, i.value.trim(), i.dataset.lat, i.dataset.lon, i.dataset.ids].map(q).join(",")));
  const blob = new Blob(["\\ufeff" + lines.join("\\r\\n")], {{ type: "text/csv;charset=utf-8" }});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "가게이름.csv"; a.click();
}});
const z = document.getElementById("zoom");
document.querySelectorAll("figure img").forEach(img => img.addEventListener("click", () => {{ z.querySelector("img").src = img.src; z.style.display = "flex"; }}));
z.addEventListener("click", () => z.style.display = "none");
</script></body></html>"""
with open(HTML, "w", encoding="utf-8") as f:
    f.write(page)

pre = [(cd["key"], r["visit"], r["pre"]) for cd in cards for r in cd["rows"] if r["pre"]]
print("cards", len(cards), "mixed", sum(cd["mixed"] for cd in cards), "inputs", sum(len(cd["rows"]) for cd in cards))
print("thumbs", len(os.listdir(THUMBS)))
print("areas", {a: sum(cd["area"] == a for cd in cards) for a in areas[1:]})
for p in pre: print("prefill", p)
