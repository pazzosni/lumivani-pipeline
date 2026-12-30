"""끔/켬 짝을 용어쌍15 에 저장. 끔은 끈 바탕에 완성 장과 같은 합성·전조등·색 보정을 한다"""
import os,numpy as np,comp12 as c,lamp13 as l,grade13 as g
O='용어쌍15'; os.makedirs(O,exist_ok=True); rd=lambda p:c.rd(p)[...,:3]; ps0=c.ps
def still(f,d="ps"): a=ps0(f,d); a['Ma']=a['Mb']=a['M']; a['VPa']=a['VPb']=a['VP']; return a
def fin(b,f,t):
    if f<486:
        ct=c.Cut(c.cutof(f)); p=f'smoke/{f:04d}.png'
        if t=='M': c.ps=still
        b=c.comp(f,b,ct,c.rd(p) if os.path.exists(p) else None) if ct.ks else b; c.ps=ps0
    elif t!='V':
        lo,hi=[(x,y) for x,y in((486,503),(503,521),(521,605)) if x<=f<y][0]; n=[k for k in range(f-2,f+3) if lo<=k<hi]; A={k:l.raw(rd(f'hd12/{k:04d}.png'),k) for k in n}   # 번짐 세기는 완성 장의 것과 같게
        b=l.lamp(b,f,[(*A[f][j][:3],np.mean([A[k][j][3] for k in n]),A[f][j][4]) for j in range(2)])
    return b
for t,fs in(('M',(79,197,545)),('V',(500,585)),('N',(300,392)),('A',(228,392)),('D',(202,228)),('H',(228,392))):
    for f in fs:
        b=rd(f'끔바탕/{t}/{f:04d}.png'); n=f'{O}/{t}_{f}'; off=g.grade(fin(b,f,t),f); on=rd(f'hd12g/{f:04d}.png')
        c.wr(n+'_끔.png',off); c.wr(n+'_켬.png',on); d0=np.abs(off.astype(int)-on).max(2)
        x,y=g.grade(b,f),g.grade(rd(f'hd11/{f:04d}.png'),f); d1=np.abs(x.astype(int)-y).max(2)
        if t in'NADH': c.wr(n+'_바탕_끔.png',x); c.wr(n+'_바탕_켬.png',y)
        print(t,f,'완성 차이 %.2f 넓이 %.1f%%'%(d0.mean(),(d0>12).mean()*100),'| 바탕 차이 %.2f 넓이 %.1f%%'%(d1.mean(),(d1>12).mean()*100),flush=True)
for f in(228,585): c.wr(f'{O}/G_{f}_끔.png',rd(f'{"hd12" if f<486 else "hd12L"}/{f:04d}.png')); c.wr(f'{O}/G_{f}_켬.png',rd(f'hd12g/{f:04d}.png'))
print(len(os.listdir(O)),'장')
