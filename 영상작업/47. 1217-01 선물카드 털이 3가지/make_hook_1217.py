# -*- coding: utf-8 -*-
r"""1217-01 훅 — Wan 클립 hA(금화가 카드로 들어감)+hB(카드 구멍으로 금화가 줄줄 샘)를 30fps로 잇고 효과음을 합성해 hook_클립\hook_wan.mp4 로. 글자·말 없음
사용: python.exe -X utf8 run.py make_hook_1217.py"""
import os, subprocess, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "후보"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
# (파일, 시작 초, 쓰는 길이, 당겨 보기(배율, x, y)) — 얼굴 검사를 통과한 구간만 씀(1217-01_훅검사.txt)
CUTS = [("1217-01_hA2_01.mp4", 0.0, 3.0, None), ("1217-01_hB_01.mp4", 0.0, 4.0, None)]
LA = CUTS[0][2]; LB = sum(c[2] for c in CUTS[1:]); SR = 48000

# Wan 원본은 16fps라 그대로 30fps로 늘리면 같은 프레임이 반복돼 끊겨 보임 → 중간 프레임을 만들어 32fps로 올린 뒤,
# 프레임을 버리지 않고 30fps로 재생(6.7% 느리게). 원본은 후보 폴더에 그대로, 보간본은 hook_클립\보간_*.mp4
def smooth(name):
    out = os.path.join(O, "보간_" + name)
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(C, name), "-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB",
                        "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    return out

def sound():
    rng = np.random.default_rng(1217); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def coin(f, a, dec=26): x = T(.22); return sum(w * np.sin(2 * np.pi * f * k * x + p) for k, w, p in ((1, 1, 0), (1.51, .7, 1), (2.37, .5, 2), (3.12, .3, .5))) / 2.5 * np.exp(-x * dec) * np.minimum(1, x / .0015) * a   # 동전 짤랑
    # A: 금화가 카드로 쏙쏙 — 짤랑이 점점 높아지고 띵! (충전 완료)
    n, t = 0, .05
    while t < LA - .45: add(t, coin(2100 * 2 ** (min(n, 24) / 30) * rng.uniform(.97, 1.03), .22 + .1 * (n % 3 == 0))); t += .125; n += 1
    for i, f in enumerate((1047, 1319, 1568, 2093)): add(LA - .62 + i * .07, tone(f, .55, 6, .24))
    # B: 덜컥 → 금화가 줄줄 새는 소리(점점 빨라지고 낮아짐) + 힘 빠지는 '위이잉' 하강음 + 마지막 텅
    x = T(.45); add(LA, np.sin(2 * np.pi * (130 * x - 70 * x ** 2)) * np.exp(-x * 8) * .65)
    t = LA + .1
    while t < LA + LB - .55:
        u = (t - LA) / LB; add(t, coin(rng.uniform(1500, 3300) * (1.1 - .35 * u), rng.uniform(.10, .26), 34)); t += rng.uniform(.028, .075)
    x = T(LB - .7); m = len(x); w = np.convolve(rng.standard_normal(m), np.ones(5) / 5, "same"); add(LA + .1, w * np.minimum(1, x / .25) * np.minimum(1, (x[-1] - x) / .2) * .10)   # 쏴아
    d = LB - 1.0; x = T(d); fr = 620 * 2 ** (-1.9 * x / d); ph = 2 * np.pi * np.cumsum(fr * (1 + .02 * np.sin(2 * np.pi * 6 * x))) / SR; add(LA + .35, (np.sin(ph) + .25 * np.sin(2 * ph)) * .16 * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .1))
    x = T(.5); add(LA + LB - .5, (np.sin(2 * np.pi * (170 * x - 60 * x ** 2)) + .5 * np.sin(2 * np.pi * 263 * x)) * np.exp(-x * 9) * .6)   # 텅 (빈 카드)
    o *= .8 / np.abs(o).max(); p = os.path.join(O, "hook_sfx.wav")
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
    return p

if __name__ == "__main__":
    s = sound(); out = os.path.join(O, "hook_wan.mp4")
    f = ""
    for i, (_, S, L, Z) in enumerate(CUTS):
        z = f"crop=iw/{Z[0]}:ih/{Z[0]}:iw*{Z[1]}:ih*{Z[2]}," if Z else ""
        f += f"[{i}:v]trim=start={S},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=0:{L},setpts=PTS-STARTPTS,{z}scale=1080:1920:flags=lanczos,setsar=1[v{i}];"
    n = len(CUTS); f += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1[v]"
    ins = [a for c in CUTS for a in ("-i", smooth(c[0]))]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", s, "-filter_complex", f, "-map", "[v]", "-map", f"{n}:a",
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", str(LA + LB), out], check=True); print("OK", out)
