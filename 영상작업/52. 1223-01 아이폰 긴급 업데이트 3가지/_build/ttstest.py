import os,sys,numpy as np
sys.path.insert(0,r"H:\LUMIVANI\tools\kokoro_py")
from kokoro_onnx import Kokoro
UP=r"H:\LUMIVANI\영상작업"
k=Kokoro(UP+r"\kokoro\kokoro-v1.0.onnx",UP+r"\kokoro\voices-v1.0.bin")
st=k.get_voice_style("af_heart")*.5+k.get_voice_style("af_bella")*.5
def tr(s,sr):
    ix=np.where(np.abs(s)>.01)[0]; return s[max(0,ix[0]-int(.03*sr)):ix[-1]+int(.06*sr)]
for sp in (1.22,1.3,1.36,1.42):
    r=[]
    for t in ("Hackers could break into your iPhone!","Update it today."):
        s,sr=k.create(t,voice=st,speed=sp,lang="en-us"); r.append(len(tr(s,sr))/sr)
    print(sp,[round(x,2) for x in r],round(sum(r),2))
for t in ["Apple just patched a flaw it says may have been used in real attacks on specific people.","Until you update, that hole can stay open.","Federal agencies must fix it by Christmas Day.","Number one. Settings, General, Software Update.","Install twenty-seven point three point one today.","Number two. Turn on Automatic Updates,","so you don't miss the next fix.","Number three. A pop-up says you're hacked?","Close it. Update only in Settings.","Mom's old update could leave her phone open, too.","Save this, and share it with your family now.","Stay safe. Stay smart with Lumivani."]:
    s,sr=k.create(t,voice=st,speed=1.22,lang="en-us"); print(round(len(tr(s,sr))/sr,2),t)
