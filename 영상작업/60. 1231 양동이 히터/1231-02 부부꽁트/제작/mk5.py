import json
K=" Everything else stays exactly the same. No text."
def E(n,refs,k,p,l=[]): return dict(name=n,refs=refs,n=k,lora=l,prompt=p)
o=[
E("r6",["그림/s5a.png","후보/p11_04.png"],6,"Edit image 1. The cream furry front leg of the rabbit from image 2 reaches in from the left edge of the picture, only the leg is visible, its small round furry paw holds the black electric plug and pulls it to the left, so the black cord is stretched in a tight straight line from under the cat's scarf to the paw. The cat looks down at the paw and the plug with huge shocked eyes, eyebrows raised, mouth closed."+K),
E("r7a",["그림/s5a.png"],5,"Edit image 1. The cat has lost his balance and is tipping over backward onto the edge of the bathtub behind him: his body leans far back, both arms thrown up in the air, one hind foot kicked up off the floor, huge shocked eyes, mouth closed. The heater is gone. No cord, no plug. The bathtub is filled with water and ice cubes. Same camera, same bathroom."+K),
E("r7b",["그림/s5a.png"],6,"Edit image 1. The cat is gone from the floor: he has fallen headfirst into the bathtub. Only his two orange striped hind legs with white feet and his orange tail with a white tip stick straight up out of the water. A huge splash of water and ice cubes flies up around them and over the edge of the bathtub. The heater is gone. No cord, no plug. Same camera, same bathroom, blue knob and red knob on the wall."+K),
]
json.dump(o,open("b5.json","w",encoding="utf8"),indent=1)
