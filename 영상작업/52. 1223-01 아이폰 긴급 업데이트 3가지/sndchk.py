# 훅 구간 나레이션 : 효과음 크기 비교(0.1초마다, 200~5000Hz)
import sys,os;sys.path.insert(0,os.getcwd());sys.path.insert(0,r"H:\LUMIVANI\tools\kokoro_py")
import build_1223 as b,numpy as np,soundfile as sf
SR=48000;V=np.zeros(3*SR+SR);sp=[]
for l in b.L:
    s,sr=sf.read(f"_build/l{l['i']}.wav");s=b.rs24(s,sr);sp.append(s)
    if l["i"]<2: i=int(l["start"]*SR);V[i:i+len(s)]+=s[:len(V)-i]
V*=.11/np.sqrt(np.mean(np.concatenate(sp)**2));h=b.hook_sound();env=np.convolve(np.abs(V[:len(h)]),np.ones(2400)/2400,"same");d=1-.42*np.clip(env/.06,0,1);B=int(b.BURST*SR);d[B:B+int(.06*SR)]=1;h=h*d
def bp(x):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F[(f<200)|(f>5000)]=0;return np.fft.irfft(F,len(x))
db=lambda x,i:20*np.log10(np.sqrt(np.mean(x[i*4800:i*4800+4800]**2))+1e-5)
v=V[:len(h)];vb,hb=bp(v),bp(h);print("peak",abs(h).max(),abs(h+v).max());print("t  말 효과(전체) 효과(말대역) 차이")
for i in range(30): print(f"{i/10:.1f} {db(v,i):.0f} {db(h,i):.0f} {db(hb,i):.0f} {db(vb,i)-db(hb,i):+.0f}",end=" | ")
