# -*- coding: utf-8 -*-
r"""1216-01 훅(다시 뽑은 것) — Wan 클립 hC(누름)+hD(카드가 튀어나옴)를 30fps로 잇고 효과음을 합성해 hook_클립\hook_wan.mp4 로. 덧그림·글자 없음
사용: python.exe -X utf8 run.py make_hook_1216.py"""
import os, subprocess, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "후보"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
# (파일, 시작 초, 쓰는 길이, 당겨 보기) — 셋째는 같은 장면의 다른 후보를 당겨 본 컷: hD는 뒤쪽에서 놀란 표정이 풀려서 놀란 구간만 씀
CUTS = [("1216-01_hC_02.mp4", .25, 3.3, None), ("1216-01_hD_03.mp4", 0.0, 3.2, None), ("1216-01_hD_02.mp4", .8, 2.2, (1.25, .12, .12))]
LA = CUTS[0][2]; LB = CUTS[1][2] + CUTS[2][2]; SR = 48000; TAP = .53   # TAP = 앱을 누르는 순간(바로 뒤 화면이 바뀜)

# Wan 원본은 16fps라 그대로 30fps로 늘리면 같은 프레임이 반복돼 끊겨 보임 → 중간 프레임을 만들어 32fps로 올린 뒤,
# 프레임을 버리지 않고 30fps로 재생(6.7% 느리게). 원본은 후보 폴더에 그대로, 보간본은 hook_클립\보간_*.mp4
def smooth(name):
    out = os.path.join(O, "보간_" + name)
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(C, name), "-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB",
                        "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    return out

def sound():
    rng = np.random.default_rng(1216); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a, n=14): x = T(d); return np.convolve(rng.standard_normal(len(x)), np.ones(n) / n, "same") * np.sin(np.pi * x / d) ** 2 * a
    def bell(a): x = T(.28); return sum(np.sin(2 * np.pi * f * x + p) for f, p in ((4200, 0), (5310, 1), (6470, 2), (7350, .5))) / 4 * np.exp(-x * 17) * np.minimum(1, x / .002) * a
    for i in range(int(LA / .23)): add(.02 + i * .23, bell(.16 if i % 4 == 0 else .10 if i % 2 == 0 else .065))    # A: 은은한 썰매 방울
    x = T(.1); add(TAP, np.sin(2 * np.pi * (900 * x - 2500 * x ** 2)) * np.exp(-x * 45) * .6)                     # 톡
    for i, f in enumerate((784, 988, 1175, 1568, 2093)): add(TAP + .14 + i * .08, tone(f, .55, 7, .2))            # 반짝
    for t in (1.95, 2.35, 2.7): add(t, swish(.2, .3))                                                             # 신나서 폴짝
    x = T(.45); add(LA + CUTS[1][2], np.sin(2 * np.pi * (110 * x - 60 * x ** 2)) * np.exp(-x * 9) * .4)           # 당겨 보는 컷 '둥'
    x = T(.45); add(LA, np.sin(2 * np.pi * (130 * x - 70 * x ** 2)) * np.exp(-x * 9) * .5); add(LA, swish(.5, .6, 8))   # 화면에서 터져 나옴
    t, gap, n = LA + .2, .42, 0
    while t < LA + LB - .12:                                                                                      # 카드 '슉' + 알림, 점점 빨라짐
        add(t, swish(.16, .55, 6 + n % 4 * 4)); f = 1320 * 2 ** (min(n, 16) / 24)
        add(t + .05, tone(f, .3, 13, .17)); add(t + .1, tone(f * 1.335, .3, 13, .13)); t += gap; gap = max(.11, gap * .9); n += 1
    for k in (1.5, 1.0, .5): x = T(.4); add(LA + LB - k, np.tanh(2.5 * np.sin(2 * np.pi * 185 * x)) * np.sin(np.pi * x / .4) ** .5 * .2)   # 낮은 경고음 3번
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
