# -*- coding: utf-8 -*-
"""채널 프로필사진 후보 10종 (2026-12-19). Qwen-Image-Edit 2511 + Lightning LoRA (둘 다 Apache-2.0).
참고 그림: 캐릭터시트 루미·바니 3D 시트. 실행: make_profiles.py [-n 2]"""
import os, sys, random, shutil, argparse
sys.path.insert(0, r"H:\LUMIVANI\comfyui")
import gen

OUT = os.path.dirname(os.path.abspath(__file__))
HEAD = ("Stylized 3D animated feature film character portrait for a round social media profile picture. "
        "The cat from image 1 is Lumi: an anthropomorphic orange tabby cat with big round amber eyes, a white muzzle, "
        "white chest and white paws, wearing a teal knitted scarf. The rabbit from image 2 is Bani: an anthropomorphic "
        "cream-colored rabbit with long upright pink-lined ears, big round brown eyes, soft pink cheeks and a mustard-yellow "
        "knitted scarf. Keep both characters' exact same faces, fur colors, proportions and scarves as in the reference "
        "images, same soft 3D animated style with fluffy fur.")
TAIL = ("Square 1:1 composition, both faces large and centered so the picture still reads clearly when cropped to a small "
        "circle, nothing important near the corners. Clean simple background, soft studio lighting. Small rounded furry "
        "mitten-like paws, never human fingers. No readable text, no letters, no numbers, no logos, no watermark, no people.")
SCENES = {
 "01_볼맞대기": "Bust-up shot: Lumi and Bani press their cheeks together and smile warmly at the camera, both heads tilted toward each other. Background: smooth pastel gradient from teal on the left to warm yellow on the right.",
 "02_동그란창문": "Lumi and Bani peek out together through a round wooden window frame, paws resting on the sill, curious happy faces. Background inside the window: soft cream wall, warm light. The round window frames their faces.",
 "03_돋보기": "Bust-up shot: Lumi holds a big round magnifying glass in one rounded paw in front of his face so one amber eye looks huge and playful through the lens; Bani leans in beside him, giggling. Background: plain soft mint green.",
 "04_동그란안경": "Bust-up shot: Lumi wears small round gold glasses and looks smart and confident, Bani wears matching round glasses and gives a cheerful smile; both stand in front of a soft blurred bookshelf with warm light. Friendly professor vibe.",
 "05_전구아이디어": "Bust-up shot, lower bodies out of frame: Lumi and Bani look up in delight at a small glowing light bulb floating between their heads, warm golden light on their faces, tiny sparkles. Background: deep navy blue, simple and dark so the faces pop.",
 "06_뉴스앵커": "Lumi and Bani sit side by side behind a small rounded news desk like friendly TV news anchors, each holding a tiny blank sheet of paper, smiling at the camera. Background: soft blurred blue studio light with bokeh, no screens with text.",
 "07_폰에서튀어나옴": "Lumi and Bani lean out of a giant smartphone frame toward the viewer, heads and front paws coming out of the screen in 3D, excited happy faces. The phone screen behind them is a plain blank white glow. Background: solid warm yellow.",
 "08_하이파이브": "Bust-up shot, lower bodies out of frame: Lumi and Bani do a cheerful high five with their rounded furry paws between their faces, eyes sparkling, big open smiles. Small colorful confetti. Background: plain soft coral pink.",
 "09_이불속": "Lumi and Bani peek out from under one cozy knitted blanket together, only their heads, ears and front paws visible, sleepy happy smiles, Bani's long ears poking out. Background: soft warm beige.",
 "10_원형배지": "Bust-up shot: Lumi in front, Bani right behind his shoulder with her long ears rising above, both smiling at the camera, framed inside a clean circular badge with a thin teal and yellow ring, small white stars around. Background inside the circle: soft sky blue.",
}

ap = argparse.ArgumentParser(); ap.add_argument("-n", type=int, default=2); ap.add_argument("--only")
ap.add_argument("--quality", action="store_true"); ap.add_argument("--charlora", type=float, default=0.0)
ap.add_argument("--out"); a = ap.parse_args()
if a.out: OUT = a.out; os.makedirs(OUT, exist_ok=True)
gen.CHARLORA = a.charlora
gen.use_3d(); gen.ensure_server()
for name, scene in SCENES.items():
    if a.only and not any(name.startswith(x) for x in a.only.split(",")): continue
    for i in range(a.n):
        seed = random.randrange(2**48)
        gen.CHARLORA = 0.0
        g = gen.build_edit("both", "x", seed, "quality" if a.quality else "fast", 1024, 1024, "lumivani/profile1219/" + name[:2])
        gen.CHARLORA = 0.0
        g["positive"]["inputs"]["prompt"] = " ".join([HEAD, "Scene: " + scene, TAIL])
        if a.charlora: gen.CHARLORA = a.charlora; gen.add_charlora(g, "both")
        files, sec = gen.run(g)
        for f in files:
            dst = gen.unused(OUT, name, ".png"); shutil.copy2(f, dst)
            print("완료", dst, "%.1f초" % sec, "seed=%d" % seed, flush=True)
