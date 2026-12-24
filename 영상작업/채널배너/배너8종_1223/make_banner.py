# -*- coding: utf-8 -*-
"""채널 배너 새 8종 (2026-12-23) 그림 후보 뽑기. Qwen-Image-Edit 2511 + 루미·바니 LoRA v1. 결과: 후보\\이름_NN.png
사용: python_embeded\\python.exe -X utf8 make_banner.py --dry            (프롬프트만 출력, ComfyUI 에 닿지 않음)
      python_embeded\\python.exe -X utf8 make_banner.py --go --only 01 -n 3   (그래픽카드 사용. '생성 시작' 지시를 받은 뒤에만)"""
import os, sys, json, time, random, shutil, argparse
sys.path.insert(0, r"H:\LUMIVANI\comfyui")
import gen
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "후보")
SCENES = json.load(open(os.path.join(HERE, "scenes.json"), encoding="utf-8"))
LUMI = ("Lumi: an anthropomorphic orange tabby cat with big round amber eyes, a white muzzle, white chest and white paws, "
        "wearing a teal knitted scarf")
BANI = ("Bani: an anthropomorphic cream-colored rabbit with long upright pink-lined ears, big round brown eyes and a "
        "mustard-yellow knitted scarf")
KEEP = "exact same face, fur colors, proportions and scarf as in the reference image, same soft 3D animated style."
HEAD = {
 "both": "Wide cinematic shot from a stylized 3D animated feature film. The cat from image 1 is " + LUMI + ". The rabbit from image 2 is " + BANI +
         ", about 0.9 times the cat's height. Keep for each character the " + KEEP,
 "lumi": "Cinematic shot from a stylized 3D animated feature film. The cat from image 1 is " + LUMI + ". Keep the " + KEEP,
 "bani": "Cinematic shot from a stylized 3D animated feature film. The rabbit from image 1 is " + BANI + ". Keep the " + KEEP}
COMMON = ("Each character has exactly two arms, two legs and one tail, small rounded furry mitten-like paws, never human fingers. Mouth closed. "
          "The action must be readable at a glance. No readable text, no letters, no numbers, no logos, no brand marks, no watermark, no people, "
          "no border, no frame, no character sheet layout.")
TAIL = {
 "both": "Framing: camera far away, both characters are small, at about the same height in the picture, one near the left side and one near the right side, "
         "very far apart, doing different things and looking in different directions, not posing for the camera. Exactly one cat and one rabbit. " + COMMON,
 "lumi": "Framing: camera far away, the whole character and its props are small in the exact center with large empty scenery on all four sides. Exactly one cat, no other animals. " + COMMON,
 "bani": "Framing: camera far away, the whole character and its props are small in the exact center with large empty scenery on all four sides. Exactly one rabbit, no other animals. " + COMMON}
NEG = ("text, letters, numbers, logo, brand, watermark, open mouth, teeth, tongue, human hands, fingers, extra tail, extra legs, extra paws, "
       "two cats, two rabbits, standing side by side, posing, looking at viewer, border, frame, blurry face")
def prompt(s): return " ".join([HEAD[s["who"]], "Scene: " + s["scene"], TAIL[s["who"]]])
def submit(batch):
    ids = {}
    for name, seed, g in batch:
        ids[gen.api("/prompt", {"prompt": g, "client_id": "lumivani-banner1223"}, timeout=300)["prompt_id"]] = (name, seed)
    while ids:
        time.sleep(2)
        for pid in list(ids):
            try: h = gen.api("/history/" + pid, timeout=60).get(pid)
            except OSError: continue
            if not h: continue
            name, seed = ids.pop(pid); st = h["status"]
            if st["status_str"] != "success": print("실패", name, json.dumps(st["messages"][-1], ensure_ascii=False)[:600], flush=True); continue
            for o in h["outputs"].values():
                for f in o.get("images", []):
                    dst = gen.unused(OUT, name, ".png"); shutil.copy2(os.path.join(gen.OUTROOT, f["subfolder"], f["filename"]), dst)
                    line = "done %s seed=%d" % (os.path.basename(dst), seed); print(line, flush=True)
                    open(os.path.join(HERE, "기록.txt"), "a", encoding="utf-8").write(line + "\n")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); ap.add_argument("--go", action="store_true")
    ap.add_argument("--fast", action="store_true"); ap.add_argument("--only"); ap.add_argument("-n", type=int, default=3); ap.add_argument("--lora", type=float, default=1.0); ap.add_argument("--steps", type=int, default=25); a = ap.parse_args()
    todo = {k: v for k, v in SCENES.items() if not a.only or any(k.startswith(x) for x in a.only.split(","))}
    if not a.go:
        for k, s in todo.items(): print("[%s] %s %s\n%s\n" % (k, s["who"], s["size"], prompt(s)))
        print("%d개. 뽑으려면 --go" % len(todo)); sys.exit()
    gen.use_3d(); gen.ensure_server(); os.makedirs(OUT, exist_ok=True); batch = []
    for k, s in todo.items():
        for _ in range(a.n):
            seed = random.randrange(2**48); gen.CHARLORA = 0.0
            g = gen.build_edit(s["who"], "x", seed, "fast" if a.fast else "quality", *s["size"], "lumivani/banner1223/" + k[:3])
            g["positive"]["inputs"]["prompt"] = prompt(s); 
            if not a.fast: g["negative"]["inputs"]["prompt"] = NEG; g["sampler"]["inputs"]["steps"] = a.steps
            gen.CHARLORA = a.lora; gen.add_charlora(g, s["who"]); batch.append((k, seed, g))
    submit(batch)
