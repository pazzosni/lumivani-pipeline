"""python film.py 시작초 끝초 배율 샘플 [gpu]  : frames/ 에 30fps로 한 장씩 (이미 있으면 건너뜀). 이 폴더 안에서 실행"""
import sys,time; from rig2 import *
A0,A1,SC,SPP=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); os.makedirs("frames",exist_ok=True)
setup(round(W*SC),round(H*SC),SPP,"gpu" in sys.argv); border(0,560,928,1330)
for fr in range(round(A0*30),round(A1*30)+1):
    o=os.path.join(HERE,"frames",f"{fr:04d}.png")
    if os.path.exists(o): continue
    s=time.time(); render(fr/30,o,True); print("장",fr,round(time.time()-s,1),"초",flush=True)
