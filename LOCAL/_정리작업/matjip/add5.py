import json, os, re
from PIL import Image, ImageOps
exec(open("build.py", encoding="utf-8").read().split("made = []")[0].split("M = json.load")[0])  # imports
SITE = r"H:\LUMIVANI\LOCAL\맛집북_임시"
src = {}; tm = {}
for s in json.load(open("chunk_5.json", encoding="utf-8")):
    for d, ps in s["visits"].items():
        for p in ps: src[p["id"]] = p["path"]; tm[p["id"]] = p["time"]
pick = {s["shop"]: s for s in json.load(open("pick_5.json", encoding="utf-8"))}
B = open("build.py", encoding="utf-8").read()
exec(B[B.index("CHO ="):B.index("made = []")])  # rom(), when()
made = []
def save(pid, crop, name):
    dst = os.path.join(SITE, "img", name + ".jpg"); k = 1
    while os.path.exists(dst): dst = os.path.join(SITE, "img", f"{name}{k}.jpg"); k += 1
    with Image.open(src[pid]) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if crop:
            W, H = im.size; l, t, r, b = crop; im = im.crop((int(l*W), int(t*H), int(r*W), int(b*H)))
        im.thumbnail((1400, 1400), Image.LANCZOS); im.save(dst, "JPEG", quality=84, optimize=True)
    made.append(dst); return os.path.splitext(os.path.basename(dst))[0]
def visits(sid, s):
    out = []
    for d, ps in sorted(s["visits"].items()):
        ps = [p for p in ps if p["dish"] != "자리"] or ps
        if not ps: continue
        out.append({"d": d, "t": when(min(tm[p["id"]] for p in ps)), "p": [[p["dish"], save(p["id"], p["crop"], f"{sid}-{d[5:7]}{d[8:]}-{rom(p['dish'])}")] for p in ps]})
    return out
js = lambda o: json.dumps(o, ensure_ascii=False)
html = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
# 만석회관: 방문 추가 + 음식 설명 추가
ms = pick["만석회관"]; mv = visits("manseok", ms)
a = html.index('{id:"manseok"'); b = html.index("\n {id:", a + 5)
blk = html[a:b]
m = re.search(r'dishes:(\{.*?\}),\n', blk); dishes = json.loads(m.group(1))
used = {p[0] for v in mv for p in v["p"]}
for k, v in ms["dishes"].items():
    if k in used and k not in dishes: dishes[k] = v
blk = blk[:m.start(1)] + js(dishes) + blk[m.end(1):]
m = re.search(r'visits:(\[.*\])\}', blk, re.S); vs = json.loads(m.group(1)) + mv
vs.sort(key=lambda v: v["d"])
blk = blk[:m.start(1)] + js(vs) + blk[m.end(1):]
html = html[:a] + blk + html[b:]
# 연어시장: 새 가게
sm = pick["연어시장 석계본점"]; sv = visits("salmon", sm)
used = {p[0] for v in sv for p in v["p"]}
hero = next(p[1] for p in sv[-1]["p"] if "연어" in p[0])
entry = (f"{{id:\"salmon\",no:'042',area:'노원구',kind:{js(sm['kind'])},name:\"연어시장 석계본점\",ac:'#C2452D',hero:{js(hero)},\n  line:'',\n"
         f"  addr:\"서울 노원구 석계로 13, 1층\",tel:'',hours:\"월~토 14:00 – 23:30\",off:\"확인 중\",\n"
         f"  dishes:{js({k: v for k, v in sm['dishes'].items() if k in used})},\n  visits:{js(sv)}}}")
i = html.index("\n];", html.index("const S=["))
html = html[:i] + ",\n " + entry + html[i:]
old = "{k:'gangdong',l:'강동구'}];"; assert html.count(old) == 1
html = html.replace(old, "{k:'gangdong',l:'강동구'},{k:'nowon',l:'노원구'}];")
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(html)
json.dump(made, open("made_5.json", "w", encoding="utf-8"), ensure_ascii=False)
print("만석회관 방문", len(mv), "사진", sum(len(v["p"]) for v in mv), "| 연어시장 방문", len(sv), "사진", sum(len(v["p"]) for v in sv), "| 파일", len(made))
