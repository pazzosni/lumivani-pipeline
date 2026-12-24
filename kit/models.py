# -*- coding: utf-8 -*-
"""ComfyUI 모델 확인·내려받기. python models.py check | get      목록은 모델목록.txt (용도 | 폴더 | 파일 | 바이트 | 주소)"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); M = r"D:\AI\ComfyUI_windows_portable\ComfyUI\models"
rows = [[c.strip() for c in l.split("|")] for l in open(os.path.join(H, "모델목록.txt"), encoding="utf-8-sig") if l.count("|") == 4 and not l.startswith("#")]
left = 0
for use, folder, name, size, url in rows:
    p = os.path.join(M, folder, name); size = int(size)
    if os.path.exists(p) and os.path.getsize(p) == size: print("  [OK]  ", name); continue
    if sys.argv[1:] != ["get"] or not url.startswith("https://"):
        left += size; print("  [없음]", name, "%.1fGB" % (size / 1e9), use, "" if url.startswith("https://") else "→ " + url); continue
    if not os.path.isdir(M): sys.exit("  ComfyUI를 먼저 D:\\AI\\ComfyUI_windows_portable 에 설치하세요.")
    os.makedirs(os.path.dirname(p), exist_ok=True); print("  받는 중", name, "%.1fGB" % (size / 1e9), flush=True)
    r = subprocess.run(["curl", "-fL", "--retry", "5", "-C", "-", "-#", "-o", p + ".part", url])
    if r.returncode == 0 and os.path.getsize(p + ".part") == size: os.replace(p + ".part", p); print("  [OK]  ", name)
    else: left += size; print("  [실패]", name, "크기가 다르거나 끊김. 다시 실행하면 이어 받음")
if left: print("  아직 없는 모델 합계 %.0fGB (받기: bash kit/setup.sh --models)" % (left / 1e9))
