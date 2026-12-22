# -*- coding: utf-8 -*-
"""v4 도로 콘 효과음. sfx.py·sfx_v3.py 소리도 그대로 쓴다"""
from sfx_v3 import *
import numpy as np
def thunk(a=.9):                                    # 속 빈 플라스틱 콘 '텅!'
    x=tt(.55); return norm(att(glide(205-70*np.minimum(1,x/.05))*np.exp(-x*10)+.55*np.sin(2*np.pi*338*x)*np.exp(-x*13)+.3*np.sin(2*np.pi*612*x)*np.exp(-x*20)+bp(nz(.55),300,3500)*np.exp(-x*95)*.8,.0006),a)
def tap(a=.35): return thunk(a)[:int(.18*SR)]*np.linspace(1,0,int(.18*SR))
def scrape(a=.22,d=.35): x=tt(d); return norm(bp(nz(d),900,5200)*(.5+.5*np.abs(np.sin(2*np.pi*31*x)))*np.sin(np.pi*x/d)**.7,a)   # 콘 끌리는 '드륵'
def fall(a=.25,d=.24): x=tt(d); return norm(glide(1500-1100*(x/d))*np.sin(np.pi*x/d)**.5,a)      # 내려오는 '슈웅'
if __name__=="__main__":
    for f in (thunk,tap,scrape,fall): s=f(); print(f.__name__,round(len(s)/SR,2),bool(np.isfinite(s).all()))
