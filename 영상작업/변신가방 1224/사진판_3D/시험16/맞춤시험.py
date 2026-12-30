# 맞추기 시작 단계를 바꾸면 점수가 어떻게 되는지만 본다. 파일은 바꾸지 않는다
import sys,inspect,numpy as np,cv2,comp12 as c
src=inspect.getsource(c.align).replace("for s in(8,4,2):","for s in SS:")
f,n=int(sys.argv[1]),sys.argv[2]; r=c.rd(c.J("key",f"{f:04d}.png"))[...,:3]; a=c.ps(f); m=(a["oid"]>0)&~a["emi"]; q0=c.rd(c.J("그림12",n+".png"))
for SS in((8,4,2),(4,2),(2,),(16,8,4,2),()):
    g=dict(c.__dict__,SS=SS); exec(src,g); o,q,M=g["align"](q0,r); s=float(q[m].mean()); s-=.15*float((q[m]<.35).mean()); print(n,SS,"%.3f"%s,M[:,2].round(1),flush=True)
