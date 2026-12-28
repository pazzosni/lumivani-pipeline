# -*- coding: utf-8 -*-
"""E: 원본 앞유리의 하늘 반사를 차 안 그림 위에 겹치고(조수석 쪽은 진하게, 운전석 쪽은 옅게), 전조등 빛을 더한다. python 유리합치기.py 후보/E_06.png 후보/E_합침.png"""
import cv2, numpy as np, sys
rd = lambda f: cv2.imdecode(np.fromfile(f, np.uint8), 1).astype(np.float32)
F = rd("../기준차/수정/앞_2.png"); I = rd(sys.argv[1]); H, W = F.shape[:2]
X, Y = np.meshgrid(np.arange(W), np.arange(H)); s = np.clip((X - 440 + (Y - 760) * -.35) / 110, 0, 1); s = s * s * (3 - 2 * s)
r = (.93 - .70 * s)[..., None]                              # 원본 반사의 세기
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([(214,803),(300,752),(375,713),(430,705),(560,707),(642,721),(651,734),(634,824),(400,820),(330,826)])], 255)
m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.
o = F * (1 - m) + (I * (1 - r) + F * r) * m
wip = (F.max(2, keepdims=True) < 70) & (Y[..., None] > 795); o = np.where(wip, F, o)      # 와이퍼는 원본 그대로
lm = np.zeros((H, W), np.uint8)                             # 전조등 자리와 빛 번짐은 변신 영상(comp2.py)과 같은 방식
for p in ([(440,929),(455,912),(491,898),(545,884),(575,880),(583,883),(560,910),(524,951),(472,956)], [(122,908),(132,893),(122,872),(107,859),(99,860),(68,917),(86,928)]): cv2.fillPoly(lm, [np.array(p)], 255)
lm = cv2.GaussianBlur(lm, (0, 0), 1.5)[..., None] / 255.
o = o + cv2.GaussianBlur(F * (lm * (F.max(2, keepdims=True) > 215)), (0, 0), 13)[...] * 1.5 * .35
cv2.imencode(".png", np.clip(o, 0, 255).astype(np.uint8))[1].tofile(sys.argv[2])
