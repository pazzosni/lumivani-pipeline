from 움직임 import *
rd2=lambda f: cv2.imdecode(np.fromfile(pa(f),np.uint8),1); wr=lambda f,i: cv2.imencode(".png",i)[1].tofile(pa(f))
# 5번: 번호판의 파란색을 지우고 뭉갠다 (창문 안쪽만)
i=rd2("그림/s5_05.png"); h=cv2.cvtColor(i,40); m=((h[...,0]>95)&(h[...,0]<125)&(h[...,1]>95)).astype(np.uint8); m[:, :200]=0; m[:,740:]=0; m[:560]=0; m[900:]=0
n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); k=np.zeros_like(m)
for a in range(1,n):
    if st[a,4]<700: k[l==a]=1
k=cv2.dilate(k,np.ones((7,9),np.uint8)); g=cv2.GaussianBlur(cv2.inpaint(i,k,5,cv2.INPAINT_TELEA),(0,0),1); w=cv2.GaussianBlur(k.astype(np.float32),(0,0),1.2)[...,None]; wr("그림/5_시작.png",(i*(1-w)+g*w).astype(np.uint8)); print("번호판",int(k.sum()))
# 7번: 5번과 같은 자리로 맞추고 창밖·얼굴·탁자만 새 그림에서 가져온다
reg("그림/7_q_03.png","그림/s5_05.png","그림/7_맞춤.png"); q=rd2("그림/7_맞춤.png"); q=cv2.resize(q,(864,1536)); M=np.zeros((1536,864),np.uint8); cv2.fillPoly(M,[np.int32([[60,330],[720,330],[740,900],[740,1090],[380,1090],[330,900],[60,900]])],255); w=cv2.GaussianBlur(M,(0,0),14)[...,None]/255.
hs=cv2.cvtColor(q,40).astype(float); gr=((hs[...,0]>28)&(hs[...,0]<75)); gr[:, :330]=0; gr[900:]=0; hs[...,1]*=1-.45*cv2.GaussianBlur(gr.astype(np.float32),(0,0),3); q=cv2.cvtColor(hs.clip(0,255).astype(np.uint8),54); wr("그림/7_시작0.png",(i*(1-w)+q*w).astype(np.uint8))
reg("그림/1_e_01.png","그림/s1_04.png","그림/1_끝.png")
