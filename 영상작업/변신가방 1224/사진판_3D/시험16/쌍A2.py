"""용어쌍15/A2_장_끔.png(틈 그늘만 끔), A2_장_켬.png(hd12ag). python 쌍A2.py off|on"""
import os,sys,numpy as np,cv2
M=sys.argv[1]; FS=(228,300,392,585); O='용어쌍15'
rd=lambda p:cv2.imdecode(np.fromfile(p,'u1'),1)
def wr(p,a): cv2.imencode('.png',a)[1].tofile(p)
if M=='off':
    os.environ['OFF']='A'; import ao13,lamp13 as l,grade13 as g
    for f in FS:
        b=ao13.fix(rd(f'hd12/{f:04d}.png'),f)
        if f>=486:
            n=range(f-2,f+3); A={k:l.raw(rd(f'hd12a/{k:04d}.png'),k) for k in n}   # 번짐 세기는 완성 장과 같게(쌍마무리15와 같은 방식)
            b=l.lamp(b,f,[(*A[f][j][:3],np.mean([A[k][j][3] for k in n]),A[f][j][4]) for j in range(2)])
        wr(f'{O}/A2_{f}_끔.png',g.grade(b,f)); print(f,'끔',flush=True)
else:
    rows=[]
    for f in FS:
        a,b=rd(f'{O}/A2_{f}_끔.png'),rd(f'hd12ag/{f:04d}.png'); wr(f'{O}/A2_{f}_켬.png',b); d=np.abs(a.astype(int)-b).max(2); print(f,'차이 평균 %.2f, 12 넘는 넓이 %.1f%%'%(d.mean(),(d>12).mean()*100)); rows.append(np.hstack([cv2.resize(t,(405,720),interpolation=cv2.INTER_AREA) for t in(a,b)]))
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(rows[:2]),np.hstack(rows[2:])]))
