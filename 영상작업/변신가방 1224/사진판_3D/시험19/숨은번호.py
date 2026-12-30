import sys,numpy as np,comp12 as c
for f in [368,485][int(sys.argv[1])::int(sys.argv[2])]:
    d=sys.argv[3] if len(sys.argv)>3 else "ps"
    e={k.split('.',1)[-1]:v for k,v in c.exr(c.J(d,f"{f:04d}.exr")).items()}; o=np.rint(np.nan_to_num(e["oid.X"])).astype(int); h=np.load(c.J(d,f"{f:04d}.npz"))["hid"]; o[(o<0)|(o>len(h))]=0; n=int(np.r_[False,h][o].sum()); print(f,n,flush=True)
