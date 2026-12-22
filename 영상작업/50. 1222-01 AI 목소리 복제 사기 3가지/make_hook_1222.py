# -*- coding: utf-8 -*-
r"""1222-01 훅 — Wan 클립 hA(빨간 휴대폰이 울리고 루미가 저금통을 붙잡고 허둥, 옆에 당근 든 진짜 바니)+hB(휴대폰에 대고 끄덕이며 금화를 내미는 루미)를 30fps로 잇고 효과음을 합성해 hook_클립\hook_wan.mp4 로. 글자·말 없음(말풍선은 build_1222.py hook)
사용: python.exe -X utf8 run.py make_hook_1222.py"""
import os, subprocess, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "후보v2"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
# (파일, 시작 초, 쓰는 길이, 당겨 보기(배율, x, y)) — 얼굴 검사를 통과한 구간만 씀(1221-01_훅검사.txt)
CUTS = [("v_hO1_01.mp4", 0.0, 3.0, None), ("v_hO2_01.mp4", 0.0, 3.4, None)]   # 훅 v2(사무실) — 검수 뒤 통과한 번호로 바꿈
# 훅 v1(집, 1221과 비슷해 교체): [("v_hA2_01.mp4", 0.0, 3.0, None), ("v_hB2_02.mp4", 0.9, 3.4, None)]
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
    rng = np.random.default_rng(1222); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def coin(f, a, dec=26): x = T(.22); return sum(w * np.sin(2 * np.pi * f * k * x + p) for k, w, p in ((1, 1, 0), (1.51, .7, 1), (2.37, .5, 2), (3.12, .3, .5))) / 2.5 * np.exp(-x * dec) * np.minimum(1, x / .0015) * a   # 동전 짤랑
    def buzz(d, a): x = T(d); return np.sign(np.sin(2 * np.pi * 150 * x)) * (.6 + .4 * np.sin(2 * np.pi * 300 * x)) * np.convolve(rng.standard_normal(len(x)), np.ones(30) / 30, "same") * 0 + np.sin(2 * np.pi * 155 * x) * (np.sin(2 * np.pi * 300 * x) > -.2) * np.minimum(1, x / .01) * np.minimum(1, (d - x) / .02) * a
    def key(a): x = T(.04); return np.convolve(rng.standard_normal(len(x)), np.ones(3) / 3, "same") * np.exp(-x * 160) * a + np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 220) * a * .5   # 키보드 '탁'
    def swish(d, a): x = T(d); return np.convolve(rng.standard_normal(len(x)), np.ones(8) / 8, "same") * np.sin(np.pi * x / d) ** 2 * a
    # A: 사무실 키보드 타닥타닥 → 책상 위 휴대폰 진동(부르르 3번)
    t = 0.0
    while t < .55: add(t, key(rng.uniform(.10, .18))); t += rng.uniform(.06, .12)
    for t0 in (.05, .9, 1.75): add(t0, buzz(.45, .16))
    # B: 다급한 끄덕임 '톡톡' + 지갑에서 카드 '스윽·딸깍'
    for k in range(3): x = T(.07); add(LA + .4 + k * .45, np.sin(2 * np.pi * 140 * x) * np.exp(-x * 40) * .25)
    add(LA + 1.9, swish(.28, .16)); x = T(.05); add(LA + 2.18, np.sin(2 * np.pi * 2600 * x) * np.exp(-x * 120) * .25)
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
