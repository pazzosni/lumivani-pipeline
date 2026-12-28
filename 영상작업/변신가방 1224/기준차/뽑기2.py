# -*- coding: utf-8 -*-
"""기준 차 뽑기 (LoRA·공통 문장 없음). python 뽑기.py 시드시작 [이름,이름] [z,q]"""
import sys, os, json, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
D = os.path.dirname(os.path.abspath(__file__))
A = "Unretouched documentary photograph, overcast soft daylight, 35mm lens, a real Lamborghini Aventador LP700-4 coupe in dark metallic grey paint, "
Z = " accurate production car proportions, crisp panel gaps, clear coat reflections, real glass with visible interior, detailed headlights, brake discs behind the wheels, smooth plain painted nose panel, plain black wheel centre caps, clean dry ground, empty blank white license plate, deserted scene"
P = {"앞": (1, "parked at the kerb of an ordinary modern airport departures entrance, front three-quarter view from low eye level, whole car in frame with space around it,"),
     "옆": (0, "parked on plain concrete, photographed exactly side-on at 90 degrees, pure lateral profile, only the two left-side wheels visible, whole car in frame,"),
     "뒤": (0, "parked on plain concrete, rear three-quarter view, whole car in frame,"),
     "문": (1, "at the airport departures entrance, front three-quarter view, only the one door nearest the camera is raised upward as a scissor door, the opposite door is fully closed, whole car in frame with space around it,")}
if os.path.exists(os.path.join(D, "문장수정.json")): P.update(json.load(open(os.path.join(D, "문장수정.json"), encoding="utf-8")))
def N(t, **i): return {"class_type": t, "inputs": i}
def qwen(p, s, w, h, px):   # Qwen Image 2512 품질판 (번개 LoRA 없이 50스텝, cfg 4)
    return {"u": N("UNETLoader", unet_name="qwen_image_2512_fp8_e4m3fn.safetensors", weight_dtype="default"),
            "c": N("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image", device="default"),
            "v": N("VAELoader", vae_name="qwen_image_vae.safetensors"), "m": N("ModelSamplingAuraFlow", model=["u", 0], shift=3.1),
            "p": N("CLIPTextEncode", clip=["c", 0], text=p),
            "n": N("CLIPTextEncode", clip=["c", 0], text="low resolution, blurry, deformed wheels, extra wheels, toy car, 3d render, cgi, illustration, oversaturated, waxy, text, lettering, script, logo, emblem, badge, crest, watermark, dust cloud, smoke, cropped car, both doors open"),
            "l": N("EmptySD3LatentImage", width=w, height=h, batch_size=1),
            "k": N("KSampler", model=["m", 0], positive=["p", 0], negative=["n", 0], latent_image=["l", 0], seed=s, steps=50, cfg=4.0, sampler_name="euler", scheduler="simple", denoise=1.0),
            "d": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["d", 0], filename_prefix=px)}
gen.ensure_server(); s0 = int(sys.argv[1]); names = sys.argv[2].split(",") if len(sys.argv) > 2 else list(P)
for m in (sys.argv[3] if len(sys.argv) > 3 else "z,q").split(","):
    for name in names:
        tall, mid = P[name]; p = A + mid + Z; w, h = (1088, 1920) if m == "z" else (928, 1664)
        if not tall: w, h = h, w
        for s in (s0, s0 + 1):
            px = "lumivani/basecar/" + m
            try:
                fs, sec = gen.run((gen.build_bg if m == "z" else qwen)(p, s, w, h, px))
                for f in fs:
                    d = gen.unused(D, {"z": "Z2", "q": "Q2"}[m] + "_" + name, ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, s, flush=True)
                    open(os.path.join(D, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({"file": os.path.basename(d), "seed": s, "size": [w, h], "p": p, "sec": round(sec)}, ensure_ascii=False) + "\n")
            except Exception as e: print("실패", m, name, s, e, flush=True)
