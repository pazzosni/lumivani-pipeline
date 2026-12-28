# -*- coding: utf-8 -*-
"""객실 겉면의 자국 지도(모든 컷이 같은 한 장을 쓴다). 빨강=녹물, 초록=칠 벗겨짐, 파랑=때.  8.8m x 8.8m, 4096화소
옆면 u=.25+x/8.8 v=.02+z/8.8 / 끝면 u=.75+y/8.8 v=.02+z/8.8 / 지붕 u=.25+x/8.8 v=.75+y/8.8 / 문 u=.25+x/8.8 v=.32+z/8.8"""
import numpy as np, cv2, os
N=4096; P=N/8.8; R=np.random.default_rng(7); W=np.zeros((N,N,3),np.float32)      # 위가 v=1
def no(s,oc=5,ax=(1,1)):
    o=0;a=.5
    for k in range(oc):
        h=max(int(N/(s*P)*2**k*ax[1]),2);w=max(int(N/(s*P)*2**k*ax[0]),2)
        if max(h,w)>N: break
        o=o+a*cv2.resize(R.random((h,w)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC); a/=2
    return (o-o.mean())/o.std()
n1=no(.5);n2=no(.12);n3=no(.03,4);vs=no(.05,4,(1,.06))
def px(u,v): return int(u*N),int((1-v)*N)
def streak(u,v,w,L,a):                          # 위에서 아래로 가늘어지는 녹물
    x,y=px(u,v);l=int(L*P);ww=max(int(w*P*6),6);yy,xx=np.mgrid[0:l,-ww:ww+1].astype(np.float32);t=yy/l;sw=w*P*2.2*(1-.6*t)
    m=np.exp(-((xx+np.sin(yy*.015+x)*1.5)/sw)**2)*(1-t)**1.4*np.minimum(yy/4+.3,1)*(.65+.35*np.sin(xx*1.9+x)*np.cos(xx*.7))
    s=W[y:y+l,x-ww:x+ww+1,0]; m=m[:s.shape[0],:s.shape[1]]; np.maximum(s,m*a,out=s)
f=lambda x,z:(.25+x/8.8,.02+z/8.8); e=lambda y,z:(.75+y/8.8,.02+z/8.8); d=lambda x,z:(.25+x/8.8,.32+z/8.8)
for x,z,w,L,a in ((-1.74,.88,.014,.62,.9),(-1.02,.86,.010,.40,.7),(1.02,.87,.013,.66,.85),(1.73,.88,.009,.30,.6),(-1.97,1.78,.010,.7,.6),(1.95,1.70,.012,.5,.65),(-.86,1.80,.008,.5,.6),(.86,1.60,.007,.45,.5),(-1.4,.30,.012,.12,.6),(1.5,.30,.01,.12,.6)): streak(*f(x,z),w,L,a)
for y,z,w,L,a in ((-.72,1.80,.013,.85,.8),(.66,1.82,.011,.6,.75),(.1,1.84,.008,.4,.5),(-.3,.52,.010,.3,.5),(.9,1.1,.008,.5,.5)): streak(*e(y,z),w,L,a)
for x,z,w,L,a in ((-.5,.80,.011,.45,.8),(.52,1.76,.009,.6,.6),(.1,1.78,.007,.3,.4)): streak(*d(x,z),w,L,a)
W[...,0]*=np.clip(.85+.25*n3,.3,1.3)
# 벗겨짐: 가장자리와 아래에 몰린다
v=1-np.arange(N)[:,None]/N; u=np.arange(N)[None]/N; pr=np.full((N,N),-.0,np.float32)
def near(a,b,s): return np.exp(-(np.abs(a-b)*8.8/s))
side=(v<.26); pr+=side*(1.1*near(v,.05,.10)+.8*near(v,.243,.06)+.7*near(u,.02,.06)+.7*near(u,.48,.06)); roof=(v>.6)&(u<.5); pr+=roof*(.5*near(u,.045,.12)+.5*near(u,.455,.12)); do=(v>.31)&(v<.56)&(u<.5); pr+=do*(1.*near(v,.34,.08)+1.*near(u,.18,.05)+.5*near(u,.32,.05))
c=np.clip((n2*.55+n3*.75+pr*1.7-2.75)*5,0,1); W[...,1]=c
for _ in range(90):                               # 긁힌 자국
    x,y=R.integers(0,N,2);a=R.normal(0,.35);l=R.uniform(.05,.5)*P; cv2.line(W[...,1:2].copy(),(0,0),(1,1),0); t=W[...,1].copy(); cv2.line(t,(int(x),int(y)),(int(x+l*np.cos(a)),int(y+l*np.sin(a))),float(R.uniform(.25,.7)),1,cv2.LINE_AA); W[...,1]=np.maximum(W[...,1],t)
low=np.where(side,np.clip((.085-v)/.065,0,1),0)+np.where(do,np.clip((.385-v)/.065,0,1),0)
W[...,2]=np.clip(.22+.16*n1+.16*vs*(side|do)+.75*low*(1+.4*n2)+roof*(.22+.22*n1),0,1)
np.maximum(W[...,0],cv2.GaussianBlur(c,(0,0),4)*.55,out=W[...,0])
cv2.imencode(".png",(W[...,::-1]*255).clip(0,255).astype(np.uint8))[1].tofile("_작업_v2/자국.png")
