# -*- coding: utf-8 -*-
r"""1218-01 「의자가 바로 옆에 있는데」 v4 조립 (2026-12-19, 사용자 피드백 반영) — 대사 없는 루미·바니 꽁트
v4: 모든 클립을 0.125초 간격으로 다시 검수(몸 방향 뒤집힘·늘어남·순간이동·표정·동작) → 조건 어긋난 클립은 다시 뽑음(1218-01_영상선택.txt 조건표)
구성: a1 발견 → a2 Attempt 1 까치발 → a4 Attempt 2 이어서 기어오르다 미끄러짐 → x4 Attempt 3 뒷모습 점프·매달림·미끄러짐
      → c1 바니 한숨·구석 의자 쳐다봄(의자 테두리 빛남 깜빡 5번) → c2 의자 끌고 옴 → c3 의자 올라섬 → c4 통 꺼내 안음 → c5 내려와 나감(루미 눈으로 따라감)
      → g 루미가 그제야 의자 올라가 봄 = 텅 빔, 마지막 "..."
      바니 과정 c1~c5·g는 앞 클립 마지막 프레임에서 이어 뽑음. 16fps → 32fps 보간 후 30fps 재생(K=32/30)
소리: BGM 없음(사용자 요청) — 효과음만 + 끝 귀뚜라미, 최종 -15 LUFS
사용: D:\AI\ComfyUI_windows_portable\python_embeded\python.exe -X utf8 run.py build_1218.py [preview 시각,시각…]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final")
EP = "1218-01"; W, H, FPS, SR = 1080, 1920, 30, 48000
FB = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf"); FXB = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
EMO = r"C:\Windows\Fonts\seguiemj.ttf"
LUFS = -15.0
# (클립, 원본 시작 초, 쓰는 길이 초) — 1218-01_영상선택.txt 구간
CLIPS = __CLIPS__
S0 = {c: s for c, s, _ in CLIPS}
SP = __SP__                                   # v6 템포: 클립별 재생 배율 (원본 16fps = 실제 속도 기준, 1.3~1.6배)
FZ = __FZ__                                   # 클립 끝을 멈춰 두는 초(마지막 "..." 동안)
NF = {c: round((L / SP[c] + FZ.get(c, 0)) * FPS) for c, _, L in CLIPS}
ST = {}; _f = 0
for c, _, _ in CLIPS: ST[c] = _f / FPS; _f += NF[c]
TOTAL = _f / FPS
def T(c, s): return ST[c] + (s - S0[c]) / SP[c]  # 클립 c의 원본 s초 → 영상 시각
def END(c): return ST[c] + NF[c] / FPS

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

