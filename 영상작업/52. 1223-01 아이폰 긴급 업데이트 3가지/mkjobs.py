# -*- coding: utf-8 -*-
"""영상 작업표 만들기: python mkjobs.py 이름,이름 [출력.json] — 프롬프트는 여기서만 고침"""
import json, sys
T = " Quick, snappy, real-time speed. Stylized 3D animated cartoon film. Keep the exact same cute cartoon faces, fur, scarf and proportions as the first frame. Big round glossy cartoon eyes stay wide open the whole time, no squinting, no blinking, no winking, closed mouth, no teeth. Face stays toward the camera. Steady camera, no zoom. No text."
E = "，扔东西，松手，点头，眯眼，半闭的眼睛，眼皮下垂，眨眼，闭眼，斗鸡眼，低头，转身"
J = {
 "hA": ("h1", None, 17, "The black shadow hand inside the giant phone slams hard against the cracked glass twice, bang bang, the giant phone shakes and new cracks spread. The orange cat holds the phone and is jolted by each hit."),
 "hB": ("h1", "h2", 17, "In half a second the glass screen explodes outward, sharp shards fly at the camera, the huge black smoky shadow hand shoots out of the phone toward the camera, and the orange cat jumps back with both paws up, shocked."),
 "hC": ("h3", None, 25, "The big black smoky shadow hand yanks the teal scarf to the right in quick hard tugs. The orange cat is jerked toward it and pulls back hard to the left with both paws, leaning back. Glass shards fall."),
 "hA2": ("h1", None, 17, "The black shadow hand inside the giant phone slams hard against the cracked glass twice, bang bang, the giant phone shakes. The orange cat pushes against the phone with both paws, frightened, worried eyebrows, tight closed mouth turned down, no smile."),
 "hB2": ("h1", "h2", 17, "In half a second the glass screen explodes outward, sharp shards fly at the camera, the huge black smoky shadow hand shoots out of the phone toward the camera. The orange cat steps back to the left with both paws up, his feet stay near the ground, frightened face sharp and clear, tight closed mouth."),
 "hC2": ("h3", None, 21, "Right away the big black smoky shadow hand yanks the teal scarf hard to the right, one violent tug, then another. The orange cat is jerked to the right with each tug and pulls back with both paws holding the scarf. Both paws stay on the scarf at his chest. Frightened, tight closed mouth."),
 "n1": ("n1", None, 45, "Both heads stay almost still and both faces keep looking straight at the camera the whole time. The orange cat quickly shakes the phone in his paws up and down twice as if showing it is urgent. The rabbit quickly pats the table twice with her paw, worried."),
 "n1b": ("n1", None, 37, "Both heads stay almost still and upright, apart from each other, and both faces keep looking straight at the camera the whole time. The rabbit keeps patting the table with one paw again and again without stopping, quick pat pat pat pat until the end, worried, her other paw rests on the table. The orange cat keeps shaking the phone in his paws up and down quickly without stopping."),
 "n2": ("n2", None, 41, "The rabbit quickly taps the open golden padlock with her paw twice, tap tap, and looks at the camera with a serious face."),
 "n2b": ("n2", None, 45, "The head stays almost still and the face keeps looking straight at the camera the whole time. The rabbit quickly taps the table next to the phone with her round furry paw three times, tap tap tap, serious face."),
 "t1": ("t1", None, 49, "The orange cat quickly taps the hidden phone screen three times with his round furry paw, tap tap tap."),
 "t1b": ("t1", None, 45, "The head stays almost still and the face keeps looking straight at the camera the whole time. The orange cat quickly taps the hidden phone screen once, then quickly raises that round furry paw up beside his cheek in a happy cheer. The phone stays in his other paw."),
 "t2": ("t2", None, 37, "The head stays almost still and the face keeps looking straight at the camera the whole time. The rabbit holds the yellow phone firmly in one paw the whole time. Her other paw stays a closed round soft mitten, like a fluffy ball, and keeps bumping the hidden phone screen again and again without stopping, bouncing up and down clearly, bump bump bump bump, until the end. The phone stays in place."),
 "t2b": ("t2", None, 29, "The head stays almost still and the face keeps looking straight at the camera the whole time. The rabbit holds the yellow phone with both paws and quickly lifts it up a little toward her chest, proud. The phone stays in her paws."),
 "t3": ("t3", None, 45, "Both heads stay almost still and both faces keep looking straight at the camera the whole time, ears stay upright. The rabbit quickly pushes her raised open paw toward the camera twice like a stop sign. The orange cat quickly pulls the phone close to his chest, worried."),
 "t3b": ("t3", None, 37, "Both heads stay almost still and both faces keep looking straight at the camera the whole time. The orange cat quickly lowers the phone onto the table and lets go. The rabbit keeps her raised paw up like a stop sign and pushes it forward quickly once."),
 "m1": ("m1", None, 41, "Both heads stay almost still and both faces keep looking straight at the camera the whole time. Both worried. The orange cat quickly pats his cheeks with both paws, the rabbit quickly brings one paw down and taps the table next to the red phone twice."),
 "cta": ("cta", None, 37, "Both heads stay almost still and both faces keep looking straight at the camera the whole time, both mouths stay firmly closed. The orange cat waves his raised round furry paw left and right quickly, two waves per second, the phone stays at his chest. The rabbit quickly pats her two front paws together softly at her chest, lips closed."),
 "ctb": ("cta", None, 45, "Both heads stay almost still and both faces keep looking straight at the camera the whole time. The orange cat keeps waving his raised round furry paw quickly. The rabbit quickly raises one round furry paw and waves it too."),
}
o = []
for n in sys.argv[1].split(","):
    a, b, f, p = J[n]; d = dict(name=n, a=f"1223-01_{a}.png", p=p + T, neg=E + ("，微笑，笑容，开心，张嘴，长手臂，手臂变形，脸部模糊" if n[0] == "h" else "，张嘴，露齿，尖牙，獠牙，大笑，跳跃" if n[:2] == "ct" else "，手指，食指，指点，人手，伸出手指" if n[:2] == "t2" else "，靠在一起，拥抱，交叉双臂，歪头，微笑" if n == "n1b" else ""), f=f, mode="mix", vl=1, cfgh=5)
    if b: d["b"] = f"1223-01_{b}.png"
    o.append(d)
json.dump(o, open(sys.argv[2] if len(sys.argv) > 2 else "_build/jobs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
