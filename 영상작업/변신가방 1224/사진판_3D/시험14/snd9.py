"""캐리어 변신 시험 8 소리(18.5초). 묵직한 쇳덩이, 모터·기어, 유압, 삐걱임을 진동 성분으로 직접 합성한다.
시각은 film8.py ev 가 만든 ev9.json(부품이 물리는 순간)을 읽는다. 사용: python snd8.py -> snd8.wav"""
import numpy as np, wave, json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=605/30; n=int(SR*D); rng=np.random.default_rng(8); J=json.load(open("ev9.json")); MT=np.array(J["map"]); EV=sorted(J["ev"])
o=lambda t:float(np.interp(t,MT[:,0],MT[:,1]))         # film7 시각 -> 영상 시각
T=lambda d:np.arange(int(SR*d))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x); lp=lambda x,a,k=2:sosfilt(butter(k,a,"low",fs=SR,output="sos"),x); hp=lambda x,a:sosfilt(butter(2,a,"high",fs=SR,output="sos"),x)
nz=lambda d:rng.normal(0,1,int(SR*d)); nrm=lambda x:x/(np.abs(x).max()+1e-9)
class Bus:
    def __init__(s): s.b=np.zeros((2,n))
    def put(s,x,t,g=1,pan=0):
        i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        x=x[:max(0,n-i)]; s.b[0,i:i+len(x)]+=x*g*min(1,1-pan); s.b[1,i:i+len(x)]+=x*g*min(1,1+pan)
FX,CT,LOW,BG,VO=Bus(),Bus(),Bus(),Bus(),Bus()    # CT: 모터·유압처럼 이어지는 소리(쇳덩이가 칠 때 잠깐 비켜 준다)
# ---------- 재료 ----------
def modes(f0,d,k=26,ring=1.,top=5200):
    """두꺼운 쇳덩이: 서로 배음이 안 맞는 진동 여러 개가 낮은 것은 길게, 높은 것은 금방 죽는다"""
    t=T(d); x=np.zeros(len(t)); r=1.
    for i in range(k):
        f=f0*r*rng.uniform(.97,1.03)
        if f>top: break
        a=1/(1+i*.34)*rng.uniform(.5,1); dc=(13+f*.026)/ring; x+=a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t*dc); r+=rng.uniform(.28,.72)
    return x
def clunk(size,d=.9,ring=1.):
    """size 0(볼트) ~ 1(차체). 접촉음 + 쇳덩이 울림 + 바닥으로 가는 낮은 충격 + 늦게 따라오는 덜그럭"""
    f0=np.interp(size,[0,.3,.6,1],[330,210,135,82]); t=T(d); m=nrm(modes(f0,d,ring=ring))
    hit=lp(nz(d),np.interp(size,[0,1],[3400,1900]))*np.exp(-t*np.interp(size,[0,1],[190,85]))*.9+bp(nz(d),700,4200)*np.exp(-t*np.interp(size,[0,1],[150,55]))*.75      # 쇠끼리 닿는 거친 이
    sub=np.sin(2*np.pi*(np.interp(size,[0,1],[72,44])*t+2.2*(1-np.exp(-t*30))/1.0*size))*np.exp(-t*np.interp(size,[0,1],[24,8]))*size*.85
    x=m*.95+hit+sub
    for q in range(int(2+4*size)): u=rng.uniform(.03,.10+.20*size); i=int(u*SR); y=nrm(modes(f0*rng.uniform(1.6,2.6),.16,12))*rng.uniform(.08,.22)*np.exp(-u*5); x[i:i+len(y)]+=y[:max(0,len(x)-i)]
    return np.tanh(x*1.9)*np.minimum(1,t*2500)
def latch(): return lp(clunk(.05,.18,.6),3000)
def motor(d,f=24,teeth=9,g=1.,up=.18):
    """무거운 감속 모터: 축이 도는 울컥거림 + 톱니가 갈리는 소리. 일정한 속도로 돌다 뚝 선다"""
    t=T(d); sp=np.interp(t,[0,up*d,d*.93,d],[.25,1,1,.35]); ph=2*np.pi*np.cumsum(f*sp)/SR; tm=ph*teeth
    tone=sum(np.sin(k*tm+.5*np.sin(ph)+k)*a for k,a in((1,.9),(2,.75),(3,.45),(4,.33),(6,.2),(8,.12)))+np.sin(ph*2)*.9+np.sin(ph*3+1)*.5
    grind=bp(nz(d)[:len(t)],160,1500)*(.35+.65*np.maximum(0,np.sin(tm))**3)*2.6
    x=np.tanh((tone*.55+grind)*(1+.35*np.sin(ph))*.9); return lp(x,3200)*np.minimum(1,t*50)*np.minimum(1,(d-t)*60)*g
def hydra(d,f=58):
    """유압: 낮은 펌프 떨림 위로 기름이 밀려가는 쉬익"""
    t=T(d); e=np.minimum(1,t*9)*np.minimum(1,(d-t)*14); x=np.tanh(2.2*(np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.02*t)+.4*np.sin(2*np.pi*f*3.97*t)))*(.7+.3*np.sin(2*np.pi*11*t)); return (lp(x,700)*.8+bp(nz(d)[:len(t)],250,1500)*.55)*e
def vent(d,k=3.2): t=T(d); x=nz(d)[:len(t)]; return (bp(x,220,1700)*1.1+hp(x,2500)*.16)*np.minimum(1,t*90)*np.exp(-t*k)
def groan(d,r0=26,r1=48,f0=150):
    """삐걱: 큰 쇠가 버티다 미끄러지기를 반복한다"""
    t=T(d); ph=np.cumsum(np.interp(t,[0,d*.6,d],[r0,r1,r0*.7])*(1+.10*np.sin(2*np.pi*3.1*t)))/SR; im=np.zeros(len(t)); im[1:][np.diff(np.floor(ph))>0]=1; im*=rng.uniform(.5,1,len(t)); x=fftconvolve(im,modes(f0,.22,20,1.2,3000))[:len(t)]; return nrm(x)*np.sin(np.pi*t/d)**.7
def ratchet(b,t0,d,r,size,g,pan=0):
    x=0
    while x<d: b.put(clunk(size*rng.uniform(.7,1.2),.22,.5),t0+x,g*rng.uniform(.75,1),pan); x+=1/r*rng.uniform(.94,1.06)
def boom(d=1.8,f=38): t=T(d); return np.tanh(2.4*(np.sin(2*np.pi*(f*t+3.2*(1-np.exp(-t*12))/1.4))*np.exp(-t*2.8)+lp(nz(d)[:len(t)],160)*np.exp(-t*5)*2.2))
# ---------- 1. 캐리어: 손잡이, 걸쇠, 증기 ----------
P=FX.put; Q=CT.put
P(latch(),o(.62),.5); t=T(.16); P(np.sin(2*np.pi*620*t)*np.exp(-t*16),o(.66),.10); t=T(.2); P(np.sin(2*np.pi*780*t)*np.exp(-t*13),o(.82),.10)
Q(motor(.34,22,9),o(1.12),.45); P(clunk(.45),o(1.40),.75)
for k,p in enumerate((-.5,.5,-.2,.3)): P(clunk(.32+.06*k,.6),o(1.59)+.062*k,.72,p)
P(vent(1.2,2.8),o(1.63),.75,-.3); P(vent(1.0,3.2),o(1.74),.55,.4); Q(hydra(.7,52),o(1.70),.5)
# ---------- 2~3. 부품: 모터가 밀고 -> 걸쇠가 먼저 딸깍 -> 쇳덩이가 철컥 ----------
P(clunk(.9,1.3),o(2.12),1.0); LOW.put(boom(1.5,40),o(2.12),.8); Q(groan(.9,20,40,120),o(2.16),.55,-.3)
last=-9; keep=[]
for x,y,s_ in EV:                                       # 촘촘한 순간은 가장 센 것만 남겨 하나하나 들리게 한다
    if keep and x-keep[-1][0]<(.12 if s_<.9 else .07):
        if s_>keep[-1][2]: keep[-1]=(x,y,s_)
        continue
    keep.append((x,y,s_))
for i,(x,y,s_) in enumerate(keep):
    size=float(np.interp(s_,[.1,.5,1,1.6],[.10,.34,.58,.95])); pan=float(np.clip(y*.5,-.55,.55)); gap=x-(keep[i-1][0] if i else 0)
    P(clunk(size,.35+.8*size),x,.42+.55*size,pan)
    if s_>=.7: P(latch(),x-.13,.34,pan); Q(motor(.42,rng.uniform(17,25),int(rng.integers(7,12))),x-.57,.30,pan); LOW.put(boom(.7,46),x,.20+.25*size)
    elif gap>.16: Q(motor(min(.3,gap),28,8),x-min(.3,gap),.16,pan)
for a,d,f,te,g,p in((2.42,1.0,20,9,.50,.2),(2.98,.8,17,11,.45,-.3),(3.12,1.1,23,8,.34,.3),(3.60,1.1,19,10,.36,-.2),(4.40,1.2,15,12,.55,.2),(5.28,.9,18,10,.46,-.3),(5.62,1.1,14,12,.50,.4),(6.42,1.2,18,9,.42,-.4),(6.86,.9,13,13,.55,.1),(7.26,1.0,17,10,.40,-.2)): Q(motor(d,f,te),o(a),g,p)
for a,d,f,g,p in((2.55,.8,50,.45,-.2),(3.05,1.0,46,.40,.2),(4.45,1.2,44,.45,-.2),(5.64,1.1,48,.42,.4),(6.86,1.0,42,.50,0),(7.42,.7,50,.42,.4)): Q(hydra(d,f),o(a),g,p)
for a,d,r,sz,g,p in((2.44,.8,12,.20,.40,.3),(2.76,.7,11,.24,.42,-.3),(3.95,.6,13,.18,.36,.3),(5.30,.8,11,.26,.42,-.2),(5.68,.9,9,.28,.40,.4),(6.98,.9,10,.24,.40,-.3)): ratchet(CT,o(a),d,r,sz,g,p)
for a,d,r0,r1,f0,g,p in((3.0,.7,24,44,170,.34,.3),(4.62,.8,18,34,120,.36,-.3),(5.70,.9,20,38,140,.42,.4),(6.88,1.0,16,30,105,.50,0),(7.86,.42,30,16,110,.55,0)): Q(groan(d,r0,r1,f0),o(a),g,p)
# 네 바퀴로 내려앉음, 문, 보닛
for x,sz,g in((4.30,1.,1.25),(7.78,.75,.95),(8.18,1.,1.35)): P(clunk(sz,1.6,1.25),o(x),g); P(clunk(sz*.6,.8),o(x)+.055,g*.5,.3); LOW.put(boom(2.0 if sz>.9 else 1.1,36),o(x),g*.95)
P(vent(.8,4),o(4.34),.55,-.2); P(vent(1.0,3.4),o(8.20),.70,.2); Q(groan(.5,22,12,95),o(4.32)+.05,.45)
# ---------- 천장: 레일을 타고 밀려오다(27장) 멈추고, 내려앉아 철컥(38장) ----------
RS=411/30; Q(motor(.92,15,11),RS,.62,.2); Q(hydra(.9,46),RS,.46,-.2); ratchet(CT,RS+.05,.80,11,.24,.50,.2); Q(groan(.55,20,36,115),RS+.35,.45); P(clunk(.45,.7),RS+.90,.75,.2); P(latch(),RS+1.08,.40)
P(clunk(.9,1.5,1.2),RS+1.267,1.20); P(clunk(.5,.7),RS+1.32,.55,.4); LOW.put(boom(1.4,38),RS+1.267,.95); P(vent(.6,4.5),RS+1.30,.45,.3)
# ---------- 4. 유리, 전조등, 시동 ----------
GS=455/30; Q(hydra(.8,60),GS,.75); Q(motor(.77,21,10),GS,.55); ratchet(CT,GS+.03,.72,13,.22,.60,.2); P(clunk(.7,1.1,1.1),478/30,.95); P(latch(),479/30+.03,.4)  # 앞유리가 밀려 올라와 잠긴다
for a,p in((8.93,-.5),(9.07,.5)): P(clunk(.36,.5),o(a),.62,p); t=T(.35); P(lp(np.tanh(3*np.sin(2*np.pi*100*t)),900)*np.exp(-t*8),o(a),.30,p)
P(clunk(.5),o(9.38),.6)
d=D-o(9.35); t=T(d); f=np.interp(t,[0,.16,.55,1.2,1.9,d],[17,24,66,40,29,27]); ph=2*np.pi*np.cumsum(f)/SR; bl=sum(np.sin(k*ph+k*k*.7)*a for k,a in((1,1.),(1.5,.8),(2,.85),(3,.7),(4,.5),(4.5,.35),(6,.3),(8,.2),(12,.1))); en=np.tanh(1.7*bl*(1+.35*np.sin(ph*.5)))+bp(nz(d)[:len(t)],90,700)*.5*(1+np.sin(ph*1.5))
P(lp(en,1500)*np.interp(t,[0,.12,.5,1.2,1.9,d],[0,.7,1,.6,.42,.38]),o(9.35),.72); Q(motor(.40,30,10),o(9.33),.5)
Q(hydra(1.3,47),o(9.98),.34,.3); Q(motor(1.3,13,11),o(9.98),.26,.3); P(clunk(.45),o(9.95),.55,.3); P(clunk(.4),o(11.25),.45,.3)
# 변신 내내 깔리는 기계실 울림
a,b=o(2.12),o(8.18); d=b-a+.2; t=T(d); ph=2*np.pi*21*t; bed=np.tanh(1.6*(np.sin(ph)+.8*np.sin(2*ph+.4)+.6*np.sin(3*ph+1)+.4*np.sin(5*ph)))*(.8+.2*np.sin(2*np.pi*2.6*t))+bp(nz(d)[:len(t)],70,420)*.7; Q(lp(bed,520)*np.minimum(1,t*2)*np.minimum(1,(d-t)*5),a,.20)
# ---------- 배경음악: 느리고 낮은 라 음 위에 큰북과 모루, 컷이 바뀌는 순간에 맞춘다 ----------
R=lambda s:36.708*2**(s/12)
def saw(f,d): t=T(d); return sum(2*((f*(1+k*.004)*t+.31*k)%1)-1 for k in(-2,-1,0,1,2))/5
def drum(g=1): t=T(1.1); return np.tanh(2*(np.sin(2*np.pi*(43*t+3.4*(1-np.exp(-t*20))))*np.exp(-t*4.5)+lp(nz(1.1)[:len(t)],420)*np.exp(-t*26)*1.4))*g
def low_brass(fs,d,op=700): t=T(d); e=np.minimum(1,t*9)*np.minimum(1,(d-t)*4); x=sum(saw(f,d) for f in fs)/len(fs)**.6; return np.tanh(1.6*(lp(x,260)*1.3+lp(x,op)*np.exp(-t*1.2)*.9))*e
B=BG.put; C=[2.10,3.08,4.38,5.30,6.36,7.26]; t=T(1.5); B(low_brass([R(0),R(7),R(12)],1.7,520),RS,.36); [B(drum(g_),RS+x_,.6) for x_,g_ in((0,.8),(.63,.6),(1.267,1.))]; B(lp(saw(R(0),1.5)+saw(R(12),1.5)*.4,220)*np.sin(np.pi*t/1.5),0,.35)
for a,b,ch in zip(C,C[1:]+[8.18],((0,12),(0,12,15),(-4,8,12),(3,15),(5,17,12),(7,19,14))):
    x0,x1=o(a),o(b); d=x1-x0+.12; B(low_brass([R(c) for c in ch],d,520+60*len(ch)),x0,.42); k=max(2,round((x1-x0)/.62)); 
    for i in range(k): B(drum(1 if i==0 else .72),x0+i*(x1-x0)/k,.62)
    for i in range(k*2): 
        if i%2: B(drum(.4),x0+i*(x1-x0)/k/2,.5,.3*(-1)**(i//2))
t=T(o(9.80)-o(8.30)); u=t/t[-1]; B(bp(nz(len(t)/SR+.01)[:len(t)],120,1500)*u**2.2+np.sin(2*np.pi*np.cumsum(55*2**(u*1.6))/SR)*.7*u**1.5,o(8.30),.42)
for q in(.72,.54,.38,.24,.12): B(drum(.8),o(9.80)-q,.6)
x=o(9.80); LOW.put(boom(2.6,34),x,1.3); B(drum(1.4),x,1.); P(clunk(1.,1.8,1.6),x,.85); B(low_brass([R(0),R(12),R(19),R(24),R(28)],2.85,1500),x,.82)
for q in(.62,1.24,1.86): B(drum(.8),x+q,.55)
# ---------- 기합: 낮은 목소리 ----------
d=.50; t=T(d); f0=np.interp(t,[0,.06,.16,.5],[118,158,148,84])*(1+.014*np.sin(2*np.pi*29*t)); ph=np.cumsum(f0)/SR; gl=lp(2*(ph%1)-1,2600); br=nz(d)[:len(t)]
src=gl*np.interp(t,[0,.05,.08,.30,.5],[0,.05,1,.8,0])+br*np.interp(t,[0,.02,.07,.13,.5],[0,.5,.32,.10,.04]); v=sum(bp(src,f/1.14,f*1.14)*g for f,g in((640,1),(1080,.75),(2450,.30),(3300,.15))); VO.put(np.tanh(nrm(v)*2),x+.07,.62)
# ---------- 공간: 지붕 있는 콘크리트 승하차장 ----------
t=T(1.1); ir=[lp(rng.normal(0,1,len(t)),1900)*np.exp(-t*5.2)*np.minimum(1,t*60) for _ in(0,1)]; ir=[i_/np.sqrt((i_**2).sum()) for i_ in ir]
def room(x,w): return np.stack([x[c]+fftconvolve(x[c],ir[c])[:n]*w for c in(0,1)])
hit=FX.b.copy(); e=np.convolve(np.abs(hit).max(0),np.ones(1200)/1200,'same'); ct=CT.b/(1+7*e); fx=room(hit*1.45+ct*.27,.17); fx=np.stack([c+bp(c,180,1400)*.45 for c in fx]); fx=np.tanh(fx*.62)/.62                     # 낮은 쪽을 두텁게 하고 살짝 찌그러뜨린다
env=np.convolve(np.abs(fx).max(0),np.ones(2400)/2400,"same"); duck=1/(1+1.6*env)
s=fx*.82+LOW.b*.40+room(np.stack([hp(c,48)+bp(c,120,700)*.8 for c in BG.b]),.18)*.27*duck+room(VO.b,.35)*.85+np.stack([lp(rng.normal(0,1,n),400)*.035 for _ in(0,1)])
s=np.stack([hp(hp(c,38),32) for c in s]); s=np.tanh(s*.70); k=int(.4*SR); s[:,-k:]*=np.linspace(1,0,k); s=s/np.abs(s).max()*.93
for nm,x_ in(("snd9.wav",s),("fx9.wav",np.tanh(fx*.5)),("bg9.wav",np.tanh(BG.b*.5))): w=wave.open(nm,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x_.T*32000).astype("<i2").tobytes()); w.close()
print("남긴 물림",len(keep),"/",len(EV))
