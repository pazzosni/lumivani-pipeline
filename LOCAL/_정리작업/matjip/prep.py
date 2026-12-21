import json, os
from PIL import Image, ImageOps
M = json.load(open("manifest.json", encoding="utf-8"))
skip = {"계혁명 (별내5로5번길 1)", "홍익돈까스 남양주별내점"}
old_days = {"취룡양꼬치양다리 (별내5로5번길 4-61)": {"2026-11-10", "2026-11-20", "2026-11-28"}, "고메스퀘어 별내점 (로뎀타워)": {"2026-11-30"}}
os.makedirs("prev", exist_ok=True)
items = []
for shop, days in M.items():
    if shop in skip: continue
    vs = {d: p for d, p in days.items() if d not in old_days.get(shop, set())}
    if not vs: continue
    items.append((shop, vs))
    for d, ps in vs.items():
        for p in ps:
            dst = f"prev/{p['id']}.jpg"
            if os.path.exists(dst): continue
            with Image.open(p["path"]) as im:
                im = ImageOps.exif_transpose(im).convert("RGB"); im.thumbnail((1000, 1000)); im.save(dst, quality=85)
chunks = [[], [], [], []]; load = [0] * 4
for shop, vs in sorted(items, key=lambda x: -sum(len(p) for p in x[1].values())):
    k = load.index(min(load)); chunks[k].append({"shop": shop, "visits": {d: [{"id": p["id"], "time": p["time"], "preview": os.path.abspath(f"prev/{p['id']}.jpg")} for p in ps] for d, ps in sorted(vs.items())}})
    load[k] += sum(len(p) for p in vs.values())
for k, c in enumerate(chunks): json.dump(c, open(f"chunk_{k}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(load, [len(c) for c in chunks])
