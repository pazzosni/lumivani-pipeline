# -*- coding: utf-8 -*-
r"""1216-01 훅 — Wan 클립 A+B를 30fps로 잇고(원래 장면 그대로), 효과음을 합성해 hook_클립\hook_wan.mp4 로
사용: python.exe -X utf8 run.py make_hook_1216.py"""
import os, subprocess, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "후보"); O = os.path.join(H, "hook_클립"); os.makedirs(O, exist_ok=True)
A, B = "1216-01_hA_02.mp4", "1216-01_hB_01.mp4"
LA, LB = 4.6, 2.8; SR = 48000; TAP = .45                     # A·B 쓰는 길이(초), 버튼 누르는 순간
MI = "fps=30"                                                # minterpolate는 얼굴·앞발에 잔상이 생겨 쓰지 않음

def sound():
    rng = np.random.default_rng(1216); o = np.zeros(int((LA + LB) * SR))
    def add(t, s): i = int(t * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    T = lambda d: np.arange(int(d * SR)) / SR
    def tone(f, d, dec, a): x = T(d); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); return np.convolve(rng.standard_normal(len(x)), np.ones(14) / 14, "same") * np.sin(np.pi * x / d) ** 2 * a
    def bell(a):                                                                                                  # 썰매 방울 '짤랑'
        x = T(.28); return sum(np.sin(2 * np.pi * f * x + p) for f, p in ((4200, 0), (5310, 1), (6470, 2), (7350, .5))) / 4 * np.exp(-x * 17) * np.minimum(1, x / .002) * a
    for i in range(int(LA / .23)): add(.02 + i * .23, bell(.16 if i % 4 == 0 else .10 if i % 2 == 0 else .065))    # A 동안 은은하게 깔림
    for t in (2.95, 3.35, 3.75, 4.15): add(t, swish(.2, .3))                                                      # 신나서 흔드는 몸짓
    x = T(.1); add(TAP, np.sin(2 * np.pi * (900 * x - 2500 * x ** 2)) * np.exp(-x * 45) * .5)                     # 톡
    for i, f in enumerate((784, 988, 1175, 1568)): add(TAP + .16 + i * .09, tone(f, .5, 7, .2))                   # 신나는 차임
    add(2.35, swish(.45, .35))                                                                                    # 벌떡 일어남
    for i, f in enumerate((1047, 1319, 1568, 2093)): add(2.75 + i * .08, tone(f, .4, 9, .13))
    x = T(.45); add(LA, np.sin(2 * np.pi * (130 * x - 70 * x ** 2)) * np.exp(-x * 9) * .45)                       # 장면 바뀜 '둥'
    t, gap, n = LA + .12, .46, 0
    while t < LA + LB - .35:                                                                                      # 점점 빨라지는 알림
        f = 1320 * 2 ** (min(n, 14) / 24); add(t, tone(f, .35, 12, .2)); add(t + .055, tone(f * 1.335, .35, 12, .15)); t += gap; gap = max(.1, gap * .82); n += 1
    for k in (1.1, .55): x = T(.42); add(LA + LB - k, np.tanh(2.5 * np.sin(2 * np.pi * 185 * x)) * np.sin(np.pi * x / .42) ** .5 * .2)   # 낮은 경고음 2번
    o *= .8 / np.abs(o).max(); p = os.path.join(O, "hook_sfx.wav")
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
    return p

if __name__ == "__main__":
    s = sound(); out = os.path.join(O, "hook_wan.mp4")
    f = ";".join(f"[{i}:v]setpts={K}*PTS,{MI},tpad=stop_mode=clone:stop_duration=1,trim=0:{L},setpts=PTS-STARTPTS,setsar=1[v{i}]" for i, L, K in ((0, LA, 1), (1, LB, 1.17)))   # B는 살짝 느리게: 눈 크게 뜬 앞 2.4초만
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(C, A), "-i", os.path.join(C, B), "-i", s, "-filter_complex", f + ";[v0][v1]concat=n=2:v=1[v]", "-map", "[v]", "-map", "2:a",
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", str(LA + LB), out], check=True); print("OK", out)
