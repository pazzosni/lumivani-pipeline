# -*- coding: utf-8 -*-
"""
upscale2x.py — Flow 이미지(1024)를 AI(EDSR)로 2배(2048) 업스케일
1080x1920 영상에서 확대 장면도 선명하게 보이도록 조립 전에 한 번 실행.
메모리 절약을 위해 조각(타일)으로 나눠 처리하고 겹치는 부분은 부드럽게 이어 붙임.
사용법: python upscale2x.py 1007-01_base.png 1007-01_cut3.png ...  → 같은 이름으로 덮어씀(원본은 *_1k.png로 보관)
필요: pip install opencv-contrib-python, 같은 폴더에 EDSR_x2.pb
"""
import os, sys, time
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
TILE, PAD = 192, 12

def upscale(path, model):
    im = cv2.imread(path)
    h, w = im.shape[:2]
    out = np.zeros((h * 2, w * 2, 3), np.float32)
    wsum = np.zeros((h * 2, w * 2, 1), np.float32)
    for y in range(0, h, TILE):
        for x in range(0, w, TILE):
            y0, x0 = max(0, y - PAD), max(0, x - PAD)
            y1, x1 = min(h, y + TILE + PAD), min(w, x + TILE + PAD)
            up = model.upsample(im[y0:y1, x0:x1]).astype(np.float32)
            th, tw = up.shape[:2]
            # 가장자리로 갈수록 가중치를 줄여 이음새가 안 보이게
            wy = np.minimum(np.arange(th) + 1, np.arange(th)[::-1] + 1).astype(np.float32)
            wx = np.minimum(np.arange(tw) + 1, np.arange(tw)[::-1] + 1).astype(np.float32)
            wt = np.minimum(np.minimum(wy[:, None], wx[None, :]), PAD * 2)[..., None]
            out[y0 * 2:y1 * 2, x0 * 2:x1 * 2] += up * wt
            wsum[y0 * 2:y1 * 2, x0 * 2:x1 * 2] += wt
    return np.clip(out / wsum, 0, 255).astype(np.uint8)

def main(files):
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(os.path.join(HERE, "EDSR_x2.pb")); sr.setModel("edsr", 2)
    for f in files:
        src = cv2.imread(f)
        if src.shape[0] >= 2000:
            print(f"{f}: 이미 {src.shape[1]}px — 건너뜀"); continue
        t = time.time()
        big = upscale(f, sr)
        bak = f[:-4] + "_1k.png"
        if not os.path.exists(bak): os.replace(f, bak)
        cv2.imwrite(f, big)
        print(f"{f}: {src.shape[1]} → {big.shape[1]}px ({time.time() - t:.0f}s)")

if __name__ == "__main__":
    main(sys.argv[1:])
