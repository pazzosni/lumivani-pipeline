import json
K=" Everything else stays exactly the same. No text."
def E(n,refs,k,p,l=[]): return dict(name=n,refs=refs,n=k,lora=l,prompt=p)
D="flat deadpan face: upper eyelids lowered halfway over her eyes, straight eyebrows, mouth a short straight line"
o=[
E("q1",["후보/p1_01.png","set.png"],5,"Edit image 1. Replace the metal box on the floor with the round gray trash can from image 2, with the steel tube heater with the black cap and black cord standing upright in it. The cat gazes longingly at the heater."+K),
E("q9",["tap.png","후보/p11_04.png"],6,"The bathroom wall and tap from image 1. The cream rabbit with the mustard yellow scarf from image 2 stands on the right beside the bathtub, large in the frame, upper body visible, her right front paw rests on top of the red knob. "+D+", looking at the camera. Hot water pours from the chrome spout in the middle and white steam rises from the bathtub. The blue knob on the left. Small smooth rounded furry paw. No text."),
E("q6",["후보/p5_04.png","후보/p11_04.png"],6,"Edit image 1. The cream rabbit with the mustard yellow scarf from image 2 now stands on the left side, about as tall as the cat, facing the cat, "+D+". She holds the electric plug in one paw and pulls the black cord tight in a straight horizontal line from the cat's chest to her paw. The cat leans backward away from her toward the bathtub, resisting, startled wide eyes. The black heater cap still sticks up behind his head. The whole picture is zoomed out a little so both are fully visible. Same bathroom with the bathtub right behind the cat, blue and red knob on the wall. No trash can. No text."),
]
json.dump(o,open("b4.json","w",encoding="utf8"),indent=1)
