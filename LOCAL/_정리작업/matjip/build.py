import json, os, re, collections
from PIL import Image, ImageOps
SITE = r"H:\LUMIVANI\LOCAL\맛집북_임시"
M = json.load(open("manifest.json", encoding="utf-8"))
INFO = json.load(open("info.json", encoding="utf-8"))
P = {}
for k in range(4):
    for s in json.load(open(f"pick_{k}.json", encoding="utf-8")): P[s["shop"]] = s
path = {p["id"]: p["path"] for v in M.values() for ps in v.values() for p in ps}
ptime = {p["id"]: p["time"] for v in M.values() for ps in v.values() for p in ps}

# 한글 → 로마자(파일명용)
CHO = "g kk n d tt r m b pp s ss  j jj ch k t p h".split(" ")
JUNG = "a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i".split()
JONG = ["", "k", "k", "k", "n", "n", "n", "t", "l", "l", "l", "l", "l", "l", "l", "l", "m", "p", "p", "t", "t", "ng", "t", "t", "k", "t", "p", "t"]
def rom(s):
    o = ""
    for ch in s:
        c = ord(ch) - 0xAC00
        if 0 <= c < 11172: o += CHO[c // 588] + JUNG[(c % 588) // 28] + JONG[c % 28]
        elif ch.isascii() and ch.isalnum(): o += ch.lower()
    return o[:16] or "food"

def when(t):
    h = int(t[:2]); return "아침" if h < 11 else "점심" if h < 15 else "오후" if h < 17 else "저녁" if h < 22 else "밤"

made = []
def save(pid, crop, name):
    dst = os.path.join(SITE, "img", name + ".jpg"); k = 1
    while os.path.exists(dst): dst = os.path.join(SITE, "img", f"{name}{k}.jpg"); k += 1
    with Image.open(path[pid]) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if crop:
            W, H = im.size; l, t, r, b = crop
            im = im.crop((int(l * W), int(t * H), int(r * W), int(b * H)))
        im.thumbnail((1400, 1400), Image.LANCZOS)
        im.save(dst, "JPEG", quality=84, optimize=True)  # exif 넘기지 않음 → EXIF/GPS 없음
    made.append(dst)
    return os.path.splitext(os.path.basename(dst))[0]

AC = ["#8C2F1B", "#6B3A1F", "#1F4E5F", "#5B2C6F", "#2F5D3A", "#7A2E46", "#3D4A7A", "#8A5A12", "#4A3B32", "#255E73"]
def visits_for(sid, s):
    vs = []
    for d, ps in sorted(s["visits"].items()):
        ps = [p for p in ps if p["dish"] != "간판"] or ps
        cnt = collections.Counter(); keep = []
        for p in ps:
            if cnt[p["dish"]] >= 2: continue
            cnt[p["dish"]] += 1; keep.append(p)
        if not keep or all(p["dish"] == "간판" for p in keep): continue
        out = [[p["dish"], save(p["id"], p["crop"], f"{sid}-{d[5:7]}{d[8:]}-{rom(p['dish'])}")] for p in keep]
        vs.append({"d": d, "t": when(min(ptime[p["id"]] for p in keep)), "p": out})
    return vs

js = lambda o: json.dumps(o, ensure_ascii=False)
new, skipped = [], []
no = 6
for shop in M:
    if shop not in P or shop.startswith(("취룡", "고메스퀘어", "계혁명", "홍익")): continue
    if shop not in INFO: skipped.append(shop + " (카카오맵에 없음)"); continue
    s = P[shop]; sid, addr, hours, off = INFO[shop]
    vs = visits_for(sid, s)
    if not vs: skipped.append(shop + " (쓸 수 있는 음식 사진 없음)"); continue
    used = {p[0] for v in vs for p in v["p"]}
    dishes = {k: v for k, v in s["dishes"].items() if k in used}
    hero = next(p[1] for p in vs[-1]["p"] if p[0] != "자리")
    name = shop.split(" (")[0]
    new.append(f"{{id:{js(sid)},no:'{no:03d}',area:'별내동',kind:{js(s['kind'])},name:{js(name)},ac:'{AC[no % len(AC)]}',hero:{js(hero)},\n  line:'',\n  addr:{js(addr)},tel:'',hours:{js(hours or '확인 중')},off:{js(off or '확인 중')},\n  dishes:{js(dishes)},\n  visits:{js(vs)}}}")
    no += 1

# 기존 가게: 새 방문만 덧붙임
extra = {}
for shop, sid in [("취룡양꼬치양다리 (별내5로5번길 4-61)", "chwiryong"), ("고메스퀘어 별내점 (로뎀타워)", "gourmet")]:
    s = P[shop]; vs = visits_for({"chwiryong": "cr", "gourmet": "gm"}[sid], s)
    extra[sid] = (vs, s["dishes"])

html = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
for sid, (vs, dishes) in extra.items():
    a = html.index(f"{{id:'{sid}'"); b = html.index("\n {id:", a + 5) if "\n {id:" in html[a + 5:] else html.index("\n];", a)
    block = html[a:b]
    # dishes: 새 음식만 추가
    used = {p[0] for v in vs for p in v["p"]}
    m = re.search(r"dishes:\{(.*?)\},\n", block, re.S)
    add = "".join(f",{js(k)}:{js(v)}" for k, v in dishes.items() if k in used and f"'{k}'" not in m.group(1))
    block = block[:m.end(1)] + add + block[m.end(1):]
    # visits: 날짜순으로 끼워 넣기
    vi = block.index("visits:[")
    lines = ["   " + x for x in re.findall(r"\{d:'\d{4}-\d\d-\d\d'.*?\]\]\}", block[vi:])]
    lines += ["   " + js(v) for v in vs]
    lines.sort(key=lambda l: re.search(r"(\d{4}-\d\d-\d\d)", l).group(1))
    block = block[:vi] + "visits:[\n" + ",\n".join(lines) + "]}"
    html = html[:a] + block + html[b:]
html = html.replace("  visits:[{d:'2026-12-04',t:'점심',p:[['백숙 한 상','js-1204-baeksuk']]}]}\n];",
                    "  visits:[{d:'2026-12-04',t:'점심',p:[['백숙 한 상','js-1204-baeksuk']]}]},\n " + ",\n ".join(new) + "\n];")
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(html)
json.dump({"made": made, "skipped": skipped, "count": len(new)}, open("build_result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("새 가게", len(new), "사진", len(made)); print("건너뜀", skipped)
