import cv2, numpy as np, json, urllib.request as u
q=json.load(u.urlopen("http://127.0.0.1:8188/queue")); ids=[x[1] for x in q["queue_pending"] if "1230-01v/h1" in json.dumps(x[2])]; print("취소",len(ids))
if ids: u.urlopen(u.Request("http://127.0.0.1:8188/queue",data=json.dumps({"delete":ids}).encode(),headers={"Content-Type":"application/json"}))
rd=lambda p: cv2.imdecode(np.fromfile(p,np.uint8),1)
def wr(p,a): cv2.imencode(".png",a)[1].tofile(p)
def poly(a,pts,g=0):
    m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(pts)],255); return cv2.GaussianBlur(m,(0,0),g) if g else m
a=rd("그림/h1.png"); m=poly(a,[[405,1200],[436,1196],[440,1262],[380,1310],[374,1306],[388,1250],[395,1225]],1.2)[...,None]/255.; s=np.roll(a,(-6,-48),(0,1)); a=(a*(1-m)+s*m).astype(np.uint8)
a=cv2.inpaint(a,poly(a,[[660,812],[690,796],[696,826],[668,842]]),5,cv2.INPAINT_TELEA); wr("그림/h1b.png",a)
b=rd("후보/h0_03.png"); b=cv2.seamlessClone(b[1082:1186,408:516].copy(),b,np.full((104,108),255,np.uint8),(342,1114),cv2.NORMAL_CLONE)
P=lambda x,y:[int((x-1111)/1.0588),int(500+y/1.0588)]
b=cv2.inpaint(b,poly(b,[P(1694,268),P(1772,214),P(1784,232),P(1782,246),P(1706,308),P(1698,304)]),5,cv2.INPAINT_TELEA); b=cv2.resize(b,(864,1530),interpolation=cv2.INTER_CUBIC); b=cv2.copyMakeBorder(b,0,6,0,0,cv2.BORDER_REPLICATE); wr("그림/h0.png",b)
cv2.imencode(".jpg",np.hstack([a[700:],b[700:]]))[1].tofile("_build/x.jpg")
