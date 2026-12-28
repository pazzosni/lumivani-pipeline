# -*- coding: utf-8 -*-
"""컷마다 '언제 무엇이 움직이는지'(원인과 결과)를 정하고 밑그림 프레임을 만든다.
python 움직임.py 컷 프레임들(예 0,20,80 또는 all) [나눔 몇번째]  -> _작업/컷/%03d.png"""
from 옮김 import *
import cv2
R0 = os.path.dirname(O); pa = lambda f: os.path.join(R0, f)
def ss(t, a, b): x = min(max((t - a) / (b - a), 0), 1); return x * x * x * (x * (6 * x - 15) + 10)
def reg(src, dst, out, mask=None, mode=cv2.MOTION_AFFINE):           # Qwen이 살짝 옮긴 그림을 원래 자리로 맞춘다
    a, b = [cv2.imdecode(np.fromfile(pa(f), np.uint8), 1) for f in (src, dst)]; a = cv2.resize(a, (b.shape[1], b.shape[0]), interpolation=3); g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, 6), (0, 0), 2)
    c, M = cv2.findTransformECC(g(b), g(a), np.eye(2, 3, dtype=np.float32), mode, (3, 200, 1e-6), mask, 5); print("맞춤", src, round(c, 4), M.round(3).tolist())
    cv2.imencode(".png", cv2.warpAffine(a, M, (b.shape[1], b.shape[0]), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))[1].tofile(pa(out))
def mix(out, base, other, m): Image.fromarray((base * (1 - m) + other * m).clip(0, 255).astype(np.uint8)).save(pa(out))
im = lambda f: np.array(Image.open(pa(f)).convert("RGB").resize((864, 1536), 3)).astype(float)
def soft(m, s=3): return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)[..., None]
class C4a:
    n = 81; cam = CAM["4a"]
    def pose(s, t): return P4(ss(t, 6, 40), ss(t, 43, 54), 0, .03, .08 * (1 - ss(t, 56, 76)))
    def prep(s):
        sc = s.pose(0); q = S(); q.o = [o for o in sc.o[:]]
        reg("그림/4a_p_02.png", "그림/4a_a_y_01.png", "그림/4a_p_맞춤.png"); ID = trace(bgonly(sc), s.cam, 864, 1536, None)[0].cpu().numpy(); mix("그림/4a_빈.png", im("그림/4a_p_맞춤.png"), im("그림/4a_bg_01.png"), soft(ID < 0, 1.5))
    def mover(s):
        sc = s.pose(0); q = P4(0, 0, 0, .03, .08); k = [i for i, o in enumerate(q.o)]; bare = S(); bare.o = []; far = T(0, 0, -500)
        nb = len(bgonly(q).o); c = S(); c.bg = False; cabin(c, 0, .03); nc = len(c.o)                      # 배경 + 객실만 남긴 자세(나머지는 아주 멀리)
        bare.o = [o if i < nb + nc else (o[0], o[1], o[2] + far, *o[3:]) for i, o in enumerate(q.o)]
        return Mover(s.cam, [("그림/4a_a_y_01.png", sc), ("그림/4a_e33_02.png", s.pose(80)), ("그림/4a_p_맞춤.png", bare)], "그림/4a_빈.png")
class C4b:
    old = property(lambda s: s.pose(80))
    n = 81; cam = CAM["4b"]
    def pose(s, t): u = ss(t, 4, 30); z = .62 * (1 - math.cos(math.pi / 2 * min(max((t - 22) / 66, 0), 1))) ; return P4(1, 1, z, .05 - .12 * u)
    def prep(s): pass
    def mover(s): return Mover(s.cam, [("그림/4b_a_y_03.png", P4(1, 1)), ("그림/4b_e33_02.png", s.old)], "그림/4b_bg_01.png")
class C6a:
    n = 81; cam = CAM["6a"]
    def pose(s, t): return P6(UP * ss(t, 0, 80) if t < 80 else UP)
    def prep(s): reg("그림/6a_p_01.png", "그림/6a_a_y_01.png", "그림/6a_p_맞춤.png")
    def mover(s): return Mover(s.cam, [("그림/6a_a_y_01.png", P6(0)), ("그림/6a_e33_02.png", s.pose(80))], "그림/6a_p_맞춤.png")
class C6b:
    n = 81; cam = CAM["6b"]
    def pose(s, t): return P6(UP - .3 * (1 - ss(t, -14, 26)), ss(t, 28, 56), ss(t, 59, 70))
    def prep(s): pass
    def mover(s): return Mover(s.cam, [("그림/6b_끝.png", s.pose(80)), ("그림/6b_a_y_01.png", P6(UP - .3))], "그림/6b_bg_03.png")
class C2:
    n = 81; cam = CAM["2"]
    def pose(s, t):
        z = .95 * (1 - ss(t, -22, 46)); hit = max(t - 46, 0) / 30; sq = -.05 + .11 * ss(t, 40, 52) - .05 * ss(t, 52, 62) + .02 * ss(t, 62, 72); return P2(z, sq)
    def prep(s): pass
    def mover(s): return Mover(s.cam, [("그림/c2_시작.png", P2(.95, -.05))], "그림/2_bg_03.png")
if __name__ == "__main__":
    k, fr = sys.argv[1:3]; c = globals()["C" + k](); d = pa("_작업/" + k); os.makedirs(d, exist_ok=True)
    if fr == "prep": c.prep(); sys.exit()
    L = list(range(c.n)) if fr == "all" else list(map(int, fr.split(",")));
    if len(sys.argv) > 3: a, b = map(int, sys.argv[3:5]); L = [f for f in L if f % a == b]
    M = c.mover(); lt = {}
    def light(t):
        if t not in lt: lt[t] = M.shade(c.pose(t))
        return lt[t]
    import time
    for f in L:
        t0 = time.time(); sc = c.pose(f); sc.t = f; g = f / 5; i = int(g); r = light(i * 5) * (1 - g + i) + (light(i * 5 + 5) if g > i else 0) * (g - i)
        r = torch.where(torch.isfinite(r), r, 1.); save(M.frame(sc, ratio=r), "_작업/%s/%03d.png" % (k, f)); print(k, f, "못 찾은 화소 %.3f" % M.miss, "%.1f초" % (time.time() - t0), flush=True)
