# comp12.py run 과 같은 합성. 바탕 렌더(hd11)가 나오는 대로 따라간다. python 따라합성.py k n
import sys,os,time,comp12 as c
k,n=int(sys.argv[1]),int(sys.argv[2]); out=c.J("hd12"); os.makedirs(out,exist_ok=True); ci,ct=-1,None
a_,b_=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (33,605)
for f in range(a_,b_)[k::n]:
    p=os.path.join(out,f"{f:04d}.png"); s=c.J("hd11",f"{f:04d}.png")
    if os.path.exists(p): continue
    t0=time.time()
    while not(os.path.exists(s) and time.time()-os.path.getmtime(s)>3):
        if time.time()-t0>900: sys.exit(f"바탕 없음 {f}")
        time.sleep(1)
    b=c.rd(s)[...,:3]
    if c.cutof(f)!=ci: ci=c.cutof(f); ct=c.Cut(ci)
    q=c.J("smoke",f"{f:04d}.png"); c.wr(p,c.comp(f,b,ct,c.rd(q) if os.path.exists(q) else None) if ct.ks else b); print("합성",f,flush=True)
