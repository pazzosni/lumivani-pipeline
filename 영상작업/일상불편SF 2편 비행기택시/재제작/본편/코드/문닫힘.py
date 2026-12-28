"""3번 뒷부분: 문이 레일을 따라 미끄러져 닫히고, 마지막에 안쪽으로 눌리며 패킹이 납작해진다.
python 문닫힘.py 0 시작그림 (닫힌 모습의 바탕) / python 문닫힘.py 1 시작그림 닫힌그림 all|프레임들  -> _작업/3b"""
import 옮김; from 움직임 import *
E=1e-4; N=57; cam=CAM["3"]
def door(t):                                                         # 천천히 밀리기 시작해 속도를 유지하다가 닫히며 멈춘다
    x=min(max((t-3)/41,0),1); return max(1-(x*x*(3-2*x)),E)
def main():
    m,a=sys.argv[1:3]; d=pa("_작업/3b"); os.makedirs(d,exist_ok=True); s0=P3(1,None,0); W,H=1080,1920
    L=[(a,s0)]
    if m=="1": L.append((sys.argv[3],P3(E,None,0)))
    M=Mover(cam,L,a); ID0=M.L[0][2]; base=rd(a,W,H)[0].permute(1,2,0)
    i0=[i for i,(p,q) in enumerate(zip(s0.o,P3(.5,None,0).o)) if (p[2]-q[2]).abs().max()>1e-3]; print("움직이는 물체",i0)
    옮김.CR[:]=[(.28,.36,.92,.70)]
    fr=[N-1] if m=="0" else list(range(N)) if sys.argv[4]=="all" else list(map(int,sys.argv[4].split(",")))
    for f in fr:
        sc=P3(door(f),None,0); sc.t=0; o=M.frame(sc,disc=False).permute(1,2,0); ID=trace(sc,cam,W,H,None)[0]; mv=torch.zeros_like(ID0,dtype=torch.bool)
        for i in i0: mv|=(ID==i)|(ID0==i)
        k=mv.float()[None,None]; k=NF.max_pool2d(k,5,1,2); k=NF.interpolate(k,(1280,720),mode="area")[0,0,...,None]; b=NF.interpolate(base.permute(2,0,1)[None],(1280,720),mode="area")[0].permute(1,2,0)
        r=b*(1-k)+o*k; save(r.permute(2,0,1),"그림/3_닫힘밑.png" if m=="0" else "_작업/3b/%03d.png"%f); print(f,round(door(f),3),"못 찾은 %.3f"%M.miss,flush=True)
main()
