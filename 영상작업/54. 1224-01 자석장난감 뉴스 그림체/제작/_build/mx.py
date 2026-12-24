import sys,numpy as np; sys.argv=["x","none"]; import build as b
m=b.mix(); r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
print(b.EP,"voice",round(r(b.VO),1),"fx all",round(r(m),1),"hook fx",round(r(m[:2*48000]),1),"hook voice",round(r(b.VO[:2*48000]),1),"5-6s fx",round(r(m[5*48000+24000:7*48000]),1),"peak",round(np.abs(m+b.VO).max(),2))
