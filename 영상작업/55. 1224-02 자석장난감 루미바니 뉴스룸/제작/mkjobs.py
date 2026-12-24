# -*- coding: utf-8 -*-
"""영상 작업표: python mkjobs.py 이름,이름 출력.json"""
import json, sys
T = " Quick, snappy, real-time speed. Stylized 3D animated cartoon film. Keep the exact same cute cartoon faces, fur, scarf, clothes and proportions as the first frame. Big round glossy cartoon eyes stay wide open the whole time, no blinking. Face stays toward the camera. Steady camera, no zoom. No text."
K = " Talking the whole time: the small mouth opens and closes quickly in tiny soft round shapes, no teeth visible."
E = "，扔东西，眯眼，半闭的眼睛，眼皮下垂，眨眼，闭眼，斗鸡眼，低头，转身，牙齿，尖牙，獠牙，人类手指"
J = {
 "k1": ("h1", None, 17, "The gift box shakes and jumps violently from side to side again and again, the lid bangs up and down with red light flashing out. The orange cat presses the lid down hard with both paws and is jolted by each bump, terrified."),
 "k2": ("h1", "h2", 17, "In a third of a second the gift box explodes open with a blast of red light, the lid flies up out of the picture, and the orange cat is thrown backwards into the air with both paws up."),
 "k2n": ("h1", None, 21, "In a third of a second the gift box explodes open with a blast of bright red light and confetti, the lid flies straight up out of the picture, and the orange cat is thrown backwards with both paws up beside his face, screaming in fright with a small round open mouth, no teeth."),
 "b1": ("sb", None, 49, "The rabbit news anchor speaks to the camera, quickly raises one paw to the side toward the big screen and then brings it back to her chest, small lively nods." + K),
 "b1b": ("sb", None, 45, "The rabbit news anchor speaks to the camera, quickly moves both paws up and down with each word, counting beats, small lively nods." + K),
 "b2": ("sb2", None, 45, "The rabbit news anchor speaks to the camera and quickly waves her raised paw toward the blank screen twice, small lively nods." + K),
 "b2s": ("sb2", None, 25, "The rabbit news anchor quickly lowers her raised paw to her chest and tilts her head a little, listening, mouth closed."),
 "l0": ("l1", None, 25, "The orange cat reporter holds the microphone and quickly nods once, ready, his free paw comes up to his chest, mouth closed."),
 "l1": ("l1", None, 33, "The orange cat reporter speaks into the microphone and quickly gestures with his free paw, palm up, small lively head moves." + K),
 "l2": ("l2", None, 53, "The orange cat speaks nervously for a moment, then suddenly jerks his head and shoulders back in fright, both open paws fly up beside his cheeks, shocked." + K),
 "b3": ("sb2", None, 45, "The rabbit news anchor speaks with a worried face and quickly shakes her raised paw at the blank screen, small head shakes." + K),
 "b3b": ("sb", None, 41, "The rabbit news anchor speaks firmly and quickly pushes one open paw toward the camera like a stop sign, then presses both paws together at her chest." + K),
 "l3": ("l3", None, 57, "The orange cat speaks, quickly moves the smartphone from the left over the toy in the gift box as if scanning it, and taps the box with his other paw twice. The phone stays in his paw." + K),
 "l4": ("l4", None, 25, "In half a second the orange cat slams the round lid down onto the metal can with both paws, bang, the can shakes, both paws stay pressed on the lid."),
 "l4b": ("l4", None, 25, "The orange cat speaks to the camera and shakes the lid in his paws up and down quickly, firm." + K),
 "l5": ("l5", None, 49, "The orange cat reporter speaks urgently into the microphone and quickly points at the bright glass doors twice with his other paw." + K),
 "b4": ("sb", None, 45, "The rabbit news anchor speaks seriously to the camera, quickly raises one paw up beside her face as a warning, then lowers it, small lively nods." + K),
 "b4b": ("sb2", None, 29, "The rabbit news anchor speaks and quickly pats the air toward the blank screen with her raised paw three times." + K),
 "c1": ("c", None, 37, "The rabbit speaks to the camera and quickly opens both paws to the sides. The orange cat nods quickly, his mouth closed." + K),
 "c2": ("c", None, 37, "The orange cat and the rabbit each quickly raise one round paw and wave left and right quickly at the camera, mouths closed, calm friendly faces."),
}
if __name__ == "__main__":
    o = []
    for n in sys.argv[1].split(","):
        a, b, f, p = J[n.split("@")[0]]; d = dict(name=n.split("@")[0], a=f"1224-02_{a}.png", p=p + T, neg=E, f=f, mode="mix", vl=1, cfgh=5)
        if b: d["b"] = f"1224-02_{b}.png"
        o.append(d)
    json.dump(o, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
