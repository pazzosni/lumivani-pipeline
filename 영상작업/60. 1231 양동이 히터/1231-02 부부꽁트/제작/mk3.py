import json
K=" Everything else stays exactly the same. No text."
def E(n,refs,k,p,l=[]): return dict(name=n,refs=refs,n=k,lora=l,prompt=p)
o=[
E("p5",["후보/k5_06.png"],4,"Edit image 1. The cat now has only one single black cord hanging from under his scarf down the middle of his white chest, ending in one single black two-prong electric plug, like a necktie. His eyes look up and away to the upper right, pretending innocence, prim tiny closed-mouth smile. The heater behind his head and the background stay the same."+K),
E("p5b",["후보/k5_02.png"],4,"Edit image 1. The cat now has only one single black cord hanging from under his scarf down the middle of his white chest, ending in one single black two-prong electric plug, like a necktie. His eyes look up and away to the upper right, pretending innocence, prim tiny closed-mouth smile."+K),
E("p1",["후보/k1b_01.png"],4,"Edit image 1. Remove the chrome pipe in front of the window. Remove the chrome tap that is half hidden behind the cat's cheek, only mint tiles there. Put one short chrome bath spout on the wall between the blue knob and the red knob. The rabbit's paw is empty and hangs down at her side. The cat's big round eyes gaze longingly at the heater, eyebrows raised."+K),
E("p3",["후보/k3_07.png"],4,"Edit image 1. The cat's eyes glance sideways to the left toward the rabbit behind him, sly and careful, narrowed eyelids, tiny naughty closed-mouth smile. He has pulled the heater halfway out of the trash can."+K),
E("p4b",["후보/k4a_01.png"],4,"Edit image 1. The rabbit's head is up now, her very wide round eyes look sideways to the right edge of the picture, eyebrows raised high in disbelief, mouth a tiny straight line."+K),
E("p9",["후보/k9_01.png","bani"],5,"Edit image 1. Replace the glove with the front leg of the rabbit from image 2: short cream-white fluffy fur, a small smooth round paw without fingers, no cuff, no sleeve, resting on the red knob."+K),
E("p11",["후보/k11_02.png"],5,"Edit image 1. Remove the open lid on the trash can. The rabbit looks straight at the camera with a flat deadpan face: upper eyelids lowered halfway over her eyes, straight eyebrows, mouth a short straight horizontal line, not smiling."+K),
E("p10",["후보/k8_04.png"],4,"Edit image 1. Hot water now pours from the chrome spout and soft white steam rises all around the cat. The ice cubes in the water are gone and the ice cube on his head has melted to a tiny one. He is frozen in shock: both eyes very wide open, small pupils, staring blankly straight at the camera, mouth a tiny straight line."+K),
]
json.dump(o,open("b3.json","w",encoding="utf8"),indent=1)
