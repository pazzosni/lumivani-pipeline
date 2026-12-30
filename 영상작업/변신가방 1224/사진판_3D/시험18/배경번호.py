import sys,numpy as np,comp12 as c
for f in range(33,486)[int(sys.argv[1])::int(sys.argv[2])]:
    e={k.split('.',1)[-1]:v for k,v in c.exr(c.J("ps",f"{f:04d}.exr")).items()}; Z=e["Depth.Z"] if "Depth.Z" in e else e["Depth.V"]; n=int(((Z>1e9)&(np.nan_to_num(e["oid.X"])>.99)).sum())
    if n: print(f,n,flush=True)
