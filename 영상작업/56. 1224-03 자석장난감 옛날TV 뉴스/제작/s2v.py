# -*- coding: utf-8 -*-
"""앵커 입 모양 맞추기 (Wan2.2-S2V, 공식 ComfyUI 예제 20스텝·cfg 6 그대로, LoRA 없음).
run.py s2v.py cut            → 깨끗한 목소리에서 컷별 구간을 _build/s_<이름>.wav 로 자름 + s2v.json
run.py s2v.py gen 개수 이름… → 후보v2/<이름>_NN.mp4 (16fps, 0번 프레임 = s2v.json 의 t0)"""
import sys, os, json, random, shutil, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); N = 77; DUR = N / 16
P = ("A solemn 1980s television news anchor man in a brown tweed suit and large glasses sits at a wooden desk and speaks clearly and distinctly straight to the camera. "
     "His lips move precisely with every word, his mouth closes firmly in every pause. Head and shoulders move only slightly, hands stay folded on the desk. Realistic film footage. Locked-off camera on a tripod, no zoom.")
NEG = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走，牙齿模糊，镜头移动"
def cut():
    import build as b
    C = dict(v1=(0, b.P0), v2=(b.P1, b.A2), v3=(b.ST[6], b.A5), v4=(b.TC, b.CL), v5=(b.ST[10], b.ST[11]), v6=(b.LAST, b.OFF + .16)); sr = 24000; full = np.zeros(int((b.TOTAL + 6) * sr)); S = {}
    for l in b.LN: a, r = sf.read(os.path.join(H, "_build", "l%d.wav" % l["i"])); assert r == sr; i = int(l["start"] * sr); full[i:i + len(a)] += a
    for n, (a, z) in C.items():
        t0 = round(a - min(.3, (DUR - (z - a)) / 2), 3); q = np.zeros(int(DUR * sr)); s = int(round(t0 * sr)); k = max(0, -s); q[k:] = full[max(0, s):max(0, s) + len(q) - k]
        e = int((z + .3 - t0) * sr); q[e:] = 0; q = q / np.abs(q).max() * .8; sf.write(os.path.join(H, "_build", "s_%s.wav" % n), q, sr); S[n] = dict(t0=t0, a=round(a, 3), z=round(z, 3)); print(n, S[n], "컷 %.2f초" % (z - a))
    q = np.zeros(int(DUR * sr)); p = .3; LN = {}                                      # 짧은 컷 셋(v2·v4·v6)은 한 클립 x 에 이어 담아 한 번에 뽑음
    for n in ("v2", "v4", "v6"):
        a, z = S[n]["a"], S[n]["z"]; s = full[int(a * sr):int((z + .1) * sr)]; q[int(p * sr):int(p * sr) + len(s)] = s; S[n].update(t0=round(a - p, 4), src="x"); print(n, "x 안 %.2f~%.2f" % (p, p + z - a)); p += z - a + .4
    assert p - .4 < DUR - .1, p; sf.write(os.path.join(H, "_build", "s_x.wav"), q / np.abs(q).max() * .8, sr)
    S["x"] = dict(t0=0., a=.3, z=round(p - .4, 3))
    json.dump(S, open(os.path.join(H, "s2v.json"), "w"), indent=1)
LEN = dict(v3=49) if not os.environ.get("FULL") else {}
def graph(n, s):
    L = lambda c, **i: dict(class_type=c, inputs=i)
    return dict(unet=L("UNETLoader", unet_name="wan2.2_s2v_14B_fp8_scaled.safetensors", weight_dtype="default"), sh=L("ModelSamplingSD3", model=["unet", 0], shift=8.0),
        clip=L("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"), pos=L("CLIPTextEncode", clip=["clip", 0], text=P), neg=L("CLIPTextEncode", clip=["clip", 0], text=NEG),
        vae=L("VAELoader", vae_name="wan_2.1_vae.safetensors"), ael=L("AudioEncoderLoader", audio_encoder_name="wav2vec2_large_english_fp16.safetensors"), au=L("LoadAudio", audio=gen.upload(os.path.join(H, "_build", "s_%s.wav" % n))),
        ae=L("AudioEncoderEncode", audio_encoder=["ael", 0], audio=["au", 0]), im=L("LoadImage", image=gen.upload(os.path.join(H, "그림", "anchor.png"))),
        s2v=L("WanSoundImageToVideo", positive=["pos", 0], negative=["neg", 0], vae=["vae", 0], audio_encoder_output=["ae", 0], ref_image=["im", 0], width=640, height=1136, length=LEN.get(n, N), batch_size=1),
        ks=L("KSampler", model=["sh", 0], positive=["s2v", 0], negative=["s2v", 1], latent_image=["s2v", 2], seed=s, steps=20, cfg=6.0, sampler_name="uni_pc", scheduler="simple", denoise=1.0),
        lc=L("LatentCut", samples=["ks", 0], dim="t", index=0, amount=1), lj=L("LatentConcat", samples1=["lc", 0], samples2=["ks", 0], dim="t"), dec=L("VAEDecode", samples=["lj", 0], vae=["vae", 0]),
        fr=L("ImageFromBatch", image=["dec", 0], batch_index=4, length=4096),                                 # 첫 잠재칸을 겹쳐 풀었으므로 4장 버리면 0번 = 소리 0초
        cv=L("CreateVideo", images=["fr", 0], fps=16.0), save=L("SaveVideo", video=["cv", 0], filename_prefix="lumivani/1224-03s/" + n, format="auto", codec="auto"))
if sys.argv[1] == "cut": cut()
else:                                                                  # 한꺼번에 대기열에 넣고 차례로 받음
    from concurrent.futures import ThreadPoolExecutor
    def go(n):
        s = random.randrange(2**48); fs, sec = gen.run(graph(n, s)); d = gen.unused(os.path.join(H, "후보v2"), n, ".mp4"); shutil.copy2(fs[0], d); print(os.path.basename(d), "%.0f초 seed=%d" % (sec, s), flush=True)
    import time
    with ThreadPoolExecutor(12) as ex:
        for n in sys.argv[3:] * int(sys.argv[2]): ex.submit(go, n); time.sleep(3)
