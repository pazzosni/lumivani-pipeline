import numpy as np
exec(open('/tmp/snd/snd.py').read().split('# 버튼')[0].replace('D=7.8','D=8.0').replace('(t+.6)','t'))
def boom(f,d): t=T(d); return np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*14))/14))*np.exp(-t*4.5)*1.2+lp(rng.normal(0,1,len(t)),220)*np.exp(-t*7)*2.2+bp(rng.normal(0,1,len(t)),900,5000)*np.exp(-t*22)*.8
def whoosh(d,a,b): t=T(d); u=t/d; n_=rng.normal(0,1,len(t)); return (bp(n_,a,a*3)*(1-u)+bp(n_,b,b*3)*u)*np.sin(np.pi*u**1.6)**2
def groan(d,f): t=T(d); m=1+.06*np.sin(2*np.pi*3.1*t)+.03*np.cumsum(rng.normal(0,1,len(t)))/np.sqrt(len(t)); ph=2*np.pi*np.cumsum(f*m)/SR; return lp(np.tanh(3*(np.sin(ph)+.6*np.sin(2.02*ph)+.4*np.sin(3.1*ph))),900)*np.sin(np.pi*t/d)**.7
def ratchet(d,r0,r1,f,g_,t0,p):
    x=0
    while x<d: u=x/d; put(clank(f*rng.uniform(.85,1.2),.10),t0+x,g_*rng.uniform(.6,1),p*np.cos(u*3)); x+=1/(r0+(r1-r0)*u)
put(clank(1250,.15),.18,.55,-.3); put(clank(1500,.15),.26,.55,.3); put(servo(.5,150,320),.34,.35); put(thud(85,.35),.80,.8); put(clank(420,.4),.80,.5)
ratchet(.75,18,34,1500,.22,.82,.4); put(whoosh(.7,300,1200),.95,.5); put(servo(.8,180,620),.9,.35); put(clank(300,.5),1.35,.6); put(boom(60,.6),1.38,.5)
ratchet(1.0,20,30,900,.22,1.6,.6); put(servo(1.0,120,360),1.55,.4,-.2); put(groan(1.0,52),1.6,.28); put(boom(48,1.0),2.42,1.05); put(clank(210,.7),2.43,.6)
put(groan(1.5,40),2.5,.42); put(servo(1.1,140,520),2.55,.42,.2); put(servo(.9,260,700),2.95,.25,-.5); ratchet(1.6,26,16,760,.24,2.55,.7); put(whoosh(.5,200,700),3.0,.35)
for x in(2.8,3.05,3.3,3.45,3.7,3.95): put(clank(rng.uniform(220,520),.5),x,.42,rng.uniform(-.6,.6)); put(thud(70,.3),x,.35)
put(servo(.6,500,200),3.7,.3,.4); put(whoosh(.85,250,1500),4.15,1.0); put(groan(.8,60),4.15,.35)
put(boom(38,1.6),4.93,2.1); put(clank(160,1.0),4.94,.9); put(clank(330,.6),4.98,.6,.4); put(boom(50,.7),5.22,.7)
t=T(1.0); put(bp(rng.normal(0,1,len(t)),1500,6500)*np.exp(-t*4)*(rng.random(len(t))>.9985).astype(float)*0+bp(rng.normal(0,1,len(t)),2500,8000)*np.exp(-t*5),5.0,.12)
for i in range(26): x=5.24+i*.052+rng.uniform(0,.02); put(clank(rng.uniform(500,1500),.22),x,.34*(1-.3*i/26),-.5+i/26); put(slide(.16),x-.1,.12,-.5+i/26)
put(thud(58,.6),6.55,.8); put(clank(260,.5),6.55,.5)
t=T(.5); put(np.sin(2*np.pi*(300*t+500*t*t))*np.exp(-t*7),6.95,.12); put(clank(2600,.1),6.97,.25)
t=T(1.05); f=np.interp(t,[0,.12,.38,1.05],[40,50,105,60]); ph=2*np.pi*np.cumsum(f)/SR; en=np.tanh(1.4*sum(np.sin(k*ph+k*k*.7)*a for k,a in((1,.8),(1.5,.6),(2,.7),(3,.5),(4,.35),(6,.22),(8,.12))))*(1+.25*np.sin(ph*.5)); put(lp(en,1500)*np.interp(t,[0,.1,.36,.7,1.05],[0,.5,1,.6,.45]),6.95,.7)
def room(x):
    o=x.copy()
    for d,g in((.027,.24),(.053,.18),(.091,.13),(.147,.09),(.23,.05)): k=int(d*SR); o[k:]+=lp(x,2600)[:-k]*g
    return o
L,Rr=room(L),room(Rr); amb=lambda:lp(rng.normal(0,1,n),420)*.08
s=np.stack([L+amb(),Rr+amb()],1); s=np.tanh(s*.75); k=int(.15*SR); s[-k:]*=np.linspace(1,0,k)[:,None]
w=wave.open("mech.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s*.9*32767).astype("<i2").tobytes()); w.close()
