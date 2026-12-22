# -*- coding: utf-8 -*-
"""v3 새 장면 효과음(직접 합성). sfx.py의 소리도 그대로 쓴다"""
from sfx import *
import numpy as np
def tick(a=.4): x=tt(.07); return norm(att((np.sin(2*np.pi*2600*x)+.6*np.sin(2*np.pi*4100*x))*np.exp(-x*90)+bp(nz(.07),2000,8000)*np.exp(-x*160)*.5,.0005),a)
def flick(a=.4): return norm(mix([(0,whoosh(.5,.16)),(.12,tick(.9)),(.17,tick(.4))],.32),a)      # 거울 휙+딸깍
def tak(a=.7):                                                                                     # 앞발로 거울 탁 + 빙글
    x=tt(.4); ring=(np.sin(2*np.pi*1180*x)+.5*np.sin(2*np.pi*2930*x))*np.exp(-x*13)*(.6+.4*np.sin(2*np.pi*22*x)); return norm(mix([(0,bonk(.8)),(0,ring*.45),(.02,tick(.6))],.42),a)
def startle(a=.4): x=tt(.3); return norm(att(glide(420+1300*np.minimum(1,x/.12)**.7+60*np.sin(2*np.pi*28*x))*np.exp(-x*9)),a)   # 화들짝
def stretch(a=.22,d=.5): x=tt(d); u=x/d; return norm(glide(300+700*u**1.3+10*np.sin(2*np.pi*9*x))*np.sin(np.pi*u)**.5*(1+.3*np.sin(2*np.pi*36*x)),a)
def rustle(a=.35,d=1.2):                                                                           # 가방 뒤적뒤적
    x=tt(d); e=np.maximum(0,np.sin(2*np.pi*4.6*x))**.6*(.7+.3*np.sin(2*np.pi*1.7*x)); return norm(bp(nz(d),900,6500)*e+.6*bp(nz(d),200,900)*np.maximum(0,np.sin(2*np.pi*4.6*x+.5)),a)
def clap(a=.85):                                                                                   # 하이파이브 짝!
    x=tt(.3); s=sum(np.where(x>=t0,np.exp(-np.maximum(0,x-t0)*70),0) for t0 in (0,.007,.013)); return norm(bp(nz(.3),700,6500)*s+bp(nz(.3),500,3500)*np.exp(-x*20)*.18,a)
def wah(a=.4,d=1.0):                                                                               # 김빠지는 '와 와~'
    o=[]; 
    for f0,f1,t,l in ((233,228,0,.24),(220,150,.27,.7)):
        x=tt(l); f=f0+(f1-f0)*(x/l)**1.6+5*np.sin(2*np.pi*6*x); ph=2*np.pi*np.cumsum(f)/SR; w=.5-.5*np.cos(2*np.pi*x/l*(1 if l<.3 else 1.5)); s=sum(np.sin(k*ph)/k*(1 if k<3 else w) for k in range(1,8)); o.append((t,s*np.minimum(1,x/.02)*np.minimum(1,(l-x)/.08)))
    return norm(mix(o,d),a)
if __name__=="__main__":
    for f in (tick,flick,tak,startle,stretch,rustle,clap,wah): s=f(); print(f.__name__,round(len(s)/SR,2),round(float(np.abs(s).max()),2),bool(np.isfinite(s).all()))
