"""고른 클립의 시작 위치마다 떨림 숫자를 잰다. scan.py 클립:필요장수:시작,시작 …"""
import sys, os, subprocess, re
from concurrent.futures import ThreadPoolExecutor
P = r"D:\AI\ai-toolkit\env\python.exe"; T = r"H:\LUMIVANI\tools\떨림방지"; os.makedirs("_build/scan", exist_ok=True)
def one(a):
    n, need, at = a; q = f"_build/scan/{n}_{at}q.mp4"; d = f"_build/scan/{n}_{at}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-r", "30", "-i", f"후보v2/{n}.mp4", "-c:v", "libx264", "-crf", "8", "-threads", "2", "-r", "30", q], check=True)
    r = subprocess.run([P, "-X", "utf8", T + r"\컷길이맞추기.py", q, d, "--sec", f"{need/30:.4f}", "--in", f"{at/30:.4f}", "--speed", "1.0"], capture_output=True)
    if r.returncode: return f"{n} {at} 모자람"
    o = subprocess.run([P, "-X", "utf8", T + r"\떨림검사.py", d, "--cuts", "0"], capture_output=True).stdout.decode("utf8", "replace"); return f"{n} {at} " + " ".join(re.findall(r"겹침\s+\d+\s+들쭉날쭉\s+\S+.*", o))
J = [(n, int(k), int(x)) for s in sys.argv[1:] for n, k, l in [s.split(":")] for x in l.split(",")]
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(one, J): print(r, flush=True)
