"""python 따라합성15.py k n : 252~485 를 바탕이 나오는 대로 합성(다음 장이 생기면 앞 장은 다 써진 것으로 본다)"""
import sys,os,time,comp12 as c
k,n=map(int,sys.argv[1:]); ci=-1; t0=time.time()
for f in range(252+k,486,n):
    p=f'hd12/{f:04d}.png'
    if os.path.exists(p): continue
    while not os.path.exists(f'hd11/{f+1:04d}.png'):
        time.sleep(3)
        if time.time()-t0>7200: sys.exit('시간 초과')
    if c.cutof(f)!=ci: ci=c.cutof(f); ct=c.Cut(ci)
    s=f'smoke/{f:04d}.png'; c.wr(p,c.comp(f,c.rd(f'hd11/{f:04d}.png')[...,:3],ct,c.rd(s) if os.path.exists(s) else None)); print('합성',f,round(time.time()-t0),flush=True)
