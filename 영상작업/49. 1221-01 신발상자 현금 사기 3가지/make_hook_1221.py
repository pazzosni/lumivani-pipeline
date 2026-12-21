# -*- coding: utf-8 -*-
r"""1221-01 훅 — Wan 클립 hA(빨간 휴대폰 옆에서 금화를 신발상자에 쏟음)+hB(테이프 붙인 상자를 든 루미를 바니가 막음)를 30fps로 잇고 효과음을 합성해 hook_클립\hook_wan.mp4 로. 글자·말 없음
사용: python.exe -X utf8 run.py make_hook_1221.py"""
import os, subprocess, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "후보"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
# (파일, 시작 초, 쓰는 길이, 당겨 보기(배율, x, y)) — 얼굴 검사를 통과한 구간만 씀(1221-01_훅검사.txt)
CUTS = [("1221-01_hA_01.mp4", 0.0, 3.0, None), ("1221-01_hB4_01.mp4", 0.0, 4.0, None)]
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
    rng = np.random.default_rng(1221); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def coin(f, a, dec=26): x = T(.22); return sum(w * np.sin(2 * np.pi * f * k * x + p) for k, w, p in ((1, 1, 0), (1.51, .7, 1), (2.37, .5, 2), (3.12, .3, .5))) / 2.5 * np.exp(-x * dec) * np.minimum(1, x / .0015) * a   # 동전 짤랑
    def buzz(d, a): x = T(d); return np.sign(np.sin(2 * np.pi * 150 * x)) * (.6 + .4 * np.sin(2 * np.pi * 300 * x)) * np.convolve(rng.standard_normal(len(x)), np.ones(30) / 30, "same") * 0 + np.sin(2 * np.pi * 155 * x) * (np.sin(2 * np.pi * 300 * x) > -.2) * np.minimum(1, x / .01) * np.minimum(1, (d - x) / .02) * a
    # A: 휴대폰 진동(부르르 2번) + 금화가 상자에 우르르 쏟아짐(짤랑이 겹침)
    for t0 in (.05, .9, 1.75): add(t0, buzz(.45, .16))
    t = .2
    while t < LA - .1:
        add(t, coin(rng.uniform(1700, 3200), rng.uniform(.10, .24), 30)); t += rng.uniform(.03, .09)
    # B: 상자 들고 종종걸음(톡톡) → 바니가 앞발을 들자 '탁' 멈춤 + 낮은 '둥'
    for k in range(6): x = T(.08); add(LA + .1 + k * .26, np.sin(2 * np.pi * 120 * x) * np.exp(-x * 40) * .35)
    x = T(.06); add(LA + 1.75, rng.standard_normal(len(x)) * np.exp(-x * 90) * .5)
    x = T(.6); add(LA + 1.78, np.sin(2 * np.pi * (95 * x - 30 * x ** 2)) * np.exp(-x * 6) * .5)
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
