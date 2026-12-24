import json
T=" Real 1980s film footage, natural real-time speed, realistic. Locked-off camera on a tripod, no zoom, no camera movement. No text."
N="，动画，卡通，扭曲的手，多余的手指，牙齿过多，画面抖动，镜头移动，变形，文字"
K=" Same man, same face, same glasses the whole time. He speaks seriously with small natural lip movements and tiny head nods."
J=[("a1","anchor",49,"The grey-haired news anchor looks straight into the camera and speaks a grave warning, hands folded on the desk."+K),
("a2","anchor",49,"The grey-haired news anchor speaks to the camera, briefly glances down at his papers and looks up again."+K),
("a3","anchor",49,"The grey-haired news anchor speaks to the camera and raises one hand slightly from the desk for emphasis, then lowers it."+K),
("a4","anchor",65,"The grey-haired news anchor leans forward over the desk toward the camera with an urgent face while speaking."+K),
("clump","clump",25,"In a third of a second all the purple balls fly violently toward the center and slam together into one tight cluster, hard magnetic snap, the cluster shakes once and stops, dust bursts."),
("two","two",33,"The two purple balls tremble, then suddenly roll fast toward each other and snap together hard in the middle, touching, then stay still. Exactly two balls."),
("balls8","balls8",41,"The purple balls on the paper tremble slightly and one of them rolls a little toward its neighbour. The lamp light flickers softly."),
("warehouse","warehouse",41,"The hanging lamp swings slowly, the shadows of the stacked boxes sway, dust drifts through the light."),
("fire","fire",41,"The fire flickers in the fireplace, warm light dances over the presents and stockings, tree lights twinkle."),
("label","label",49,"The hand moves the flashlight so the beam sweeps across the blank sticker on the box, the other hand turns the box a little."),
("tin","tin",33,"In half a second the hand puts the metal lid down on the round tin and presses it firmly shut. The purple balls disappear under the lid."),
("er","er",49,"Heavy rain falls, the red roof light of the parked ambulance turns and flashes, red reflections move on the wet asphalt."),
("roll","room",41,"One small purple ball rolls out from behind the red gift box across the carpet toward the camera and stops. The television stays switched off. Tree lights twinkle faintly.")]
json.dump([dict(name=n,a=f"그림/{a}.png",p=p+T,neg=N,f=f,mode="mix",cfgh=4) for n,a,f,p in J],open("jobs.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
