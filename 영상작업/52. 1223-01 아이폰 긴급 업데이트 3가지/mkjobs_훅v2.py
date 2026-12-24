# -*- coding: utf-8 -*-
"""훅 v2 영상 작업표: python mkjobs_훅v2.py 이름[:번호열],... 출력.json — 번호마다 자체 LoRA 세기가 다름"""
import json, sys
T = " Fast, violent, panicked, real-time speed. Dark suspense thriller, stylized 3D animated film. Keep the same terrified face, fur and teal scarf as the first frame. Eyes stay wide open and huge with fear, no blinking. Mouth is a small dark round open shape of fear, no teeth, no fangs. Pitch-black background, harsh red light. No text."
N = "，微笑，笑容，开心，大笑，放松，平静，牙齿，尖牙，獠牙，眯眼，半闭的眼睛，眨眼，闭眼，脸部模糊，手臂变形，多余的手指，站着不动"
J = {
 "k1": ("k1", 17, "The hooded figure inside the broken red phone violently yanks the teal scarf toward the phone twice, two brutal hard jerks. The orange cat is dragged to the right with each jerk, his feet skid across the floor, he leans back and pulls with both front paws, struggling desperately. The clawed black hand keeps gripping the scarf."),
 "k2": ("k2", 17, "The huge black hood with glowing red eyes lunges down and forward over the cat from behind, getting bigger very fast, the clawed hand jerks the scarf. The orange cat trembles violently all over, shaking with terror, staring at the camera."),
 "k3": ("k3", 17, "In half a second the giant black clawed hand lunges straight into the camera, growing huge until palm and claws cover the picture. Sharp glass shards fly fast past the camera. The orange cat is flung and swings by his scarf, kicking his legs in panic."),
 "k4": ("k4", 25, "The long black arm violently drags the orange cat backward away from the camera into the broken red phone in fast hard jerks. The whole cat slides back across the floor and gets smaller and farther away. He claws desperately toward the camera with his front paw, scraping the floor, reaching for help. Camera stays fixed."),
}
V = {1: 1.0, 2: .5, 3: .7, 4: 0, 5: .5, 6: .8}
o = []
for r in range(1, 7):
    for x in sys.argv[1].split(","):
        n, _, ks = x.partition(":")
        if str(r) not in (ks or "123"): continue
        a, f, p = J[n]; o.append(dict(name=f"{n}v{r}", a=f"1223-01_{a}.png", p=p + T, neg=N, f=f, mode="mix", vl=V[r], cfgh=5))
json.dump(o, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(o))
