# -*- coding: utf-8 -*-
"""채널 배너 8종 (2026-12-22). 캐릭터 LoRA + Qwen-Image-Edit 2511. 1664x928 로 뽑고 export_banner.py 로 키우고 자른다.
사용: python_embeded\\python.exe -X utf8 make_banner.py --only 01 -n 3 [--fast]"""
import os, sys, random, shutil, argparse, json, time
sys.path.insert(0, r"H:\LUMIVANI\comfyui")
import gen
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "후보")
HEAD = ("Ultra-wide cinematic establishing shot from a stylized 3D animated feature film, used as a channel banner background. "
        "The cat from image 1 is Lumi: an anthropomorphic orange tabby cat with big round amber eyes, a white muzzle, white chest and "
        "white paws, wearing a teal knitted scarf. The rabbit from image 2 is Bani: an anthropomorphic cream-colored rabbit with long "
        "upright pink-lined ears, big round brown eyes and a mustard-yellow knitted scarf, about 0.9 times the cat's height. Keep both "
        "characters' exact same faces, fur colors, proportions and scarves as in the reference images, same soft 3D animated style.")
TAIL = ("Framing: camera far away, the two characters are small in the picture, side by side close together in the exact center of the frame, "
        "their heads at the vertical middle of the picture. Huge empty scenery above their ears, below them, and far to the left and right. "
        "Both face the viewer with gentle closed-mouth smiles. Exactly one cat and one rabbit. Each has exactly two arms, two legs and one tail, "
        "small rounded furry mitten-like paws, never human fingers. No readable text, no letters, no numbers, no logos, no watermark, no people, "
        "no border, no frame. Wide 16:9 composition filling the whole picture, no character sheet layout.")
NEG = ("text, letters, numbers, symbols, printed keycaps, logo, watermark, open mouth, teeth, tongue, human hands, fingers, extra tail, "
       "extra legs, extra paws, two cats, two rabbits, border, frame, blurry face")
def submit(batch, out):
    """[(이름, 시드, 그래프)] 를 한꺼번에 대기열에 넣고 끝나는 대로 저장."""
    ids = {}
    for name, seed, g in batch:
        ids[gen.api("/prompt", {"prompt": g, "client_id": "lumivani-banner"}, timeout=300)["prompt_id"]] = (name, seed)
    t0 = time.time()
    while ids:
        time.sleep(2)
        for pid in list(ids):
            try: h = gen.api("/history/" + pid, timeout=60).get(pid)
            except OSError: continue
            if not h: continue
            name, seed = ids.pop(pid); st = h["status"]
            if st["status_str"] != "success": print("실패", name, json.dumps(st["messages"][-1], ensure_ascii=False)[:600], flush=True); continue
            ts = {m[0]: m[1].get("timestamp") for m in st["messages"]}
            for o in h["outputs"].values():
                for f in o.get("images", []):
                    dst = gen.unused(out, name, ".png"); shutil.copy2(os.path.join(gen.OUTROOT, f["subfolder"], f["filename"]), dst)
                    line = "done %s %.1fs seed=%d" % (os.path.basename(dst), (ts["execution_success"] - ts["execution_start"]) / 1000, seed)
                    print(line, flush=True); open(os.path.join(HERE, "기록.txt"), "a", encoding="utf-8").write(line + "\n")
SCENES = json.load(open(os.path.join(HERE, "scenes.json"), encoding="utf-8"))
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("-n", type=int, default=3); ap.add_argument("--only"); ap.add_argument("--fast", action="store_true")
    ap.add_argument("--lora", type=float, default=1.0); ap.add_argument("--tag", default=""); ap.add_argument("--steps", type=int, default=25); a = ap.parse_args()
    gen.use_3d(); gen.ensure_server(); os.makedirs(OUT, exist_ok=True)
    batch = []   # 한꺼번에 걸어 모델 다시 불러오기를 줄인다
    for name, scene in SCENES.items():
        if a.only and not any(name.startswith(x) for x in a.only.split(",")): continue
        for i in range(a.n):
            seed = random.randrange(2**48); gen.CHARLORA = 0.0
            g = gen.build_edit("both", "x", seed, "fast" if a.fast else "quality", 1664, 928, "lumivani/banner1222/" + name[:2])
            g["positive"]["inputs"]["prompt"] = " ".join([HEAD, "Scene: " + scene, TAIL])
            if not a.fast: g["negative"]["inputs"]["prompt"] = NEG; g["sampler"]["inputs"]["steps"] = a.steps
            gen.CHARLORA = a.lora; gen.add_charlora(g, "both")
            batch.append((name + a.tag, seed, g))
    submit(batch, OUT)
