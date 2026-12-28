"""변신 장면 소리(7.8초): 시각은 영상 기준 = 장면 시각 + 0.6초. 전부 직접 합성"""
import numpy as np, wave
from scipy.signal import butter,sosfilt
SR=48000; D=7.8; n=int(SR*D); L=np.zeros(n); Rr=np.zeros(n); rng=np.random.default_rng(5)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x); lp=lambda x,a:sosfilt(butter(2,a,"low",fs=SR,output="sos"),x)
def put(x,t,g=1,pan=0):
    i=int((t+.6)*SR); x=x[:max(0,n-i)]; L[i:i+len(x)]+=x*g*(1-max(0,pan)); Rr[i:i+len(x)]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(SR*d))/SR
def clank(f,d=.35,bright=1):
    t=T(d); x=sum(a*np.sin(2*np.pi*f*r*t+rng.uniform(0,6))*np.exp(-t*k) for r,a,k in((1,1,14),(1.52,.7,18),(2.31,.55,24),(3.67,.4*bright,32),(5.1,.3*bright,45),(7.3,.2*bright,60))); return (x*.35+bp(rng.normal(0,1,len(t)),1800,7000)*np.exp(-t*110)*.9)*np.minimum(1,t*3000)
def thud(f=58,d=.5): t=T(d); return np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*26))/26*3))*np.exp(-t*10)+lp(rng.normal(0,1,len(t)),350)*np.exp(-t*30)*1.6
def servo(d,f0,f1):
    t=T(d); u=t/d; e=np.sin(np.pi*u)**.35; f=f0+(f1-f0)*np.sin(np.pi*u*.9)**.8; ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)*.35+np.sin(2.01*ph)*.22+np.sin(3.02*ph+.6*np.sin(2*np.pi*31*t))*.15; return (lp(x,3800)+bp(rng.normal(0,1,len(t)),700,2600)*.13)*e
def slide(d): t=T(d); e=np.sin(np.pi*t/d)**.6; return bp(rng.normal(0,1,len(t)),900,4200)*e*(.6+.4*np.sign(np.sin(2*np.pi*46*t))*.5)
# 버튼, 걸쇠, 열림
put(clank(2100,.08),0,.35); t=T(.35); put((np.sin(2*np.pi*880*t)+np.sin(2*np.pi*1320*t))*np.exp(-t*13),.02,.12)
put(clank(1250,.15),.24,.5,-.2); put(clank(1400,.15),.30,.5,.2); put(servo(.55,140,260),.32,.3); put(thud(80,.4),.84,.7); put(clank(420,.4),.84,.5)
# 레일, 축, 바퀴
put(servo(.7,180,420),.80,.38); [put(clank(700+90*i,.14),.95+.14*i,.22,(-1)**i*.4) for i in range(4)]; put(clank(330,.45),1.45,.6)
put(servo(.55,240,520),1.20,.28); put(clank(500,.3),1.75,.45,.4); put(servo(.7,90,200),1.65,.4); put(slide(.6),1.7,.18); put(thud(48,.7),2.32,1.0); put(clank(260,.6),2.33,.55)
# 판: 나오는 소리 -> 서랍 -> 잠김
for t0,p,f in((2.10,.3,620),(2.25,.6,560),(2.35,-.1,480),(2.45,.3,600),(2.55,.6,700),(2.60,-.5,540),(2.70,.1,520),(2.95,-.1,460),(3.05,.4,640),(3.25,.4,730),(3.35,-.5,900),(3.40,0,380),(3.45,.3,900),(3.65,.1,430),(3.95,0,1100),(4.00,.5,360),(4.10,.5,1150),(4.55,-.6,1300),(4.75,.5,1200)):
    put(servo(.75,150+f*.15,260+f*.35),t0,.10,p); put(slide(.5),t0+.5,.10,p); put(clank(f,.32),t0+1.17,.34,p); put(thud(75,.25),t0+1.17,.28,p)
put(thud(52,.8),5.18,.7)
# 전조등과 시동
t=T(.5); put(np.sin(2*np.pi*(300*t+500*t*t))*np.exp(-t*7),5.84,.12); put(clank(2600,.1),5.86,.25)
t=T(1.35); f=np.interp(t,[0,.18,.42,1.35],[38,46,92,55]); ph=2*np.pi*np.cumsum(f)/SR; en=sum(np.sin(k*ph+k*k*.7)*a for k,a in((1,.8),(1.5,.6),(2,.7),(3,.5),(4,.35),(6,.22),(8,.12))); en=np.tanh(en*1.4)*(1+.25*np.sin(ph*.5)); env=np.interp(t,[0,.12,.38,.7,1.35],[0,.5,1,.6,.5]); put((lp(en,1400)+bp(rng.normal(0,1,len(t)),80,900)*.25)*env,5.85,.5)
# 공간 울림과 야외 소리
def rev(x): o=x.copy(); 
def room(x):
    o=x.copy()
    for d,g in((.023,.22),(.041,.16),(.067,.11),(.103,.07)): k=int(d*SR); o[k:]+=lp(x,3000)[:-k]*g
    return o
L,Rr=room(L),room(Rr); amb=lambda:lp(rng.normal(0,1,n),500)*.10+bp(rng.normal(0,1,n),200,900)*.02
s=np.stack([L+amb(),Rr+amb()],1); s=np.tanh(s/np.percentile(np.abs(s),99.9)*1.1)*.85
w=wave.open("transform.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s*32767).astype("<i2").tobytes()); w.close()
