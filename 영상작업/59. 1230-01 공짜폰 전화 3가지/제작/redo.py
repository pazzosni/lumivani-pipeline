# 12/30 재검수에서 다시 뽑을 것. redo.py pics → 후보/n2b_*, n5b_*   그 뒤 고른 그림을 그림/에 두고 retake.py jobs8.json
import sys, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보"); gen.ensure_server()
END = " Real documentary footage, natural available light, muted natural colors, unretouched video frame, true-to-life materials. Vertical picture. No text, no letters, no numbers, no logo anywhere."
N2 = "View from slightly above onto a plain wooden kitchen table. Three black smartphones lie flat side by side in a neat row in the middle of the picture, screens off, each one the size of a hand. Behind each phone stands one small closed plain white phone box, about the same size as the phone. Nothing else on the table. Soft window light from the left."
N5 = "Add round tortoiseshell eyeglasses to the woman in the purple cardigan. Make her look about seventy years old, with short silver hair and natural wrinkles. The reporter has a serious, attentive face and is not smiling. Keep everything else exactly the same: clothes, pose, microphone, camera, house, snow and lighting. Photorealistic. No text."
def out(g, n):
    fs, sec = gen.run(g); d = gen.unused(OUT, n, ".png"); shutil.copy2(fs[0], d); print(os.path.basename(d), "%.0f초" % sec, flush=True)
for i in range(6): out(gen.build_bg(N2 + END, random.randrange(2**48), 864, 1536, "lumivani/1230-01/n2b"), "n2b")
for i in range(4):
    g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(os.path.join(H, "그림", "n5.png")); g["positive"]["inputs"]["prompt"] = N5; g["latent"]["inputs"].update(width=768, height=1360); g["sampler"]["inputs"]["seed"] = random.randrange(2**48); g["save"]["inputs"]["filename_prefix"] = "lumivani/1230-01/n5b"; out(g, "n5b")
