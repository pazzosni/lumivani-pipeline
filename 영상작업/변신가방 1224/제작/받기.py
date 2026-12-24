# -*- coding: utf-8 -*-
"""스크립트가 멈춘 뒤 ComfyUI에 남아 돌던 1건을 받아 온다. python 받기.py prompt_id 이름 작업.json"""
import sys, os, json, time, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); pid, nm, jf = sys.argv[1:]
while True:
    h = gen.api("/history/"+pid, timeout=60).get(pid)
    if h: break
    time.sleep(2)
j = next(x for x in json.load(open(jf, encoding="utf-8")) if x["name"] == nm); assert h["status"]["status_str"] == "success", h["status"]
s = h["prompt"][2]["sampler_high"]["inputs"]["noise_seed"]
for o in h["outputs"].values():
    for v in o.values():
        for f in v if isinstance(v, list) else []:
            if isinstance(f, dict) and f.get("type") == "output":
                d = gen.unused(os.path.join(R, "영상"), nm+"_"+j["mode"], os.path.splitext(f["filename"])[1]); shutil.copy2(os.path.join(gen.OUTROOT, f["subfolder"], f["filename"]), d); print("완료", os.path.basename(d), "seed=%d" % s)
                open(os.path.join(H, "로그", "영상기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": os.path.basename(d), "seed": s}, ensure_ascii=False)+"\n")
q = gen.api("/queue"); print("대기열", len(q["queue_running"]), len(q["queue_pending"]))
if not q["queue_running"] and not q["queue_pending"]:
    import urllib.request
    urllib.request.urlopen(urllib.request.Request(gen.URL+"/free", data=b'{"unload_models":true,"free_memory":true}', headers={"Content-Type": "application/json"}), timeout=30); time.sleep(6)
