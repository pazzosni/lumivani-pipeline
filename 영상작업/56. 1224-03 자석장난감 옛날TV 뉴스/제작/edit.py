# 그림 고치기(Qwen Edit, 캐릭터 없음) + 새 컷 그림
import sys,random,shutil,os
sys.path.insert(0,r"H:\LUMIVANI\comfyui"); import gen
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"후보")
E={"room2":("room",3,"Add one modern 2026 smartphone standing upright on the carpet, leaning against the right front side of the red gift box, its large frameless screen facing the camera straight on, the screen switched on and showing only a plain blank pale blue glow with nothing on it. The phone is about two thirds as tall as the gift box. Keep the television, gift box, tree, room, lighting and camera exactly the same. Photorealistic. No text."),
"pov":("room",3,"First person view: in the foreground at the bottom center one adult hand holds up a modern 2026 frameless smartphone vertically, its large screen facing the camera straight on, the screen shows only a plain blank pale blue glow with nothing on it. The top of the phone ends just below the television. Keep the old television, the room, the tree, the lighting and the camera exactly the same. Photorealistic. No text.")}
B={"phone":(4,"Close view at night in a dark living room on Christmas Eve 2026. A modern frameless smartphone stands upright on a carpet leaning against a red wrapped gift box with a gold ribbon, its large screen faces the camera straight on and fills the middle of the picture, the screen shows only a plain blank dark blue glow with nothing on it. Far behind it, strongly out of focus, an old wooden television glows blue-white in the dark, and warm tree lights blur. Sharp modern digital camera photograph, realistic, vertical picture. No text, no letters, no icons."),
"search":(4,"Modern sharp photograph, 2026, evening living room with warm lamp light and a Christmas tree out of focus. One adult hand holds a modern frameless smartphone upright, the large screen facing the camera straight on, the screen is completely blank plain white. Behind the phone on a table stands an open plain cardboard toy box with small colorful wooden toys. Realistic skin, natural colors, vertical picture. No text, no letters, no icons."),
"er2":(4,"Modern sharp photograph, 2026, a modern hospital ambulance entrance on a rainy night, wide glass sliding doors glowing cool white, clean modern facade, wet asphalt with reflections, a modern white boxy ambulance with bright red LED roof lights parked at the side. Realistic, vertical picture. Nobody there. No signs, no text, no letters, no logo, no cross."),
}
from concurrent.futures import ThreadPoolExecutor
import threading; LK=threading.Lock()
def one(n):
    s=random.randrange(2**48)
    if n in E:
        g=gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"]=gen.upload(os.path.join(H,"그림",E[n][0]+".png")); g["positive"]["inputs"]["prompt"]=E[n][2]; g["latent"]["inputs"].update(width=768,height=1360); g["sampler"]["inputs"]["seed"]=s; g["save"]["inputs"]["filename_prefix"]="lumivani/1224-03/"+n
    else: g=gen.build_bg(B[n][1],s,768,1360,"lumivani/1224-03/"+n)
    fs,sec=gen.run(g)
    with LK: d=gen.unused(OUT,n,".png"); shutil.copy2(fs[0],d); print(os.path.basename(d),"%.0f초"%sec,flush=True)
J=[n for n in sys.argv[1:] for _ in range(E[n][1] if n in E else B[n][0])]
with ThreadPoolExecutor(len(J)) as ex: list(ex.map(one,J))
