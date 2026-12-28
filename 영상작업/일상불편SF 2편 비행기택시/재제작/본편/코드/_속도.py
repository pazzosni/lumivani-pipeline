from 움직임 import *
import time
c=C4b(); sc=c.pose(20); 
for a in (0,1):
    torch.cuda.synchronize(); t=time.time(); r=trace(sc,c.cam,1080,1920,False); torch.cuda.synchronize(); print("trace",time.time()-t)
t=time.time(); r=trace(sc,c.cam,270,480,False,130,True); torch.cuda.synchronize(); print("coarse",time.time()-t, len(sc.o))
t=time.time(); q=sc.d(torch.rand(100000,3,device=G)); torch.cuda.synchronize(); print("d 100k",time.time()-t)
t=time.time(); q=sc.d(torch.rand(100,3,device=G)); torch.cuda.synchronize(); print("d 100",time.time()-t)
