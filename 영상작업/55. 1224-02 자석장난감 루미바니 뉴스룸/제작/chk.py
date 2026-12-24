# 완성본 소리에서 대사가 자막 시간표와 맞는지 재기:  run.py chk.py 완성본.mp4
import soundfile as sf, subprocess, numpy as np, json, sys
from scipy.signal import correlate
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[-1],'-ac','1','-ar','24000','_build/chk.wav'])
a,r=sf.read('_build/chk.wav'); print('길이',len(a)/r)
L=json.load(open('timeline.json',encoding='utf-8')); L=L if isinstance(L,list) else L.get('lines') or L['L']
for l in L:
    v,vr=sf.read(f"_build/l{l['i']}.wav"); s=int((l['start']-.2)*r); pad=max(0,-s); seg=np.r_[np.zeros(pad),a[max(0,s):s+len(v)+int(.4*r)]]
    if len(seg)<=len(v): seg=np.r_[seg,np.zeros(len(v)-len(seg)+int(.4*r))]
    c=correlate(seg,v,'valid'); print(l['i'],round((c.argmax()/r-.2)*1000),'ms',end=' | ')
v=np.abs(sf.read('_build/l0.wav')[0]); print('\n첫소리',round(np.argmax(v>.02)/24000,3)); n=L[-1]['i']; v=np.abs(sf.read(f'_build/l{n}.wav')[0]); print('마지막 말 끝',round(L[-1]['start']+np.max(np.nonzero(v>.02))/24000,2))
