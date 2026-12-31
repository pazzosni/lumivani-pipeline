import json
K=" Everything else stays exactly the same. No text."
o=[dict(name="r6b",refs=["후보/r6_03.png"],n=5,lora=[],prompt="Edit image 1. There is only one plug: the one in the rabbit's paw. Remove the second plug and the cord that hang down the middle of the cat's white chest, plain white fur there. The cord of the plug in the paw runs in one tight straight diagonal line up to the cat's teal scarf and disappears under it. No cord on the floor."+K),
dict(name="r6c",refs=["그림/s5a.png"],n=5,lora=[],prompt="Edit image 1. The black cord and plug are pulled to the left: a small round cream-white furry rabbit paw reaching in from the left edge holds the plug, and the cord runs in one tight straight diagonal line from under the teal scarf to that paw. Nothing hangs on the cat's white chest any more. The cat's huge shocked eyes look down to the left at the paw."+K)]
json.dump(o,open("b6.json","w",encoding="utf8"),indent=1)
T=" Real-time everyday speed, natural brisk acting. Stylized 3D animated cartoon film. Keep the exact same cute cartoon faces, fur, scarves and proportions as the first frame, mouths closed, no teeth. The bathroom, the blue knob and the red knob stay the same. Locked-off steady camera, no zoom. No text."
def V(n,a,f,p,b=None,**k): return dict(name=n,a=f"그림/{a}.png",f=f,mode="mix",vl=1,cfgh=5,p=p+T,**({"b":f"그림/{b}.png"} if b else {}),**k)
E="，眯眼，闭眼，眼皮下垂"
v=[
V("s1","s1",41,"The orange cat shivers from the cold with quick little trembles and leans a little closer to the heater in the trash can, staring at it with big longing eyes. The cream rabbit stands calmly and turns her eyes to him. The heater and the trash can do not move.",neg=E),
V("s2","s2",33,"Close-up. The orange cat shivers with quick small trembles, his whiskers and ears quiver, his eyebrows rise in the middle, he looks pleadingly at the camera with big round eyes.",neg=E),
V("s3","s3",37,"The orange cat pulls the steel tube heater straight up out of the trash can with both paws in one quick careful move while his eyes glance sideways toward the rabbit behind him. The rabbit stands with her back turned and does not move. The heater keeps its shape."),
V("s4","s4a",37,"The cream rabbit looks down, freezes, then quickly lifts her head and turns her very wide eyes to the right in disbelief.",b="s4b",neg=E),
V("s5","s5a",41,"The orange cat stands stiff with both arms behind his back and the black heater cap sticking up behind his head. His eyes roll up and away to the upper right, pretending innocence. The black plug hanging on his chest swings gently from side to side like a necktie.",b="s5b",neg=E),
V("s7","s7a",33,"The orange cat falls backward into the bathtub behind him and plunges in headfirst. A huge splash of water and ice cubes bursts up. Only his two hind feet and his tail stick up out of the water. Fast, sudden, slapstick.",b="s7b",fall=1),
V("s8","s8",41,"The soaked orange cat sits completely still in the ice water with the ice cube on his head, staring at the camera with an empty resigned look. Water drips from his chin. He blinks once. The ice cubes bob gently."),
V("s9","s9",37,"The cream rabbit keeps her paw on the red knob and stares at the camera with a flat deadpan look, unmoving, one short blink. Hot water runs from the spout and white steam rises from the bathtub."),
V("s10","s10",41,"The orange cat sits frozen in shock in the bathtub, both eyes stay very wide open, staring blankly at the camera. White steam drifts up around him, warm water trickles down from the spout onto the ice cube on his head. Only his eyes move: they slide up toward the red knob and back.",neg=E),
V("s11","s11",37,"The cream rabbit stands beside the trash can with the heater in it and stares at the camera with a flat deadpan look, then blinks once. The heater and the trash can do not move."),
]
json.dump(v,open("v1.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
