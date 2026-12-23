import sys; sys.path.insert(0,'.')
import icon_fx as fx
from PIL import Image
g=Image.new("RGB",(1500,1200))
for r,(k,ts) in enumerate({"gear273":(.5,1.4,1.95,2.3,3.0),"autosw":(.3,.8,.85,1.2,2),"hackpop":(.3,.9,1.3,1.8,2.25)}.items()):
    for c,t in enumerate(ts):
        l=Image.new("RGBA",(1000,1000),(120,90,60,255)); fx.popup(l,k,t,500,500); g.paste(l.convert("RGB").resize((300,300)),(c*300,r*400))
g.save("preview/icons.jpg")
