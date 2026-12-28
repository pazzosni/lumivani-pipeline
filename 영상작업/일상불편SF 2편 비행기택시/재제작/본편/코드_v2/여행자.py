"""초록 배경에서 오린 여행자를 3번 첫 그림·끝 그림에 놓는다(자리는 v1 그림에서 잰 값). -> 그림_v2/3_첫.png, 3_끝.png"""
import cv2,numpy as np
R=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1).astype(np.float32)/255
P=R("_작업_v2/3a/000.png"); k=1536/573.
def key(f):
    x=R(f); g=x[...,1]-np.maximum(x[...,0],x[...,2]); a=1-np.clip((g-.10)/.22,0,1); a=cv2.erode(a,np.ones((3,3)))
    y=x.copy(); y[...,1]=np.minimum(y[...,1],np.maximum(y[...,0],y[...,2])*1.02); return y,a
def put(f,tb,feet,br,out,bk,inside):
    x,a=key(f); n,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8)); i=1+np.argmax(st[1:,4]); m=cv2.dilate((l==i).astype(np.uint8),np.ones((5,5))); a=a*m; ys,xs=np.where(a>.5); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    s=(tb[3]-tb[1])/(y1-y0); f2=lambda u,v:((200+u/2.4)*720/864,(620+v/2.4)*720/864+70); X0,Y0=f2(tb[0]*k,tb[1]*k); X1,Y1=f2(tb[2]*k,tb[3]*k); q=(Y1-Y0)/(y1-y0); cx=(X0+X1)/2; M=np.float32([[q,0,cx-q*(x0+x1)/2],[0,q,Y0-q*y0]]); print(out,"자리",round(X0),round(Y0),round(X1),round(Y1),"배율",round(q,3))
    x=np.clip((x-bk)/(1-bk),0,1)*br; big=cv2.GaussianBlur(x*a[...,None],(0,0),.5/q); A=cv2.GaussianBlur(a,(0,0),.5/q); W=cv2.warpAffine(big,M,(720,1280),flags=cv2.INTER_AREA); A=cv2.warpAffine(A,M,(720,1280),flags=cv2.INTER_LINEAR)[...,None].clip(0,1)
    sh=np.zeros((1280,720),np.float32)
    for (u,v,rx,ry,d) in feet: c=(int(X0+(X1-X0)*u),int(Y0+(Y1-Y0)*v)); t=np.zeros_like(sh); cv2.ellipse(t,c,(int(rx),int(ry)),0,0,360,1.,-1); sh=1-(1-sh)*(1-d*cv2.GaussianBlur(t,(0,0),ry*.8))
    o=P*(1-sh[...,None]); o=o*(1-A)+W; cv2.imencode(".png",(o.clip(0,1)*255).astype(np.uint8))[1].tofile(out)
put("그림_v2/keyA_01.png",(70,110,278,545),[(.30,.985,46,7,.55),(.76,.945,40,7,.55),(.5,.97,95,16,.35)],1.0,"그림_v2/3_첫.png",.10,False)
put("그림_v2/keyB_01.png",(79,47,226,355),[(.30,.985,30,5,.5),(.78,.955,26,5,.5),(.5,.97,62,9,.3)],.97,"그림_v2/3_끝.png",.03,True)
