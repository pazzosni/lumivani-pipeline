# -*- coding: utf-8 -*-
"""동그란 창문 주제 프로필 8종 (2026-12-22). 캐릭터 LoRA 1.0 + Qwen-Image-Edit 2511 품질판."""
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
TAIL = ("Square 1:1 composition. A round window frame is centered and fills most of the picture, both faces large inside it, "
        "only heads, shoulders and front paws visible, lower bodies hidden below the window sill. "
        "Small rounded furry mitten-like paws, never human fingers. No readable text, no letters, no numbers, no logos, no watermark, no people.")
SCENES = {
 "01_나무창_아침햇살": "A round wooden window in a cozy cream cottage wall. Lumi and Bani lean on the sill smiling at the viewer, warm golden morning sunlight from behind, a small pot of green leaves on the sill.",
 "02_배_둥근창": "A round brass ship porthole window on a white-painted ship wall. Lumi and Bani peek out happily, behind them a soft bright blue sea and sky.",
 "03_우주선_창": "A round spaceship porthole with a glowing teal rim. Lumi and Bani look out with wonder, behind them a deep navy starry space with a small yellow crescent moon.",
 "04_눈오는_겨울창": "A round wooden window with snow piled on the frame and a little frost at the edges. Lumi and Bani peek out cheerfully, soft snowflakes falling outside, warm orange light inside.",
 "05_꽃핀_봄창": "A round white window frame decorated with pink and yellow spring flowers and green vines. Lumi and Bani smile at the viewer, soft pastel pink background.",
 "06_밤_별빛창": "A round wooden window at night with a soft warm lamp glow inside. Lumi and Bani rest their chins on their paws on the sill, gentle sleepy smiles, deep blue night sky with tiny stars around the frame.",
 "07_노랑_청록_둥근창": "A clean modern round window with a thick rounded frame half teal on the left and half mustard yellow on the right, matching their scarves. Lumi on the teal side and Bani on the yellow side wave one rounded paw, big happy smiles. Plain light cream wall around.",
 "08_빗방울창": "A round window with clear raindrops on the glass edges, soft cool blue rainy day outside. Lumi and Bani peek out together under a tiny yellow umbrella, cozy and cheerful.",
}

ap = argparse.ArgumentParser(); ap.add_argument("-n", type=int, default=2); ap.add_argument("--only"); a = ap.parse_args()
gen.use_3d(); gen.ensure_server()
for name, scene in SCENES.items():
    if a.only and not any(name.startswith(x) for x in a.only.split(",")): continue
    for i in range(a.n):
        seed = random.randrange(2**48)
        gen.CHARLORA = 0.0
        g = gen.build_edit("both", "x", seed, "quality", 1024, 1024, "lumivani/profile1222/" + name[:2])
        g["positive"]["inputs"]["prompt"] = " ".join([HEAD, "Scene: " + scene, TAIL])
        gen.CHARLORA = 1.0; gen.add_charlora(g, "both")
        files, sec = gen.run(g)
        for f in files:
            dst = gen.unused(OUT, name, ".png"); shutil.copy2(f, dst)
            print("done", dst, "%.1fs" % sec, "seed=%d" % seed, flush=True)
