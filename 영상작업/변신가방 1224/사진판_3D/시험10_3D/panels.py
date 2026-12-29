import numpy as np,cv2,json
def tps(p,v,q):
    """얇은 판 스플라인 보간"""
    k=lambda a,b:(lambda r2:np.where(r2>0,.5*r2*np.log(np.maximum(r2,1e-20)),0))(((a[:,None]-b[None])**2).sum(-1))
    n=len(p); P=np.c_[np.ones(n),p]; A=np.block([[k(p,p)+1e-9*np.eye(n),P],[P.T,np.zeros((3,3))]]); w=np.linalg.solve(A,np.r_[v,0,0,0]); o=[]
    for i in range(0,len(q),200000): z=q[i:i+200000]; o.append(k(z,p)@w[:n]+np.c_[np.ones(len(z)),z]@w[n:])
    return np.concatenate(o)
from solve_cam import proj,W,H
fit=json.load(open("fit.json")); cam=np.array(fit["cam"]); PT={k:np.array(v) for k,v in fit["pts"].items()}
def pt(n): return PT[n[:-2]]*[1,-1,1] if n.endswith("_R") else PT[n]
hoodL=[(622,823),(615,828),(560,855),(520,880),(491,898)]; line=[(122,908),(150,919),(226,934),(256,931),(280,938),(330,937),(390,935),(440,929)]
# 이름: (픽셀 다각형, 깊이를 정하는 점들). 뒤에 나온 것이 앞을 덮는다
Q={
"roof":([(365,717),(385,700),(420,694),(600,692),(700,697),(716,702),(690,711),(672,722),(660,824),(640,821),(656,718),(508,712)],["wt","wt_R","Rc","re","re_R","wb"]),
"glass":([(200,806),(290,750),(365,716),(508,712),(656,718),(652,724),(640,821),(622,823),(545,826),(430,832),(340,830),(300,828),(255,812),(210,800)],["wt","wt_R","Rc","wb","wb_R","Wc"]),
"deck":([(706,700),(760,712),(815,742),(845,746),(808,753),(766,748),(757,773),(763,740),(735,716),(716,710)],["re","rr","hq","wr"]),
"window":([(660,822),(672,722),(700,710),(735,716),(763,740),(757,773),(703,836),(680,826)],["wt","wb","wf","wr","re"]),
"quarter":([(757,773),(766,748),(808,753),(845,744),(865,755),(880,790),(884,812),(868,793),(855,815),(847,880),(843,966),(800,930),(823,900),(834,802),(800,790)],["wr","hq","rat","raf","rab","kt","kb","kc"]),
"door":([(703,836),(757,773),(800,790),(776,916),(709,991),(712,880),(715,866)],["wf","wr","dl","db","ki"]),
"scoop":([(800,790),(834,802),(823,900),(800,930),(709,991),(776,916)],["kt","kb","kc","ki","db"]),
"sill":([(709,991),(800,930),(843,966),(845,975),(704,1036)],["db","kc","rab","sf"]),
"wheelR":([(868,793),(884,812),(886,850),(884,900),(874,958),(855,970),(841,966),(847,880),(855,815)],["wR","wRt","wRb"]),
"wheelF":([(688,857),(700,862),(711,885),(712,960),(706,1030),(690,1082),(672,1098),(640,1096),(636,1084),(645,978),(660,906),(668,875)],["wF","wFt","wFb"]),
"fender":(hoodL[::-1]+[(640,821),(660,822),(680,826),(703,836),(715,866),(712,885),(700,862),(688,857),(675,862),(665,885),(660,906),(524,951),(582,883),(575,880),(545,884)],["hs","hr","wb","wf","dl","at","seam","hlc","hlo"]),
"fenderR":([(122,908),(128,883),(140,857),(176,812),(165,808),(115,825),(90,862),(66,917),(107,860)],["hs_R","hr_R","hlo_R","hlc_R"]),
"hood":(line+[(455,912)]+hoodL[::-1]+[(545,826),(430,832),(340,830),(300,828),(255,812),(210,800),(200,806),(176,812),(160,828),(140,857),(128,882),(132,893)],["Hc","hli","hli_R","hs","hs_R","hr","hr_R","Wc"]),
"nose":(line+[(472,956),(524,951),(512,991),(500,980),(368,998),(370,990),(232,997),(122,972),(122,980),(95,970),(58,953),(58,925),(68,917),(86,928)],["Hc","Bc","hli","hli_R","hlb","hlb_R","lip","lip_R","it","it_R","hlc","hlc_R"]),
"corner":([(524,951),(660,906),(645,978),(636,1088),(563,1053),(512,991)],["hlc","seam","am","ab","iq","it"]),
"grille":([(122,972),(232,997),(370,990),(368,998),(356,1036),(375,1102),(225,1092),(107,1080),(147,1026),(122,980)],["Bc","lip","lip_R","Sc","ib","ib_R","pt","pt_R","pb","pb_R"]),
"intakeL":([(368,998),(500,980),(512,991),(563,1053),(636,1088),(500,1099),(375,1102),(356,1036)],["lip","it","iq","io","ib","fin"]),
"intakeR":([(122,980),(58,953),(52,1000),(56,1020),(66,1060),(107,1080),(147,1026)],["lip_R","it_R","io_R","ib_R","fin_R"]),
"lampL":([(440,929),(455,912),(491,898),(545,884),(575,880),(583,883),(560,910),(524,951),(472,956)],["hli","hlo","hlb","hlc","hs"]),
"lampR":([(122,908),(132,893),(122,872),(107,859),(99,860),(64,917),(86,928)],["hli_R","hlo_R","hlb_R","hlc_R","hs_R"]),
"mirrorL":([(711,782),(725,775),(782,776),(788,800),(760,813),(733,816),(728,840),(712,840),(714,812),(711,800)],["wf","dl","hr"]),
"mirrorR":([(201,775),(215,766),(245,764),(250,771),(225,793),(203,790)],["wb_R","hr_R","wt_R"]),
}
im=cv2.imread("F.png"); N=list(Q); lab=np.zeros((H,W),np.uint8)
for i,k in enumerate(N): cv2.fillPoly(lab,[np.array(Q[k][0],np.int32)],i+1)
u=(lab>0).astype(np.uint8); k5=lambda n:np.ones((n,n),np.uint8)
m=np.full((H,W),cv2.GC_BGD,np.uint8); m[cv2.dilate(u,k5(9))>0]=cv2.GC_PR_BGD; m[u>0]=cv2.GC_PR_FGD; m[cv2.erode(u,k5(13))>0]=cv2.GC_FGD
y0,y1=640,1160; mm=m[y0:y1].copy(); cv2.grabCut(im[y0:y1],mm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m[y0:y1]=mm
matte=((m==1)|(m==3)).astype(np.uint8); matte=cv2.morphologyEx(matte,cv2.MORPH_OPEN,k5(3)); matte[cv2.erode(u,k5(9))>0]=1
# 칠해지지 않은 자리는 가장 가까운 판에 붙인다
_,li=cv2.distanceTransformWithLabels((lab==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lut=np.zeros(li.max()+1,np.uint8); lut[li[lab>0]]=lab[lab>0]; lab=lut[li]*matte
def ray(px):
    """픽셀에서 나가는 방향: 깊이 1일 때의 위치 차이"""
    f,x,y,z,yaw,pit,rol=cam; f=f*1000; F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,F); R,U=R*np.cos(rol)+U*np.sin(rol),U*np.cos(rol)-R*np.sin(rol)
    return F+R*((px[:,:1]-W/2)/f)+U*((H/2-px[:,1:])/f)
def surf(k,px):
    p2,w=proj(cam,np.array([pt(n) for n in Q[k][1]])); 
    if len(w)<4: iw=np.full(len(px),1/w.mean())
    else: iw=tps(p2/100,1/w,px/100)
    return cam[1:4]+ray(px)/iw[:,None]
if __name__=="__main__":
    rng=np.random.default_rng(3); col=rng.integers(40,255,(len(N)+1,3)); v=im.copy(); v[lab>0]=(v[lab>0]*.55+col[lab[lab>0]]*.45); e=cv2.morphologyEx(lab,cv2.MORPH_GRADIENT,k5(2))>0; v[e]=(0,0,255); cv2.imwrite("lab.jpg",v[650:1130])
    for k in N:
        ys,xs=np.where(lab==N.index(k)+1); X=surf(k,np.stack([xs,ys],1)[::37].astype(float)); print(k,len(xs),np.round(X.min(0),2),np.round(X.max(0),2))
