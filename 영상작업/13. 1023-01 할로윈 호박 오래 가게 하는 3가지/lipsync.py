# -*- coding: utf-8 -*-
"""바니 입 맞추기(립싱크) — build_1019.py에서 불러 씀.
원리: 바니 원본 프레임마다 분홍 코 위치를 찾고, 그 아래 입 부분을 '실제 바니 입 4단계'(다문 입 → 크게 벌린 입) 중
     나레이션 소리 크기에 맞는 것으로 바꿔 붙임(테두리는 부드럽게, 털 밝기는 주변에 맞춤)."""
import os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

# 입 모양 4단계: (클립, 프레임 번호) — 2026-10-20 원본 확인
MOUTH_SRC = [("b3", 100), ("b1", 31), ("b1", 54), ("b1", 74)]
BOX = (-100, -8, 100, 182)         # 코 중심 기준 입 패치(원본 해상도)
MASK = (-88, 22, 88, 168)         # 실제로 바꾸는 타원 영역(코는 안 건드림)

def iter_frames(path):
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = 1920 * 1080 * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)

def find_nose(a):
    """분홍 코: 얼굴 높이(귀 아래)에서 작은 분홍 덩어리 중 가장 위쪽. 없으면 None(옆으로 돈 프레임)."""
    y0, x0 = 680, 250
    sub = a[y0:1150, x0:850].astype(int); r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    pink = (r > 195) & (r - g > 55) & (b > 120) & (g < 185)
    lab, n = ndimage.label(pink)
    best = None
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == k).sum())
        if 300 < area < 6000:
            cy, cx = ndimage.center_of_mass(lab == k)
            if best is None or cy < best[0]: best = (cy, cx, area)
    if best is None: return None
    return (best[1] + x0, best[0] + y0, best[2])

def scan(path, cache):
    if os.path.exists(cache): return [tuple(x) if x else None for x in json.load(open(cache))]
    res = [find_nose(a) for a in iter_frames(path)]
    json.dump(res, open(cache, "w")); return res

def sprites(clip_path, noses):
    out = []
    for name, idx in MOUTH_SRC:
        for i, a in enumerate(iter_frames(clip_path(name))):
            if i == idx:
                nx, ny, area = noses[name][idx]
                x0, y0, x1, y1 = int(nx + BOX[0]), int(ny + BOX[1]), int(nx + BOX[2]), int(ny + BOX[3])
                out.append((a[y0:y1, x0:x1].copy(), area)); break
    return out

def make_mask(w, h, s):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse(((MASK[0] - BOX[0]) * s, (MASK[1] - BOX[1]) * s, (MASK[2] - BOX[0]) * s, (MASK[3] - BOX[1]) * s), fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(float(max(1.0, 9 * s)))), np.float32)[..., None] / 255

class Mouth:
    def __init__(self, sprite_list, scale):
        self.sp = sprite_list; self.s = float(scale); self.cache = {}
    def get(self, level, k):
        key = (level, round(k, 2))
        if key not in self.cache:
            arr, _ = self.sp[level]
            s = self.s * k
            w, h = max(4, int(round(arr.shape[1] * s))), max(4, int(round(arr.shape[0] * s)))
            im = np.asarray(Image.fromarray(arr).resize((w, h), Image.Resampling.LANCZOS), np.float32)
            self.cache[key] = (im, make_mask(w, h, s))
        return self.cache[key]
    def paste(self, rgba, nose, level, k):
        """rgba: 축소된 바니 프레임(배열, 수정됨). nose: 축소 좌표의 코 중심."""
        im, m = self.get(level, k)
        h, w = im.shape[:2]
        x0 = int(round(nose[0] + BOX[0] * self.s * k)); y0 = int(round(nose[1] + BOX[1] * self.s * k))
        if x0 < 0 or y0 < 0 or x0 + w > rgba.shape[1] or y0 + h > rgba.shape[0]: return
        dst = rgba[y0:y0 + h, x0:x0 + w, :3].astype(np.float32)
        ring = (m[..., 0] > 0.02) & (m[..., 0] < 0.35)
        src = im + (dst[ring].mean(0) - im[ring].mean(0)) if ring.sum() > 10 else im   # 털 밝기 맞춤
        rgba[y0:y0 + h, x0:x0 + w, :3] = np.clip(src * m + dst * (1 - m), 0, 255).astype(np.uint8)

def levels_from_audio(track, sr, fps, n_frames, lines):
    """프레임마다 입 단계(0~3): 대사 구간 밖은 0, 안에서는 소리 크기(약간 앞당겨)로."""
    win = int(0.045 * sr)
    env = np.sqrt(np.convolve(track ** 2, np.ones(win) / win, mode="same"))
    sp = np.concatenate([env[int(l["start"] * sr): int((l["start"] + l["dur"]) * sr)] for l in lines])
    ref = np.percentile(sp, 90) + 1e-9
    lv = np.zeros(n_frames, np.int8)
    for f in range(n_frames):
        t = f / fps + 0.03
        if not any(l["start"] - 0.02 <= t <= l["start"] + l["dur"] for l in lines): continue
        e = env[min(len(env) - 1, int(t * sr))] / ref
        lv[f] = 0 if e < 0.12 else 1 if e < 0.40 else 2 if e < 0.75 else 3
    # 한 프레임짜리 튐 줄이기
    for f in range(1, n_frames - 1):
        if lv[f - 1] == lv[f + 1] and abs(int(lv[f]) - int(lv[f - 1])) == 1: lv[f] = lv[f - 1]
    return lv
