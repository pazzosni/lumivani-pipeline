"""캐리어 변신 시험 소리(10.5초). 효과음·배경음악 모두 직접 합성. 기합은 hah.wav 가 있으면 그것을, 없으면 합성음을 쓴다"""
import numpy as np, os, wave
exec(open(os.environ.get('SNDLIB','/tmp/snd/snd.py')).read().split('# 버튼')[0].replace('D=7.8','D=10.5').replace('(t+.6)','t'))
nz=lambda d:rng.normal(0,1,int(SR*d)); hp=lambda x,a:sosfilt(butter(2,a,"high",fs=SR,output="sos"),x)
def boom(f,d): t=T(d); return np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*14))/14))*np.exp(-t*4.5)*1.2+lp(nz(d),220)[:len(t)]*np.exp(-t*7)*2.2+bp(nz(d),900,5000)[:len(t)]*np.exp(-t*22)*.8
def whoosh(d,a,b): t=T(d); u=t/d; x=nz(d)[:len(t)]; return (bp(x,a,a*3)*(1-u)+bp(x,b,b*3)*u)*np.sin(np.pi*u**1.6)**2
def hiss(d,k=4): t=T(d); x=nz(d)[:len(t)]; return (hp(x,2600)*.5+bp(x,700,3000)*.35)*np.minimum(1,t*60)*np.exp(-t*k)
def pump(d,f=38): t=T(d); m=.5+.5*np.sin(2*np.pi*9*t); return lp(np.tanh(2.5*np.sin(2*np.pi*f*t)*(.6+.4*m))+nz(d)[:len(t)]*.25*m,420)*np.sin(np.pi*t/d)**.5
def beep(f,d): t=T(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.minimum(1,t*400)*np.minimum(1,(d-t)*200)
def ratchet(t0,d,r0,r1,f,g,p=0):
    x=0
    while x<d: u=x/d; put(clank(f*rng.uniform(.85,1.2),.09),t0+x,g*rng.uniform(.6,1),p*np.cos(u*3)); x+=1/(r0+(r1-r0)*u)
# 1단계: 인식음, 손잡이 수납, 걸쇠, 증기
put(clank(2400,.06),.62,.22); put(beep(1760,.07),.66,.13); put(beep(2349,.12),.80,.15); put(servo(.25,300,620),1.18,.38); put(clank(900,.16),1.40,.6); put(thud(90,.25),1.40,.5)
t=T(.35); put(np.sin(2*np.pi*(240*t+700*t*t))*np.sin(np.pi*t/.35)**2,1.34,.09)
for k,(f,p) in enumerate(((620,-.5),(560,.5),(700,-.2),(480,.3))): put(clank(f,.28),1.59+.028*k,.62,p)
put(thud(70,.4),1.60,.9); put(hiss(1.0,3.6),1.62,.55,-.3); put(hiss(.9,4),1.70,.45,.4)
# 2단계: 갈라짐, 부채, 뼈대, 바퀴
put(boom(62,.7),2.12,.9); put(clank(300,.5),2.12,.8); put(whoosh(.45,300,1400),2.0,.6); ratchet(2.16,.36,34,46,1500,.26,.5); put(servo(.55,260,820),2.38,.36,-.2); put(pump(1.0,40),2.38,.55); ratchet(2.5,.5,24,40,820,.30,.6); put(clank(420,.35),2.86,.5,.4)
put(servo(.60,140,560),2.62,.42,.3); put(whoosh(.40,200,900),2.92,.6,.2); put(boom(42,1.2),3.30,2.0); put(clank(190,.8),3.30,.9,.2); put(clank(360,.5),3.33,.6,-.3); t=T(.6); put(bp(nz(.6)[:len(t)],400,3500)*np.exp(-t*7),3.31,.35); put(servo(.3,90,60),3.36,.3); put(hiss(.35,8),3.42,.25)
# 3단계: 속몸 판(드르륵), 겉판(철컥)
ratchet(3.55,.85,40,62,1050,.24,.7); ratchet(3.62,.80,22,34,520,.26,-.6); put(pump(.9,46),3.6,.4); put(servo(.8,200,680),3.55,.28); put(whoosh(.8,250,1200),3.7,.55); put(thud(60,.5),4.40,.9); put(clank(280,.5),4.40,.6)
for k,(x,f) in enumerate(((4.86,430),(4.93,560),(5.01,380),(5.08,640),(5.15,480),(5.23,340),(5.30,590),(5.38,420),(5.45,310),(5.52,520))): p=(-1)**k*.45; put(whoosh(.22,500,1700),x-.22,.32,p); put(clank(f,.35),x,.62,p); put(thud(72,.25),x,.5,p); put(clank(f*2.6,.1),x+.03,.25,p)
put(whoosh(.3,500,2600),5.46,.6); put(clank(1500,.12),5.71,.8,-.3); put(clank(760,.3),5.72,.9); put(boom(52,.7),5.72,1.1); put(clank(1700,.12),5.78,.75,.4); put(clank(640,.3),5.79,.6,.4); put(hiss(.6,5.5),5.74,.6)
# 4단계: 에너지 파동, 전조등, 후미등, 문
t=T(.75); u=t/.75; put((np.sin(2*np.pi*np.cumsum(180+900*u**1.5)/SR)*.4+np.sin(2*np.pi*np.cumsum(363+1810*u**1.5)/SR)*.2+bp(nz(.75)[:len(t)],1500,6000)*.10)*np.sin(np.pi*u)**.8*(1+.4*np.sin(2*np.pi*27*t)),5.92,.42)
put(beep(2960,.05),6.50,.08); 
for x,p in((6.58,-.5),(6.72,.5)): put(clank(2600,.09),x,.4,p); t=T(.30); put(np.sin(2*np.pi*(500*t+900*t*t))*np.exp(-t*12),x,.2,p); put(thud(66,.25),x,.45,p)
put(clank(1900,.08),7.03,.35); put(thud(58,.35),7.05,.6); put(clank(820,.15),7.60,.45,.3); put(hiss(.9,3.8),7.62,.40,.3); put(servo(1.05,110,230),7.66,.26,.3); put(clank(520,.25),8.72,.30,.3); put(servo(.75,160,240),8.36,.12,.2); put(clank(700,.12),9.12,.20,.2)
# 시동과 공회전
d=3.5; t=T(d); f=np.interp(t,[0,.10,.42,.9,1.4,3.5],[36,48,118,70,52,50]); ph=2*np.pi*np.cumsum(f)/SR; en=np.tanh(1.4*sum(np.sin(k*ph+k*k*.7)*a for k,a in((1,.8),(1.5,.6),(2,.7),(3,.5),(4,.35),(6,.22),(8,.12))))*(1+.25*np.sin(ph*.5)); put(lp(en,1500)*np.interp(t,[0,.08,.40,.9,1.4,3.5],[0,.6,1,.55,.36,.32]),7.0,.60)
FX=np.stack([L.copy(),Rr.copy()]); L[:]=0; Rr[:]=0
# 배경음악: 라단조, 150bpm. 1.10 멈춤 -> 2.12 시작 -> 3.30 -> 4.55 상승 -> 5.72 -> 7.45 해소
def saw(f,d,det=.004): t=T(d); return sum(2*((f*(1+k*det)*t+.31*k)%1)-1 for k in(-2,-1,0,1,2))/5
def drum(g=1): t=T(.6); return (np.sin(2*np.pi*(55*t+4.2*(1-np.exp(-t*22))))*np.exp(-t*7)*1.3+lp(nz(.6)[:len(t)],900)*np.exp(-t*40)*1.2+bp(nz(.6)[:len(t)],1500,5000)*np.exp(-t*70)*.3)*g
def brass(fs,d,g=1,op=1500): t=T(d); e=np.minimum(1,t*22)*np.minimum(1,(d-t)*8)*(.65+.35*np.exp(-t*3)); x=sum(saw(f,d) for f in fs)/len(fs)**.6; return (lp(x,380)*1.1+lp(x,op)*np.exp(-t*2.2)*.8)*e*g
B_=60/150; D2=73.416; r=lambda s:D2*2**(s/12)
t=T(1.15); put(lp(saw(r(0),1.15)+saw(r(12),1.15)*.5,300)*np.sin(np.pi*t/1.15)**1.2,0,.20)
seq=[0,0,12,0,3,0,12,0,0,0,10,0,7,0,5,3]; x=2.12; k=0
while x<7.28:
    lift=0 if x<4.55 else (3 if x<5.72 else 5); g=.16+.16*min(1,(x-2.12)/3.6); tt=T(.11); put(lp(saw(r(seq[k%16]+lift),.11),700+260*(x-2.12))*np.exp(-tt*16),x,g*2.0,.25*(-1)**k)
    if k%4==0: put(drum(),x,.55+.25*(x>4.5))
    if k%8 in(3,6): put(drum(.6),x,.4,.3)
    if x>4.5 and k%2: tt=T(.05); put(hp(nz(.05)[:len(tt)],6000)*np.exp(-tt*90),x,.10,-.3)
    x+=B_/4; k+=1
put(brass([r(0),r(7),r(12)],1.0),2.12,.42); put(brass([r(-4),r(3),r(8)],1.15),3.30,.52); put(brass([r(3),r(10),r(15)],1.1),4.55,.55); put(brass([r(5),r(12),r(17),r(20)],1.35,op=2200),5.72,.62)
t=T(1.35); u=t/1.35; put(bp(nz(1.35)[:len(t)],600,7000)*u**2.4+np.sin(2*np.pi*np.cumsum(220*2**(u*2))/SR)*.25*u**2,6.05,.42)
for q in(6.92,7.02,7.12,7.20,7.27): put(drum(.8),q,.55)
put(boom(36,2.2),7.45,1.9); put(drum(1.3),7.45,1); put(brass([r(0),r(7),r(12),r(16),r(19),r(24)],2.7,op=3200),7.45,.95); t=T(2.8); put(hp(nz(2.8)[:len(t)],3500)*np.exp(-t*2.1),7.45,.22)
for q in(8.25,8.65,9.05): put(drum(.8),q,.45)
put(brass([r(0),r(7),r(12),r(16)],1.2,op=1200),9.25,.45); put(drum(1.2),9.25,.8)
BG=np.stack([L.copy(),Rr.copy()]); L[:]=0; Rr[:]=0
# 기합
if os.path.exists('hah.wav'):
    w=wave.open('hah.wav'); v=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768; v=v.reshape(-1,w.getnchannels()).mean(1); v=np.interp(np.arange(int(len(v)*SR/w.getframerate()))*w.getframerate()/SR,np.arange(len(v)),v); a=np.abs(v)>.04*np.abs(v).max(); i=np.where(a)[0]; v=v[i[0]:i[-1]]; v=v/np.abs(v).max()
else:
    d=.42; t=T(d); f0=np.interp(t,[0,.06,.14,.42],[165,215,205,120])*(1+.012*np.sin(2*np.pi*31*t)); ph=np.cumsum(f0)/SR; gl=2*(ph%1)-1; gl=lp(gl,3200); br=nz(d)[:len(t)]
    src=gl*np.interp(t,[0,.05,.08,.25,.42],[0,.05,1,.8,0])+br*np.interp(t,[0,.02,.07,.12,.42],[0,.5,.35,.10,.05]); v=sum(bp(src,f/1.13,f*1.13)*g for f,g in((760,1),(1230,.75),(2650,.35),(3500,.2))); v=np.tanh(v/np.abs(v).max()*1.8)
put(v,7.52,.85)
VO=np.stack([L.copy(),Rr.copy()])
def room(x):
    o=x.copy()
    for d,g in((.027,.20),(.053,.15),(.091,.11),(.147,.08),(.23,.05)): k=int(d*SR); o[k:]+=lp(x,2600)[:-k]*g
    return o
env=np.convolve(np.abs(FX).max(0),np.ones(2400)/2400,'same'); duck=1/(1+1.1*env)      # 효과음이 칠 때 음악을 잠깐 낮춘다
FX=np.stack([room(c) for c in FX]); VO=np.stack([room(c) for c in VO]); amb=np.stack([lp(rng.normal(0,1,n),420)*.05 for _ in(0,1)])
s=(FX*.80+BG*.62*duck+VO*.9+amb).T; s=np.tanh(s*.85); k=int(.35*SR); s[-k:]*=np.linspace(1,0,k)[:,None]; s/=max(1,np.abs(s).max()/.94)
for nm,x in(("snd6.wav",s),("fx6.wav",np.tanh(FX.T*.6)),("bg6.wav",np.tanh(BG.T*.6))): w=wave.open(nm,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32000).astype("<i2").tobytes()); w.close()
