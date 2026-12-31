# -*- coding: utf-8 -*-
"""이미 나온 그림을 바탕으로 얼굴만 고쳐 그리기 (1231-02에서 쓴 방식). LoRA 없이, 'Edit image 1.' 문장."""
import os, sys, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
from PIL import Image, ImageDraw
B = r"H:\AI\output\comedy_base_1231"; O = B + r"\3차"; os.makedirs(O, exist_ok=True)
K = " Everything else stays exactly the same. No text."
J = [("shock", ["2차/deadA_s1231_L05_fast.png"], "Edit image 1. The rabbit's very wide round eyes look down to the left edge of the picture, eyebrows raised high in disbelief, mouth a tiny straight closed line."),
 ("dead", ["2차/deadA_s1231_L05_fast.png"], "Edit image 1. The rabbit looks straight at the camera with a flat deadpan face: upper eyelids lowered halfway over her eyes, straight eyebrows, mouth a short straight horizontal line, not smiling."),
 ("poker", ["1_poker_s1231_L07.png"], "Edit image 1. The cat's eyes look up and far away to the upper left, avoiding eye contact, pretending innocence, prim tiny closed-mouth smile."),
 ("carrot", ["3_snowed_s1231_L10.png"], "Edit image 1. A big orange carrot is stuck on the cat's nose like a snowman nose, pointing at the camera. Upper eyelids lowered halfway, flat straight closed mouth, resigned."),
 ("carrotpaw", ["3_snowed_s1231_L10.png", "2차/deadA_s1231_L05_fast.png"], "Edit image 1. The cream furry front leg of the rabbit from image 2 reaches in from the right edge of the picture, only the leg is visible, its small round furry paw pushes a big orange carrot onto the cat's nose like a snowman nose. The cat's eyes stare at the carrot."),
 ("freeze", ["1_poker_s1232_L07.png"], "Edit image 1. A plain white snowman without a nose, as tall as the cat, stands right beside the cat on the left. The cat stands stiff like a statue, both arms stretched straight out to the sides like snowman stick arms, eyes looking up and away.")]
gen.ensure_server(); im = Image.new("RGB", (6 * 330, 2 * 600), "white"); d = ImageDraw.Draw(im)
for c, (n, refs, p) in enumerate(J):
    for r, s in enumerate((1231, 1232)):
        dst = os.path.join(O, "%s_s%d.png" % (n, s))
        if not os.path.exists(dst):
            g = gen.load("qwen_edit_api.json")
            for k, f in enumerate(refs, 1):
                u = gen.upload(os.path.join(B, f)); nm = "image%d" % k
                if k == 1: g[nm]["inputs"]["image"] = u
                else:
                    g[nm] = {"class_type": "LoadImage", "inputs": {"image": u}}
                    for q in ("positive", "negative"): g[q]["inputs"][nm] = [nm, 0]
            g["positive"]["inputs"]["prompt"] = p + K; g["sampler"]["inputs"]["seed"] = s
            g["save"]["inputs"]["filename_prefix"] = "lumivani/comedy_base/3_" + n
            fs, sec = gen.run(g); shutil.copy2(fs[0], dst); print(n, s, "%.1f초" % sec, flush=True)
        im.paste(Image.open(dst).convert("RGB").resize((326, 570)), (c * 330, r * 600 + 22)); d.text((c * 330 + 6, r * 600 + 5), "%s %d" % (n, s), fill="black")
im.save(O + r"\비교.jpg", quality=88)
