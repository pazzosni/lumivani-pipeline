# -*- coding: utf-8 -*-
"""시작 그림(864x1072, 뉴스 화면 가운데 칸 크기): python imggen.py 장수 [컷,컷]   — 1편 그림 뽑기(pics.py)와 학습이 끝나기를 기다렸다가 시작"""
import sys, os, random, shutil, time, subprocess
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보"); gen.use_3d(); gen.CHARLORA = 1.0
gen.TXT["공통_뒤"] = gen.TXT["공통_뒤"].replace("with natural light and soft depth of field", "with cinematic dramatic light and soft depth of field").replace("Vertical 9:16 composition", "Vertical 4:5 composition")
def busy():
    r = subprocess.run(["powershell", "-NoProfile", "-c", "Get-CimInstance Win32_Process -Filter \"name like 'python%'\" | %{ $_.CommandLine }"], capture_output=True, text=True, errors="replace").stdout
    try: q = gen.api("/queue", timeout=60)
    except OSError: return True
    return any(k in r for k in ("pics.py", "train_", "eval_lora")) or q["queue_running"] or q["queue_pending"]
t0 = time.time(); ok = 0
while ok < 3:
    ok = 0 if busy() else ok + 1; time.sleep(6)
    if time.time() - t0 > 5400: sys.exit("시간 초과")
keep = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None; J = [[x.strip() for x in l.split("|", 2)] for l in open(os.path.join(H, "그림프롬프트.txt"), encoding="utf-8") if l.count("|") >= 2]
for i in range(int(sys.argv[1])):
    for cut, who, sc in J:
        if keep and cut not in keep: continue
        s = random.randrange(2**48)
        try: fs, sec = gen.run(gen.build_edit(who, sc, s, "fast", 864, 1072, "lumivani/1224-02/" + cut)); d = gen.unused(OUT, cut, ".png"); shutil.copy2(fs[0], d); print(os.path.basename(d), "%.0f초 seed=%d" % (sec, s), flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write("%s seed=%d\n" % (os.path.basename(d), s))
        except Exception as e: print("실패", cut, str(e)[:200], flush=True)
