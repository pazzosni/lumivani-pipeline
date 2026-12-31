# -*- coding: utf-8 -*-
"""영상.json 을 만든다. 움직임 문장은 여기서만 고친다. (그림 문장은 t1~t12.json, 시드는 후보/기록.txt)"""
import json
V = "Stylized 3D animated cartoon film, real-time everyday speed. Same faces, fur, scarves and proportions as the first frame, big round glossy eyes, mouths closed. Steady locked camera, the snowy garden stays the same."
def v(n, f, p, b=1, **k):
    d = dict(name=n, a=f"그림/{n}{'a' if b else ''}.png", f=f, p=p, **k)
    if b: d["b"] = f"그림/{n}b.png"
    return d
# 뽑은 장을 30fps로 그대로 재생한다(16장이 0.5초). 컷마다 동작이 처음부터 끝까지 이어지게 쓴다
W = [
v("c1", 45, "The rabbit pats the snowman's head with her paw, gives a proud nod and puts her paw on her hip. The orange cat keeps staring at the snowman's carrot nose, his tail swishes.", 0),
v("c2", 41, "The orange cat's pupils dart to the right, his head turns after them, his eyelids lower into a sly look and his ears twitch.", neg="，单眼眨眼"),
v("c3", 49, "The orange cat grabs the snowman's orange carrot nose and pulls it out of the snow. The carrot turns out to be very long. He hugs the long carrot to his chest. The rabbit in the background keeps her back turned and walks away step by step.", neg="，兔子转身"),
v("c3c", 33, "The orange cat hugs the very long carrot, looks it up and down in surprise, then snaps his head to the right.", 0),
v("c4", 41, "The orange cat swings the long carrot up behind his head so that it stands upright between his ears, throws both arms straight out to the sides and freezes stiff like a snowman."),
v("c5", 37, "The rabbit turns her head from the right to the left, her ears swing along, she stops and her eyes grow wide and round.", neg="，脸部变形"),
v("c6", 25, "A small lump of snow crumbles out of the dark round hole in the snowman's face and falls down. The snowman does not move.", 0, vl=0),
v("c7", 45, "The orange cat stands stiff with both arms straight out and the carrot upright behind his head, wobbling slightly to keep his balance. His two pupils dart to the right corner of his eyes. His head stays facing the camera."),
v("c7c", 41, "The orange cat keeps his head still facing the camera. His pupils dart to the right, then back to the front, then to the right again. He swallows nervously, his ears twitch, mouth closed.", 0),
v("c8", 37, "The rabbit stares at the camera with half-lowered eyelids, blinks once and tilts her head a little to the side. Her face stays flat and unimpressed.", 0, neg="，睁大眼睛，微笑"),
v("c9", 33, "The cat rises on his toes and the carrot tip bumps the snowy branch. The branch shakes and lumps of snow slip off and fall.", 0),
v("c10", 41, "All the thick snow on the branch drops in one heavy avalanche straight down onto the orange cat, buries him and bursts into a big white cloud of powder snow that fills the left side of the picture. The snowman on the right stands still.", 0),
v("c11", 45, "Loose powder snow is still sliding down the heap. The cat inside the snow blinks once with a blank resigned stare, one ear flicks and a lump of snow drops off his head.", 0, neg="，微笑"),
v("c12", 49, "The rabbit pushes the carrot onto the cat's nose like a snowman's nose, lets go, and puts both paws on her hips. The cat stays still with a blank stare."),
v("c13", 45, "The rabbit gives two short proud nods with both paws on her hips. The cat's eyes look down at the carrot on his nose, then he blinks.", 0)]
A = {"c10": "그림/c4b.png", "c13": "그림/c12b.png", "c7c": "그림/c7c.png", "c3c": "그림/c3c.png"}
for w in W: w["a"] = A.get(w["name"], w["a"])
json.dump({"공통": V, "vlora": "lumivani_wan_v4_s1400", "neg": "小眼睛，眼睛变小，写实动物，说话，张大嘴，露出牙齿，牙龈，舌头，大笑，五官变形，脸部扭曲，人类手指，多余的尾巴，多余的爪子，多余的手臂，文字，字母，镜头移动，慢动作，缓慢，慢镜头，动作迟缓", "컷": W}, open("영상.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
