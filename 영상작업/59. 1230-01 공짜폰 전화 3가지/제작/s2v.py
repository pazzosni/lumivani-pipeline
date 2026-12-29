# -*- coding: utf-8 -*-
"""앵커 입 맞추기 (Wan2.2-S2V, 20스텝 cfg6). run.py s2v.py cut | gen 개수 이름…  → 후보v2/<이름>_NN.mp4 (16fps, 0번 = s2v.json t0)"""
import sys, os, json, random, shutil, time
import numpy as np, soundfile as sf
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); N = 77; DUR = N / 16
P = ("A serious female television news anchor in a navy blazer sits at a news desk and speaks clearly and naturally straight to the camera. Her lips move precisely with every word, her mouth closes in every pause. "
     "Small natural head movements and blinks, hands stay on the desk. Realistic broadcast footage, true skin texture. Locked-off camera on a tripod, no zoom.")
NEG = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走，牙齿模糊，镜头移动"
C = json.load(open(os.path.join(H, "cuts.json"), encoding="utf-8"))["anchor"]          # 이름: [컷 시작, 컷 끝]
def cut():
    T = json.load(open(os.path.join(H, "timeline.json"), encoding="utf-8")); sr = 24000; full = np.zeros(int((T["total"] + 6) * sr)); S = {}
    for l in T["lines"]: a, r = sf.read(os.path.join(H, "_build", "l%d.wav" % l["i"])); assert r == sr; i = int(l["start"] * sr); full[i:i + len(a)] += a
    def save(n, q): sf.write(os.path.join(H, "_build", "s_%s.wav" % n), q / np.abs(q).max() * .8, sr)
    for n in ("a1", "a3"):
        a, z = C[n]; p = min(.3, (DUR - (z - a)) / 2); q = np.zeros(int(DUR * sr)); s = full[int(a * sr):int(z * sr)]; q[int(p * sr):int(p * sr) + len(s)] = s; save(n, q); S[n] = dict(src=n, t0=round(a - p, 4))
    q = np.zeros(int(DUR * sr)); p = .3
    for n in ("a2", "a4"): a, z = C[n]; s = full[int(a * sr):int(z * sr)]; q[int(p * sr):int(p * sr) + len(s)] = s; S[n] = dict(src="x", t0=round(a - p, 4)); p += z - a + .4
    assert p - .4 < DUR, p; save("x", q); json.dump(S, open(os.path.join(H, "s2v.json"), "w"), indent=1); print(S)
def graph(n, s):
    L = lambda c, **i: dict(class_type=c, inputs=i)
    return dict(unet=L("UNETLoader", unet_name="wan2.2_s2v_14B_fp8_scaled.safetensors", weight_dtype="default"), sh=L("ModelSamplingSD3", model=["unet", 0], shift=8.0),
        clip=L("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default"), pos=L("CLIPTextEncode", clip=["clip", 0], text=P), neg=L("CLIPTextEncode", clip=["clip", 0], text=NEG),
        vae=L("VAELoader", vae_name="wan_2.1_vae.safetensors"), ael=L("AudioEncoderLoader", audio_encoder_name="wav2vec2_large_english_fp16.safetensors"), au=L("LoadAudio", audio=gen.upload(os.path.join(H, "_build", "s_%s.wav" % n))),
        ae=L("AudioEncoderEncode", audio_encoder=["ael", 0], audio=["au", 0]), im=L("LoadImage", image=gen.upload(os.path.join(H, "그림", "anchor.png"))),
        s2v=L("WanSoundImageToVideo", positive=["pos", 0], negative=["neg", 0], vae=["vae", 0], audio_encoder_output=["ae", 0], ref_image=["im", 0], width=720, height=1280, length=N, batch_size=1),
        ks=L("KSampler", model=["sh", 0], positive=["s2v", 0], negative=["s2v", 1], latent_image=["s2v", 2], seed=s, steps=20, cfg=6.0, sampler_name="uni_pc", scheduler="simple", denoise=1.0),
        lc=L("LatentCut", samples=["ks", 0], dim="t", index=0, amount=1), lj=L("LatentConcat", samples1=["lc", 0], samples2=["ks", 0], dim="t"), dec=L("VAEDecode", samples=["lj", 0], vae=["vae", 0]),
        fr=L("ImageFromBatch", image=["dec", 0], batch_index=4, length=4096), cv=L("CreateVideo", images=["fr", 0], fps=16.0), save=L("SaveVideo", video=["cv", 0], filename_prefix="lumivani/1230-01s/" + n, format="auto", codec="auto"))
if sys.argv[1] == "cut": cut()
else:
    for n in sys.argv[3:] * int(sys.argv[2]):
        s = random.randrange(2**48); fs, sec = gen.run(graph(n, s)); d = gen.unused(os.path.join(H, "후보v2"), n, ".mp4"); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d s2v" % (os.path.basename(d), sec, s); print(r, flush=True); open(os.path.join(H, "후보v2", "기록.txt"), "a", encoding="utf-8").write(r + "\n")
