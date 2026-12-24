# 실사 그림 뽑기: pics.py 장수 [컷,컷]  — 대기열이 빌 때까지 기다렸다가, 남의 작업이 들어오면 양보
import sys, os, random, shutil, time
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보")
END = " Real photograph, frame from a 1980s television film, 16mm film, faded warm colors, natural skin and materials, vertical picture. No text, no letters, no numbers, no logo anywhere."
def wait():
    n = 0
    while n < 2:
        try: q = gen.api("/queue", timeout=60); n = 0 if q["queue_running"] or q["queue_pending"] else n + 1
        except OSError: n = 0
        time.sleep(2)
if __name__ == "__main__":
    J = [l.strip().split("|", 1) for l in open(os.path.join(H, "그림프롬프트.txt"), encoding="utf-8") if "|" in l]; keep = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for c, p in J:
        if keep and c not in keep: continue
        for i in range(int(sys.argv[1])):
            wait(); s = random.randrange(2**48); fs, sec = gen.run(gen.build_bg(p + END, s, 768, 1360, "lumivani/1224-03/" + c)); d = gen.unused(OUT, c, ".png"); shutil.copy2(fs[0], d); print(os.path.basename(d), "%.0f초 seed=%d" % (sec, s), flush=True)
