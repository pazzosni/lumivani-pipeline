import build2 as build,sys,soundfile as sf,numpy as np
m=build.mix(); sf.write('_build2/chk.wav',m,48000,subtype='FLOAT'); o=m-build.VO
for l in build.LN:
    a,b=int(l['start']*48000),int((l['start']+l['dur'])*48000); r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9); print(l['i']+1,'목소리-나머지 %.1f dB'%(r(build.VO[a:b])-r(o[a:b])))
