"""캐리어 -> 슈퍼카 변신 시험 7. 부품이 하나씩 나와 제자리에 맞물린다(네모 판 덮개 없음).
사용: OUT=폴더 python film7.py 시작 끝 간격 폭 샘플 [gpu]
처음 2.1초(캐리어)와 유리부터 끝까지(8.3초~)는 film6 의 자세를 시간만 옮겨 쓰고, 그 사이는 아래 부품표로 움직인다."""
import os,sys
_H=os.path.dirname(os.path.abspath(__file__)); exec(compile(open(os.path.join(_H,"film6.py")).read().split('if __name__=="__main__":')[0],"film6.py","exec"))
DUR=13.0; NF=390; T_A=2.10; T_B=8.30; SH=2.35; TL=4.30      # SH: 유리 이후 film6 시간과의 차이, TL: 차가 네 바퀴로 내려앉는 순간
OLD=set([o for o,_ in HOOPS]+[p[0] for p in PLATES]+[o for o,_ in CAPS]+[n[0] for n in NOSE]+[o for o,_ in FILL]+[o for o,_ in JD]+[w for _,_,w in WW]+[g for g,_ in WG]+[o for o,_ in BLD]+[HUBF]+CH_)
SUITE=set(SH_+NEO+IN2+[c[0] for c in COR8]+[HND,PAD,CWL,MAN])
ALU=pbr("alu",(.60,.61,.63),1,.24); RED=pbr("red",(.42,.018,.014),.55,.28); GOLD=pbr("gold",(.78,.50,.17),1,.25); ORC=pbr("orc",(.85,.22,.02),0,.45); BLU=pbr("blu",(.03,.13,.42),.9,.28); TAN=pbr("tan",(.20,.085,.035),0,.55); BLK=pbr("blk7",(.025,.026,.03),.2,.42)
exec(compile(open(os.path.join(_H,"real7.py")).read(),"real7.py","exec"))
DSK=pbr("dsk",(.5,.5,.5),1,.3); PSTN=pbr("pst",(.5,.5,.5),1,.3); real(DSK,"turned",(.40,.395,.385),1,.24,.45,.2); real(PSTN,"brushed",(.10,.10,.10),1,.22,.4,.2)
from kit import _pipe as Mesh_raw_pipe
Q7=[CARB,ALU,STEEL[1],COPPER,RED,GOLD,ORC,BLU,TAN,BLK,RUB,CYAN,TITAN,DSK]; cA,aL,dK,cU,rD,gD,oR,bL,tN,bK,rU,cY,tI,dS=range(14)
PARTS=[]                                             # (물체, 시각->행렬 또는 None)
def rod(K,p,q,r,m,n=14):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L_=np.linalg.norm(d); z=d/L_; x=np.cross(z,[0,0,1.] if abs(z[2])<.9 else [1.,0,0]); x/=np.linalg.norm(x); K.cyl((p+q)/2,r,L_,"Z",m,n,np.stack([x,np.cross(z,x),z],1))
def beam(K,p,q,w,h,m):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L_=np.linalg.norm(d); x=d/L_; y=np.cross([0,0,1.],x); y/=np.linalg.norm(y)+1e-9; K.box((p+q)/2,(L_,w,h),m,np.stack([x,y,np.cross(x,y)],1),ch=.2)
def add(nm,K,fn): o=mm(nm,K,Q7); PARTS.append((o,fn)); return o
def go(t,t0,d,k=.06): return antic(t,t0,d,k)
def pin(t,t0,d):
    """당겨졌다가 나가서 살짝 넘치지 않고 딱 멈춘다(철컥)"""
    return kf(t,[(t0,0),(t0+d*.25,-.05),(t0+d*.82,.93,"in"),(t0+d,1,"out")])
def LL(a,b,u): return V(a).lerp(V(b),u)
RX=lambda a:M.Rotation(math.radians(a),4,"X"); RY=lambda a:M.Rotation(math.radians(a),4,"Y"); RZ=lambda a:M.Rotation(math.radians(a),4,"Z"); Sc=lambda a,b,c:M.Diagonal((a,b,c,1))
EV=[]                                                # 맞물리는 순간(시각, 위치, 세기) : 불꽃과 소리에 같이 쓴다
def lockat(t,p,s=1.): EV.append((round(t,3),tuple(p),s)); return t
CX=C0.x
def lift7(t):
    z=.15*max(0,kf(t,[(2.62,0),(3.0,1,"b")])); a=t-TL
    if t>TL-.17: z=.15*(1-min(1,((t-TL+.17)/.17)**2))
    if a>0: z=-.075*math.exp(-a*5.5)*math.sin(min(a*13,40))
    b=t-8.18
    return z+(-.02*math.exp(-b*7)*math.sin(b*16) if b>0 else 0)
# ================= 1. 등뼈: 망원경처럼 한 마디씩 =================
def seg_spine(l,w,h,k):
    K=Mesh(); K.box((0,0,0),(l,w*.55,h*.7),dK,ch=.15); K.greeble((0,0,h*.35),(l*.8,w*.5),2,1,71+k,9,(1,2,12),5); [K.greeble((0,s*w*.485,0),(l*.86,h*.8),1,s,75+k*2+s,9,(1,2,12),5) for s in(-1,1)]
    for s in(-1,1): K.box((0,s*w*.42,0),(l,w*.13,h),aL if k%2 else tI,ch=.25); [K.box((x,s*w*.49,0),(.05,.008,h*.5),bK,ch=.2) for x in np.arange(-l/2+.07,l/2-.05,.11)]; [K.cyl((x,s*w*.50,h*.36),.010,.014,"Y",gD,8) for x in np.arange(-l/2+.05,l/2,.11)]
    for x in(-l/2+.02,l/2-.02): K.box((x,0,0),(.035,w*1.10,h*1.16),tI,ch=.25); [K.cyl((x,s*w*.42,u*h*.42),.013,.05,"X",gD,8) for s in(-1,1) for u in(-1,1)]
    K.pipe([(-l/2,.05,h*.42),(-l*.2,.02,h*.5),(l*.2,.07,h*.48),(l/2,.05,h*.42)],.012,oR,8,5); K.pipe([(-l/2,-.05,h*.42),(l*.1,-.08,h*.5),(l/2,-.05,h*.42)],.010,bL,8,5); return K
SPN=[]
for sg,ts in((1,2.42),(-1,2.72)):
    x0=CX
    for k in range(4):
        l=.46; xh=CX+sg*(.23+.42*k); a=lockat(ts+.13*k+.20,(xh+sg*.2,0,.25),.5 if k<3 else 1)
        def f(t,k=k,sg=sg,ts=ts,xh=xh):
            if t<ts: return None
            x=CX+sum(sg*(.23 if j==0 else .42)*pin(t,ts+.13*j,.20) for j in range(k+1)); return Tr(x,0,.23)
        add("spn",seg_spine(l,.26-.025*k,.17-.012*k,k),f)
K=Mesh(); K.box((0,0,0),(.40,.34,.20),dK,ch=.2); K.gear((.0,.19,0),.095,.03,"Y",gD,20); K.gear((.0,-.19,0),.095,.03,"Y",gD,20); [K.cyl((x,s*.17,.07),.028,.06,"Y",aL,16) for x in(-.13,.13) for s in(-1,1)]; K.box((0,0,.11),(.30,.20,.03),aL,ch=.3); K.cyl((0,0,.14),.055,.05,"Z",cY,24)
add("hub7",K,lambda t:None if t<2.2 else Tr(CX,0,.10+.13*pin(t,2.20,.25))@RZ(90*(1-ez(seg(t,2.2,2.5)))))
# 받침 다리: 바퀴가 다 될 때까지 차를 받친다
for x in(-.25,.85):
    for s in(-1,1):
        K=Mesh(); K.cyl((0,0,0),.024,.34,"Z",aL,16); K.cyl((0,0,.10),.036,.18,"Z",dK,16); K.cyl((0,0,-.17),.06,.02,"Z",dK,20)
        add("leg",K,lambda t,x=x,s=s:None if t<2.55 or t>TL+.25 else Tr(x,s*.20,.17+.14*seg(t,TL-.1,TL+.2)-.0-min(.15,lift7(t))*.5+.03)@Sc(1,1,1))
# ================= 2. 앞뒤 축 묶음 =================
def subframe(sd):
    K=Mesh(); K.rbox((0,0,0),(.34,.46,.16),dK,k=.018); K.rbox((0,0,.085),(.26,.30,.03),aL,k=.008); K.greeble((0,0,.10),(.24,.28),2,1,65,10,(1,2,12),5); [K.greeble((q*.17,0,0),(.42,.13),0,q,66+q,10,(1,2,12),5) for q in(-1,1)]
    for y in(-1,1): K.box((0,y*.25,0),(.40,.05,.20),tI,ch=.25); K.cyl((0,y*.30,0),.06,.09,"Y",aL,24); K.gear((0,y*.275,0),.085,.018,"Y",gD,22); [K.cyl((x,y*.29,z),.016,.05,"Y",aL,12) for x in(-.15,.15) for z in(-.07,.07)]
    for x in(-.10,0,.10): K.cyl((x,0,.115),.03,.05,"Z",cU if x else gD,16)
    K.pipe([(-.15,-.2,.10),(-.05,-.1,.16),(.08,.08,.15),(.16,.2,.09)],.012,oR,8,6); return K
for sg,t0 in((1,2.98),(-1,3.22)):
    lockat(t0+.30,(sg*1.35,0,.3),1)
    add("sub",subframe(sg),lambda t,sg=sg,t0=t0:None if t<t0-.02 else Tr(lerp(CX+sg*.25,sg*1.35,pin(t,t0,.30)),0,.29)@RX(180*(1-ez(seg(t,t0,t0+.24)))))
# ================= 3. 바퀴 네 개: 팔 -> 허브 -> 디스크 -> 집게 -> 스프링 -> 림 -> 살 -> 타이어 조각 =================
def arm(L_,up):
    K=Mesh(); [rod(K,(x,0,0),(0,L_,0),.019,aL if up else dK) for x in(-.17,.17)]; [K.cyl((x,0,0),.030,.07,"X",gD,16) for x in(-.17,.17)]; K.cyl((0,L_,0),.034,.05,"Z",tI,18); K.box((0,L_*.55,0),(.17,.03,.03),aL,ch=.3); return K
def tyreseg(a0,a1):
    K=Mesh(); n=12; an=np.linspace(a0,a1,n+1); hp=[(.236,.108),(.2375,.1165),(.243,.1195),(.248,.1165),(.258,.1225),(.264,.1245),(.2655,.1225),(.285,.1275),(.2865,.1290),(.291,.1292),(.2925,.1274),(.306,.1255),(.318,.1195),(.327,.110),(.3325,.099),(.3355,.080),(.3368,.045)]; pr=[(r,-y) for r,y in hp]+[(.337,0)]+hp[::-1]; v=[]; f=[]; m_=len(pr)
    for a in an: v+=[(r*math.cos(a),y,r*math.sin(a)) for r,y in pr]
    for i in range(n): f+=[(i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j) for j in range(m_)]
    K.add(v,f,rU); [K.box((.2752*math.cos(a),s_*.1262,.2752*math.sin(a)),(.016,.0016,.0011),rU,rotm("Y",-a)) for s_ in(-1,1) for a in np.linspace(a0,a1,31)[:-1]]
    for a in np.linspace(a0,a1,14)[:-1]+(a1-a0)/26: [K.box(((.3335-.002*(abs(y)>.05))*math.cos(a+abs(y)*.35),y,(.3335-.002*(abs(y)>.05))*math.sin(a+abs(y)*.35)),(.009,.044,.0125),rU,rotm("Y",-a-abs(y)*.35),ch=.12) for y in(-.079,-.027,.027,.079)]
    return K
NT=10
def liner():
    K=Mesh(); n=18; an=np.linspace(math.radians(8),math.radians(172),n+1); v=[]
    for a in an: v+=[(r*math.cos(a),y,r*math.sin(a)) for r,y in((.375,-.17),(.375,.15),(.392,.15),(.392,-.17))]
    f=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)]; K.add(v,f,bK)
    for a in np.linspace(.35,2.8,9): K.box((.394*math.cos(a),0,.394*math.sin(a)),(.012,.29,.022),dK,rotm("Y",-a),ch=.2)
    return K
for s in(1,-1):
    t0=6.62+(.08 if s<0 else 0); lockat(t0+.34,(1.35,s*.8,.7),.7)
    add("lin",liner(),lambda t,s=s,t0=t0:None if t<t0 else Tr(1.35,s*lerp(.30,.80,pin(t,t0,.34)),.345+.10*(1-pin(t,t0,.34)))@RX(-s*50*(1-ez(seg(t,t0,t0+.26)))))
for x_ in(1.35,-1.35):
    for s in(1,-1):
        tw=3.12+{(1,1):.0,(1,-1):-.10,(-1,1):.05,(-1,-1):.0}[(1 if x_>0 else -1,s)]; yo=.30; HY=.80
        B=lambda t,x_=x_,s=s:Tr(x_,0,.345)@Sc(1,s,1)                       # 왼쪽 기준으로 만들고 오른쪽은 뒤집는다
        hz=.7 if (x_>0 and s>0) else .35
        for up in(0,1):
            z=.085 if up else -.085; td=tw+.10*up; L_=HY-yo-(.05 if up else 0); lockat(td+.26,(x_,s*HY,.35+z),hz*.8)
            add("arm",arm(L_,up),lambda t,td=td,z=z,B=B:None if t<td else B(t)@Tr(0,.30,z)@RZ(-(84)*(1-pin(t,td,.26))))
        t1=tw+.32; K=Mesh(); K.box((0,0,0),(.09,.05,.24),tI,ch=.25); K.cyl((0,.05,0),.055,.09,"Y",aL,24); [K.cyl((.038*math.cos(a),.10,.038*math.sin(a)),.008,.03,"Y",gD,6) for a in np.arange(5)*1.2566]; K.box((-.07,0,.02),(.07,.03,.05),dK,ch=.3)
        lockat(t1+.18,(x_,s*.8,.35),hz); add("upr",K,lambda t,t1=t1,B=B:None if t<t1 else B(t)@Tr(0,lerp(.42,HY-.02,pin(t,t1,.18)),0)@RX(-90*(1-ez(seg(t,t1,t1+.14)))))
        t2=tw+.42; K=Mesh(); [K.sweep([(.098,y-.004),(.1835,y-.004),(.185,y-.0028),(.185,y+.0028),(.1835,y+.004),(.098,y+.004)],0,2*math.pi,dS,96,caps=False) for y in(-.011,.011)]; K.sweep([(.100,-.007),(.178,-.007),(.178,.007),(.100,.007)],0,2*math.pi,bK,48,caps=False)
        [K.box((.172*math.cos(a),0,.172*math.sin(a)),(.024,.014,.0032),dS,rotm("Y",-a-.35)) for a in np.arange(48)*math.pi/24]
        [K.cyl((r*math.cos(a+r*7),.01505,r*math.sin(a+r*7)),.0046,.0003,"Y",bK,24) for r in(.113,.129,.145,.161,.174) for a in np.arange(14)*.4488]
        K.cyl((0,.012,0),.100,.030,"Y",dK,72,prof=[(.040,.5),(.066,.5),(.071,.30),(.092,.22),(.100,.10),(.102,-.5),(.040,-.5)]); [K.cyl((.087*math.cos(a),.0215,.087*math.sin(a)),.0055,.007,"Y",gD,8) for a in np.arange(10)*.62832]
        lockat(t2+.18,(x_,s*.84,.35),hz*.8); add("dsc",K,lambda t,t2=t2,B=B:None if t<t2 else B(t)@Tr(0,lerp(.40,HY+.045,pin(t,t2,.18)),0)@RY(900*(t-t2)*math.exp(-2.5*max(0,t-t2-.2)) if t<TL+1 else 0))
        t3=tw+.56; K=Mesh(); oc=(.165,0,-.03); a0,a1=math.radians(143),math.radians(207)
        K.sweep([(.112,.020),(.112,.040),(.120,.053),(.134,.060),(.170,.060),(.188,.054),(.200,.040),(.204,.024),(.204,-.030),(.196,-.046),(.180,-.050),(.120,-.048),(.112,-.040),(.112,-.020),(.192,-.018),(.192,.018)],a0,a1,rD,30,c=oc)
        for w_,q in((.018,.0225),(.0,.026),(-.018,.0225)):
            a=(a0+a1)/2+w_*17; K.cyl((oc[0]+.150*math.cos(a),.061,oc[2]+.150*math.sin(a)),q,.010,"Y",rD,40); K.cyl((oc[0]+.150*math.cos(a),.066,oc[2]+.150*math.sin(a)),q*.62,.006,"Y",aL,32)
        [K.cyl((oc[0]+.196*math.cos(a),.004,oc[2]+.196*math.sin(a)),.007,.085,"Y",gD,24) for a in np.linspace(a0+.10,a1-.10,4)]; [K.cyl((oc[0]+.193*math.cos(a),.053,oc[2]+.193*math.sin(a)),.0065,.012,"Y",gD,8) for a in np.linspace(a0+.10,a1-.10,4)]
        K.sweep([(.118,.0165),(.180,.0165),(.180,.0215),(.118,.0215)],a0+.10,a1-.10,dK,16,c=oc); K.pipe([(oc[0]+.150*math.cos(a0+.12),.066,oc[2]+.150*math.sin(a0+.12)),(oc[0]+.178*math.cos((a0+a1)/2),.074,oc[2]+.178*math.sin((a0+a1)/2)),(oc[0]+.150*math.cos(a1-.12),.066,oc[2]+.150*math.sin(a1-.12))],.0032,gD,10,8)
        K.cyl((oc[0]+.150*math.cos(a0+.12),.070,oc[2]+.150*math.sin(a0+.12)),.0045,.020,"Y",gD,20); K.pipe([(-.012,-.01,.085),(-.03,-.05,.14),(-.02,-.15,.17)],.006,rU,12,10)
        lockat(t3+.14,(x_-.16,s*.86,.40),hz); add("cal",K,lambda t,t3=t3,B=B:None if t<t3 else B(t)@Tr(-.165-.16*(1-pin(t,t3,.14)),HY+.045,.03)@RY(-70*(1-ez(seg(t,t3,t3+.12)))))
        t4=tw+.48; K=Mesh(); K.cyl((0,0,-.12),.020,.26,"Z",aL,16); K.cyl((0,0,.07),.036,.18,"Z",bL,20); [K.cyl((0,0,z),.056,.012,"Z",gD,20) for z in(-.15,.13)]; K.pipe([(.047*math.cos(a),.047*math.sin(a),-.14+.26*a/(2*math.pi*6)) for a in np.linspace(0,2*math.pi*6,60)],.0085,oR,8,2); K.cyl((0,0,.185),.022,.05,"X",tI,16); K.cyl((0,0,-.24),.022,.05,"X",tI,16)
        lockat(t4+.20,(x_,s*.62,.40),hz*.8); add("coi",K,lambda t,t4=t4,B=B:None if t<t4 else B(t)@Tr(.075,.40,.265)@RX(lerp(-75,36,pin(t,t4,.20)))@Tr(0,0,-.185)@Sc(1,1,1))
        t5=tw+.66; K=Mesh(); K.cyl((0,0,0),.236,.225,"Y",bK,52,prof=[(.205,-.5),(.236,-.5),(.226,-.40),(.226,.40),(.236,.5),(.205,.5)]); K.cyl((0,.098,0),.234,.010,"Y",cY,52,prof=[(.222,-.5),(.230,-.5),(.230,.5),(.222,.5)])
        lockat(t5+.20,(x_,s*.88,.35),hz); add("rim",K,lambda t,t5=t5,B=B:None if t<t5 else B(t)@Tr(0,lerp(.52,.88,pin(t,t5,.20)),0)@Sc(*(lambda g:(g,1,g))(lerp(.80,1,ez(seg(t,t5,t5+.16))))))
        for i in range(5):
            t6=tw+.78+.035*i; K=Mesh()
            for d in(-.17,.17):
                p_,q_=np.array((.035*math.cos(d*3),0,.035*math.sin(d*3))),np.array((.222*math.cos(d),0,.222*math.sin(d))); x_a=(q_-p_)/np.linalg.norm(q_-p_); y_a=np.cross([0,1.,0],x_a); T_=np.linspace(0,1,13); sec=[(-.5,-.55),(-.5,.25),(-.34,.5),(.34,.5),(.5,.25),(.5,-.55)]; v_=[]
                for u_ in T_: w_=.030-.010*math.sin(u_*math.pi)+.010*u_**6; h_=.034-.008*u_; v_+=[p_+(q_-p_)*u_+y_a*(a_*w_)+np.array([0,b_*h_-.012*math.sin(u_*math.pi),0]) for a_,b_ in sec]
                K.add(v_,[(i_*6+j_,i_*6+(j_+1)%6,(i_+1)*6+(j_+1)%6,(i_+1)*6+j_) for i_ in range(12) for j_ in range(6)],dK)
            K.cyl((0,.012,0),.045,.03,"Y",dK,20); lockat(t6+.12,(x_,s*.95,.35),hz*.35)
            add("spo",K,lambda t,t6=t6,i=i,B=B:None if t<t6 else B(t)@Tr(0,.95,0)@RY(-90-72*i*ez(seg(t,t6,t6+.13))))
        for i in range(NT):
            a=2*math.pi/NT; j=(i+1)//2*(1 if i%2 else -1); t7=tw+.90+.028*i; lockat(t7+.12,(x_,s*.95,.35),hz*.3 if i<NT-1 else hz*1.2)
            add("tyr",tyreseg(-a/2,a/2),lambda t,t7=t7,j=j,a=a,B=B:None if t<t7 else B(t)@Tr(0,.88,0)@RY(-90-math.degrees(j*a)*ez(seg(t,t7,t7+.12)))@Tr(-.10*(1-ez(seg(t,t7,t7+.08))),0,0))
        t8=tw+1.02; K=Mesh(); K.cyl((0,0,0),.030,.035,"Y",rD,6); K.cyl((0,.012,0),.045,.012,"Y",aL,24); add("nut",K,lambda t,t8=t8,B=B:None if t<t8 else B(t)@Tr(0,.975+.05*(1-pin(t,t8,.13)),0)@RY(720*(1-ez(seg(t,t8,t8+.13)))))
# ================= 4. 엔진: 몸통 -> 양쪽 머리 -> 나팔 열두 개 -> 배기관 -> 덮개 =================
EX,EZ=-1.02,.44; tE=4.42
K=Mesh(); K.box((0,0,-.02),(.74,.34,.26),dK,ch=.12); [K.box((x,s*.175,-.03),(.030,.03,.24),aL,ch=.3) for x in np.linspace(-.32,.32,8) for s in(-1,1)]; [K.cyl((x,s*.185,-.12),.014,.03,"Y",gD,8) for x in np.linspace(-.30,.30,7) for s in(-1,1)]; K.rbox((0,0,-.17),(.66,.42,.05),aL,k=.012)
[K.greeble((0,s*.170,-.02),(.70,.22),1,s,31+s,16,(1,2,2,12),5) for s in(-1,1)]; K.greeble((0,0,.110),(.70,.30),2,1,37,16,(1,2,12),5); K.greeble((.37,0,-.02),(.30,.22),0,1,38,8,(1,2),5)
for y,z,r in((0,-.04,.085),(.12,.07,.055),(-.13,.06,.05),(0,.12,.04)): K.cyl((.40,y,z),r,.035,"X",aL,28); K.cyl((.42,y,z),r*.4,.03,"X",gD,16)
K.pipe([(.40,-.085,-.04),(.40,-.17,.06),(.40,-.10,.10),(.40,0,.16),(.40,.12,.13),(.40,.17,.07),(.40,.085,-.04),(.40,0,-.13),(.40,-.085,-.04)],.009,rU,6,5)
lockat(tE+.28,(EX,0,.35),1.1); add("blk",K,lambda t:None if t<tE else Tr(lerp(-.30,EX,pin(t,tE,.28)),0,EZ-.10*(1-ez(seg(t,tE,tE+.2)))))
for s in(1,-1):
    th=tE+.24+(.08 if s<0 else 0); K=Mesh(); K.box((0,0,.10),(.70,.19,.16),aL,ch=.15); K.rbox((0,0,.198),(.665,.158,.060),rD,k=.020,n=6); K.box((0,0,.1705),(.690,.178,.006),aL); [K.rbox((0,y,.229),(.56,.007,.006),rD,k=.0025,n=2) for y in(-.056,-.047,-.038,.038,.047,.056)]; K.rbox((0,0,.229),(.60,.052,.008),dK,k=.003,n=2)
    [K.cyl((x,y,.176),.0065,.012,"Z",gD,8) for x in np.linspace(-.325,.325,8) for y in(-.0835,.0835)]; [K.cyl((x,s_*.0,.236),.0045,.006,"Z",gD,8) for x in np.linspace(-.24,.24,5) for s_ in(1,)]; [K.greeble((0,q*.095,.095),(.66,.11),1,q,51+q,14,(1,1,2,12),5) for q in(-1,1)]; [K.greeble((q*.35,0,.10),(.16,.13),0,q,55+q,5,(1,2),5) for q in(-1,1)]
    for x in np.linspace(-.28,.28,6): K.cyl((x,-.0,.235),.020,.03,"Z",bK,12); K.pipe([(x,0,.25),(x+.01,-.06,.29),(x+.02,-.12,.24)],.007,oR,6,4); K.cyl((x+.05,.10,.10),.010,.02,"Y",gD,8)
    lockat(th+.24,(EX,s*.18,.6),1); HB=lambda t,s=s,th=th:Tr(EX,s*.075,EZ+.07)@RX(-s*lerp(95,32,pin(t,th,.24)))
    add("hed",K,lambda t,th=th,HB=HB:None if t<th else HB(t))
    for i,x in enumerate(np.linspace(-.28,.28,6)):
        ti=tE+.52+.045*i+(.022 if s<0 else 0); K=Mesh(); K.cyl((0,0,.07),.036,.16,"Z",aL,20,prof=[(.020,-.5),(.026,-.5),(.024,.1),(.030,.35),(.040,.5),(.032,.49),(.020,.2)]); K.cyl((0,0,.0),.036,.02,"Z",gD,18); lockat(ti+.12,(EX+x,s*.05,.72),.45)
        add("trm",K,lambda t,ti=ti,x=x,s=s:None if t<ti else Tr(EX+x,s*.052,EZ+.10+.075*pin(t,ti,.12)-.06*(1-ez(seg(t,ti,ti+.08))))@RX(-s*8)@RZ(200*(1-ez(seg(t,ti,ti+.12)))))
    tx=tE+.60; K=Mesh()
    for i,x in enumerate(np.linspace(-.28,.28,6)): K.pipe([(x,0,.02),(x-.02,s*.07,.0),(x-.08,s*.10,-.07),(-.30,s*.10,-.13),(-.48,s*.08,-.13)],.019,gD if i%2 else cU,10,6)
    K.cyl((-.52,s*.08,-.13),.05,.10,"X",aL,20); lockat(tx+.24,(EX,s*.36,.45),.8)
    add("exh",K,lambda t,s=s,tx=tx:None if t<tx else Tr(EX,s*.27,EZ+.09)@RX(s*lerp(100,0,pin(t,tx,.24))))
K=Mesh(); K.box((0,0,0),(.52,.20,.045),cA,ch=.4); [K.box((x,0,.026),(.02,.16,.012),aL,ch=.3) for x in np.linspace(-.20,.20,7)]; K.cyl((.0,0,.03),.04,.02,"Z",cY,24)
tP=tE+.86; lockat(tP+.18,(EX,0,.85),1); add("ple",K,lambda t:None if t<tP else Tr(EX-.29,0,EZ+.255)@RY(-lerp(150,0,pin(t,tP,.18)))@Tr(.29,0,.0))
K=Mesh(); K.rbox((0,0,0),(.36,.36,.26),aL,k=.03); [K.rbox((x,0,.0),(.010,.385,.285),aL,k=.004,n=2) for x in(-.15,-.10,-.05,0,.05,.10,.15)]; K.greeble((0,0,.13),(.30,.30),2,1,61,9,(1,2),5); [K.cyl((-.05,s*.20,0),.055,.05,"Y",gD,22) for s in(-1,1)]; tg=tE+.12
lockat(tg+.26,(-1.6,0,.4),.7); add("gbx",K,lambda t:None if t<tg else Tr(lerp(-1.2,-1.62,pin(t,tg,.26)),0,.38))
# ================= 5. 바닥, 배터리 카트리지, 좌석, 계기판 =================
tF=5.28
for s in(1,-1):
    K=Mesh(); K.box((0,0,0),(1.62,.62,.030),cA,ch=.3); [K.cyl((x+dx,y,.026),.006,.008,"Z",gD,8) for x in np.linspace(-.72,.72,7) for dx in(0,) for y in np.linspace(-.25,.25,7)]; [K.rbox((x,y,.0165),(.20,.012,.006),cA,k=.0025,n=2) for x in np.linspace(-.60,.60,6) for y in(-.20,-.12,-.04,.04,.12,.20)]; [K.box((x,0,.018),(.03,.58,.014),aL,ch=.3) for x in np.linspace(-.72,.72,7)]; K.box((0,.30,.03),(1.6,.035,.07),tI,ch=.3); td=tF+(.05 if s<0 else 0); lockat(td+.24,(.1,s*.7,.18),.8)
    add("flr",K,lambda t,s=s,td=td:None if t<td else Tr(.10,s*lerp(.02,.46,pin(t,td,.24)),.155)@Sc(1,s,1))
    for i in range(6):
        ti=tF+.22+.05*i+(.025 if s<0 else 0); x=.78-.27*i; K=Mesh(); K.rbox((0,0,0),(.225,.20,.15),bL,k=.010,n=3); [K.rbox((0,0,z),(.229,.204,.004),bL,k=.0018,n=2) for z in(-.05,-.03,-.01,.01)]; K.greeble((0,0,.076),(.20,.17),2,1,81+i,5,(1,2),5); K.box((0,.10,0),(.19,.02,.12),aL,ch=.3); K.box((0,.113,.03),(.12,.008,.018),cY,ch=.1); [K.box((q,0,.08),(.02,.17,.012),aL,ch=.3) for q in(-.07,0,.07)]; K.pipe([(-.08,.10,-.03),(0,.135,-.05),(.08,.10,-.03)],.009,oR,8,4); lockat(ti+.14,(x,s*.80,.27),.5)
        add("bat",K,lambda t,ti=ti,x=x,s=s:None if t<ti else Tr(x,s*lerp(.22,.71,pin(t,ti,.14)),.265)@Sc(1,s,1))
K=Mesh(); K.box((0,0,.25),(.035,1.30,.50),cA,ch=.2); [K.box((.022,y,.25),(.014,.05,.42),aL,ch=.3) for y in np.linspace(-.55,.55,6)]; K.greeble((.018,0,.25),(1.2,.40),0,1,95,16,(1,2,12),5); K.box((.02,0,.30),(.02,.40,.24),gD,ch=.3); tb=tF+.28; lockat(tb+.22,(-.60,0,.5),.7)
add("blk2",K,lambda t:None if t<tb else Tr(-.62,0,.19)@RY(lerp(88,0,pin(t,tb,.22))))
def seat7():
    A=Mesh(); A.box((0,0,.08),(.50,.44,.12),tN,ch=.4); [A.box((.02,y*.215,.14),(.46,.08,.12),bK,ch=.5) for y in(-1,1)]; A.box((0,0,0),(.46,.36,.04),aL,ch=.3); [A.box((0,y,-.03),(.50,.03,.03),dK) for y in(-.15,.15)]
    C_=Mesh(); C_.box((0,0,.33),(.11,.40,.62),tN,ch=.4); [C_.box((.05,y*.20,.30),(.15,.08,.52),bK,ch=.5) for y in(-1,1)]; [C_.box((.06,y,.33),(.012,.012,.50),oR) for y in(-.08,.08)]; C_.cyl((0,0,.0),.03,.42,"Y",aL,18); return A,C_
for s in(1,-1):
    ts=tF+.36+(.10 if s<0 else 0); A,C_=seat7(); lockat(ts+.22,(-.1,s*.36,.35),.6); lockat(ts+.40,(-.35,s*.36,.6),.6); H7=Mesh(); H7.box((0,0,.0),(.09,.24,.16),tN,ch=.4); [H7.cyl((0,y,-.12),.010,.12,"Z",aL,10) for y in(-.06,.06)]
    add("sta",A,lambda t,s=s,ts=ts:None if t<ts else Tr(lerp(.25,-.08,pin(t,ts,.22)),s*.36,.235))
    BK_=lambda t,s=s,ts=ts:Tr(lerp(.25,-.08,pin(t,ts,.22))-.24,s*.36,.33)@RY(lerp(86,-20,pin(t,ts+.18,.22)))
    add("stb7",C_,lambda t,ts=ts,BK_=BK_:None if t<ts else BK_(t)); add("sth",H7,lambda t,ts=ts,BK_=BK_:None if t<ts+.30 else BK_(t)@Tr(-.01,0,lerp(.50,.73,pin(t,ts+.32,.14))))
K=Mesh(); K.box((0,0,0),(.24,1.28,.13),cA,ch=.4); K.box((-.125,.36,.03),(.012,.34,.08),cY,ch=.2); K.box((-.125,0,.0),(.012,.24,.10),bK,ch=.2); [K.cyl((-.12,y,.0),.03,.03,"X",aL,18) for y in(-.45,-.2)]; rod(K,(.0,0,-.06),(.12,0,-.25),.03,aL); td=tF+.62; lockat(td+.22,(.80,0,.62),.7)
add("dash",K,lambda t:None if t<td else Tr(.80,0,.62)@Tr(.12,0,-.25)@RY(lerp(-100,0,pin(t,td,.22)))@Tr(-.12,0,.25))
K=Mesh(); K.cyl((0,0,0),.165,.026,"X",bK,40,prof=[(.140,-.5),(.165,-.5),(.165,.5),(.140,.5)]); [beam(K,(0,.02*math.cos(a),.02*math.sin(a)),(0,.15*math.cos(a),.15*math.sin(a)),.03,.012,aL) for a in(0.2,2.94,-1.57)]; K.cyl((.01,0,0),.045,.04,"X",dK,24); rod(K,(.02,0,0),(.22,0,-.06),.018,aL); tw_=td+.20; lockat(tw_+.18,(.55,.36,.65),.4)
add("stw",K,lambda t:None if t<tw_ else Tr(lerp(.80,.52,pin(t,tw_,.18)),.36,.66)@RX(200*(1-ez(seg(t,tw_,tw_+.2)))))
# ================= 6. 지붕 뼈대: 관이 한 마디씩 뻗어 이어진다 =================
def zc(x): return float(np.interp(x,[-1.75,-1.2,-.75,-.3,.05,.45,.85,1.05],[.80,.96,1.03,1.065,1.055,.95,.80,.72]))
def yc(x): return float(np.interp(x,[-1.75,-1.2,-.75,-.3,.05,.45,.85,1.05],[.62,.58,.53,.52,.53,.58,.66,.70]))
tR=6.02
for s in(1,-1):
    XN=[1.02,.62,.22,-.20,-.70,-1.20,-1.70]
    for i,(a,b) in enumerate(zip(XN,XN[1:])):
        p,q=V((a,s*yc(a),zc(a)-.045)),V((b,s*yc(b),zc(b)-.045)); L_=(q-p).length; ti=tR+.075*i+(.03 if s<0 else 0); K=Mesh(); K.cyl((0,0,L_/2),.024,L_*1.02,"Z",dK if i%2 else tI,18); [K.cyl((0,0,z),.033,.03,"Z",gD if z else aL,18) for z in(.0,L_)]; qr=V((0,0,1)).rotation_difference(q-p).to_matrix().to_4x4(); lockat(ti+.11,q,.4)
        qp=qr if i==0 else (V((0,0,1)).rotation_difference(p-V((XN[i-1],s*yc(XN[i-1]),zc(XN[i-1])-.045)))).to_matrix().to_4x4()
        add("frm",K,lambda t,p=p,ti=ti,qr=qr,qp=qp,L_=L_:None if t<ti else Tr(p)@(qp.to_quaternion().slerp(qr.to_quaternion(),ez(seg(t,ti,ti+.11)))).to_matrix().to_4x4()@Tr(0,0,-L_*(1-pin(t,ti,.11))))
    # 옆 기둥과 문틀
    for i,(p,q) in enumerate((((1.02,.74,.24),(1.02,.70,.68)),((-.66,.74,.24),(-.70,.53,.98)),((1.02,.76,.30),(-.66,.78,.30)))):
        p,q=V((p[0],s*p[1],p[2])),V((q[0],s*q[1],q[2])); L_=(q-p).length; ti=tR-.12+.09*i; K=Mesh(); K.cyl((0,0,L_/2),.028,L_,"Z",tI,18); K.cyl((0,0,L_),.036,.04,"Z",gD,18); qr=V((0,0,1)).rotation_difference(q-p).to_matrix().to_4x4()
        add("pil",K,lambda t,p=p,ti=ti,qr=qr,L_=L_:None if t<ti else Tr(p)@qr@Sc(1,1,max(.03,pin(t,ti,.16))))
for i,x in enumerate((.22,-.70,-1.20)):
    ti=tR+.36+.07*i; w=2*yc(x); K=Mesh(); K.cyl((0,0,0),.020,w,"Y",tI,16); [K.cyl((0,y*w/2,0),.030,.04,"Y",gD,16) for y in(-1,1)]; lockat(ti+.12,(x,0,zc(x)),.4); add("crs",K,lambda t,x=x,ti=ti:None if t<ti else Tr(x,0,zc(x)-.05)@Sc(1,max(.05,pin(t,ti,.12)),1))
# ================= 7. 앞쪽 속: 짐칸 상자, 방열기, 충격 보, 전조등 통 =================
tN_=6.02
K=Mesh(); K.rbox((0,0,0),(.52,.62,.24),dK,k=.022); K.box((0,0,.125),(.46,.54,.02),dK,ch=.3); K.greeble((0,0,.135),(.44,.50),2,1,97,14,(1,2,12),5); K.greeble((.26,0,0),(.58,.20),0,1,98,12,(1,2,12),5); [K.box((x,0,.14),(.03,.50,.012),cA,ch=.3) for x in np.linspace(-.18,.18,5)]; [K.cyl((x,y,.14),.012,.02,"Z",gD,8) for x in(-.22,.22) for y in(-.26,.26)]; lockat(tN_+.20,(1.45,0,.5),.7)
add("frk",K,lambda t:None if t<tN_ else Tr(1.42,0,lerp(.28,.50,pin(t,tN_,.20))))
for s in(1,-1):
    ti=tN_+.14+(.06 if s<0 else 0); K=Mesh(); K.box((0,0,0),(.05,.50,.30),aL,ch=.12); [K.box((.026,0,z),(.012,.46,.010),bK,ch=.1) for z in np.linspace(-.13,.13,14)]; [K.box((.028,y,0),(.008,.012,.28),dK,ch=.1) for y in np.linspace(-.22,.22,9)]; [K.box((0,y,0),(.07,.03,.32),dK,ch=.25) for y in(-.25,.25)]; K.pipe([(0,.18,.15),(-.08,.12,.2),(-.2,0,.16)],.02,rU,10,5); lockat(ti+.20,(2.0,s*.45,.38),.7)
    add("rad",K,lambda t,s=s,ti=ti:None if t<ti else Tr(1.93,s*.17,.37)@RZ(s*lerp(-120,-22,pin(t,ti,.20)))@Tr(0,s*.28,0)@Sc(1,s,1))
    K=Mesh(); a_=[K.cyl((0,0,0),.115,.05,"X",bK,32,prof=[(.105,-.5),(.115,-.5),(.115,.5),(.105,.5)])]; [K.box((.0,.055*math.cos(a),.055*math.sin(a)),(.012,.09,.030),aL,rotm("X",a),ch=.2) for a in np.arange(7)*.8976]; K.cyl((.01,0,0),.028,.05,"X",gD,18); tq=ti+.12
    add("fan7",K,lambda t,s=s,tq=tq,ti=ti:None if t<tq else Tr(1.93,s*.17,.37)@RZ(s*-22)@Tr(-.05+.085*pin(t,tq,.12),s*.28,0)@RX(1300*(t-tq)))
    tl_=tN_+.30+(.05 if s<0 else 0); K=Mesh(); [K.cyl((-.03+.05*i,y,0),.050,.10,"X",aL,24) for i,y in enumerate((-.06,.06))]; [K.cyl((.025+.05*i,y,0),.040,.012,"X",dS,32) for i,y in enumerate((-.06,.06))]; K.box((-.07,0,0),(.08,.24,.10),dK,ch=.3); rod(K,(-.10,0,0),(-.38,-s*.18,-.06),.022,tI); lockat(tl_+.18,(1.92,s*.64,.6),.6)
    add("pod",K,lambda t,s=s,tl_=tl_:None if t<tl_ else Tr(lerp(1.55,1.86,pin(t,tl_,.18)),s*lerp(.40,.64,pin(t,tl_,.18)),.585)@RZ(s*60*(1-ez(seg(t,tl_,tl_+.16)))))
K=Mesh(); K.box((0,0,0),(.07,1.30,.10),aL,ch=.35); [K.box((-.04,y,0),(.05,.05,.13),dK,ch=.3) for y in np.linspace(-.55,.55,7)]; [rod(K,(-.03,y,0),(-.42,y*.8,0),.032,tI) for y in(-.38,.38)]; tm=tN_+.34; lockat(tm+.18,(2.12,0,.42),.9); add("cbm",K,lambda t:None if t<tm else Tr(lerp(1.72,2.07,pin(t,tm,.18)),0,.40))
# ================= 8. 겉판: 한 장씩, 팔에 들려 접힌 것이 펴지며 맞물린다 =================
g7=np.random.default_rng(77); PAN={}
OB_ID={o:o.pass_index for o,_,_,_ in OB}; _EK=np.ones((9,9),np.uint8); IDN=cv2.imread(os.path.join(_H,"ids.png"),0); IDUN=cv2.imread(os.path.join(_H,"idu.png"),0)
def TMASK(j,tl): return cv2.erode(((IDUN if tl.get("under") else IDN)==j).astype(np.uint8),_EK)>0
LIN=("hood","roof","deck","door","fender","fenderR","quarter","scoop","sill","nose")
BSG=bpy.data.node_groups.new("bside","ShaderNodeTree"); BSG.interface.new_socket("v",in_out="OUTPUT",socket_type="NodeSocketFloat"); _v=BSG.nodes.new("ShaderNodeValue"); _go=BSG.nodes.new("NodeGroupOutput"); BSG.links.new(_v.outputs[0],_go.inputs[0]); BSV=_v.outputs[0]; BSV.default_value=1
def smooth_edge(o,tl,s_):
    """판 가장자리의 톱니를 없앤다: 번호 그림 대신 판마다 부드러운 가림 그림을 쓴다"""
    j=OB_ID[o]; m_=((IDUN if tl.get("under") else IDN)==j).astype(np.uint8); ys,xs=np.where(m_); p=22; x0,x1,y0,y1=xs.min()-p,xs.max()+p+1,ys.min()-p,ys.max()+p+1; q=np.zeros((y1-y0,x1-x0),np.float32); q[ys-y0,xs-x0]=1; q=cv2.GaussianBlur(q,(0,0),3.5); h_,w_=q.shape
    im=bpy.data.images.get(f"msk{j}")
    if im is None: im=bpy.data.images.new(f"msk{j}",w_,h_,float_buffer=True,is_data=True); a=np.ones((h_,w_,4),np.float32); a[...,:3]=q[::-1,:,None]; im.pixels.foreach_set(a.ravel()); im.update()
    for sl in o.material_slots:
        if sl.material is None or not sl.material.use_nodes: continue
        m=sl.material.copy(); nt=m.node_tree; hit=0
        for T in [n for n in nt.nodes if n.type=="TEX_IMAGE" and n.interpolation=="Closest"]:
            mu=T.outputs[0].links[0].to_node; cp=mu.outputs[0].links[0].to_node; assert cp.operation=="COMPARE"
            [nt.links.remove(l) for l in list(cp.inputs[1].links)+list(T.inputs[0].links)]
            T.image=im; T.interpolation="Cubic"; T.extension="EXTEND"; mu.inputs[1].default_value=1; cp.operation="GREATER_THAN"; cp.inputs[1].default_value=.42
            uv=nt.nodes.new("ShaderNodeUVMap"); mp=nt.nodes.new("ShaderNodeMapping"); nt.links.new(uv.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],T.inputs[0])
            mp.inputs["Scale"].default_value=(W*3/w_,H*3/h_,1); mp.inputs["Location"].default_value=(-x0/w_,-(H*3-y1)/h_,0); hit=1
        if hit and tl["p"] in LIN:                                # 사진 면의 거친 뒷면은 감추고, 매끈하게 다듬은 안쪽 판을 보인다
            N_=lambda t_:nt.nodes.new(t_); vt=N_("ShaderNodeVectorTransform"); vt.vector_type="NORMAL"; vt.convert_from="OBJECT"; vt.convert_to="WORLD"; vt.inputs[0].default_value=tuple(PN[tl["p"]]["n"]*s_)
            ge=N_("ShaderNodeNewGeometry"); d=N_("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; lt=N_("ShaderNodeMath"); lt.operation="LESS_THAN"; lt.inputs[1].default_value=-.12; gr=N_("ShaderNodeGroup"); gr.node_tree=BSG; mu2=N_("ShaderNodeMath"); mu2.operation="MULTIPLY"; mx2=N_("ShaderNodeMixShader"); tr2=N_("ShaderNodeBsdfTransparent")
            nt.links.new(vt.outputs[0],d.inputs[0]); nt.links.new(ge.outputs["Incoming"],d.inputs[1]); nt.links.new(d.outputs["Value"],lt.inputs[0]); nt.links.new(lt.outputs[0],mu2.inputs[0]); nt.links.new(gr.outputs[0],mu2.inputs[1]); nt.links.new(mu2.outputs[0],mx2.inputs[0])
            ou=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"][0]; src=ou.inputs[0].links[0].from_socket; nt.links.new(src,mx2.inputs[1]); nt.links.new(tr2.outputs[0],mx2.inputs[2]); nt.links.new(mx2.outputs[0],ou.inputs[0])
        if hit: sl.link="OBJECT"; sl.material=m
for o,tl,mir,s_ in OB:
    if not PN[tl["p"]].get("wheel"): smooth_edge(o,tl,s_)
def paint9():
    done=set()
    for o,tl,mir,s_ in OB:
        if PN[tl["p"]].get("wheel") or tl["p"] in GLS+("lampL","lampR"): continue
        for sl in o.material_slots:
            m=sl.material
            if m is None or m.name in done or not m.use_nodes: continue
            nt=m.node_tree; em=[n for n in nt.nodes if n.type=="EMISSION"]; ds=[n for n in nt.nodes if n.type=="SEPARATE_COLOR"]
            if not em or not ds or not em[0].outputs[0].links: continue
            done.add(m.name); em=em[0]; 
            for g_ in [n for n in nt.nodes if n.type=="FRESNEL"]: fm_=g_.outputs[0].links[0].to_node; [nt.links.remove(l_) for l_ in list(fm_.inputs[1].links)]; fm_.inputs[1].default_value=0
            to=em.outputs[0].links[0].to_socket; src=em.inputs[0].links[0].from_socket; N_=nt.nodes.new; p=N_("ShaderNodeBsdfPrincipled"); mc=N_("ShaderNodeMix"); mc.data_type="RGBA"; mc.inputs[0].default_value=.22; mc.inputs[6].default_value=(.011,.013,.015,1); nt.links.new(src,mc.inputs[7]); nt.links.new(mc.outputs[2],p.inputs["Base Color"])
            p.inputs["Metallic"].default_value=.12; p.inputs["Roughness"].default_value=.36; p.inputs["Specular IOR Level"].default_value=.25; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.02; p.inputs["Coat IOR"].default_value=1.42; no=N_("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=900; bu=N_("ShaderNodeBump"); bu.inputs["Strength"].default_value=.04; bu.inputs["Distance"].default_value=.0004; nt.links.new(no.outputs[0],bu.inputs["Height"]); nt.links.new(bu.outputs[0],p.inputs["Normal"])
            if tl["p"]=="roof": p.inputs["Coat Weight"].default_value=0; p.inputs["Roughness"].default_value=.55
            trim=tl["p"] in("grille","corner","intakeL","intakeR","nose","sill")
            if trim: mc.inputs[0].default_value=.8; p.inputs["Metallic"].default_value=0; p.inputs["Roughness"].default_value=.38; p.inputs["Specular IOR Level"].default_value=.22; p.inputs["Coat Weight"].default_value=0
            vt=N_("ShaderNodeVectorTransform"); vt.vector_type="NORMAL"; vt.convert_from="OBJECT"; vt.convert_to="WORLD"; vt.inputs[0].default_value=tuple(PN[tl["p"]]["n"]*s_); ge=N_("ShaderNodeNewGeometry"); mv=N_("ShaderNodeMix"); mv.data_type="VECTOR"; mv.inputs[0].default_value={"roof":.0,"door":.42,"mirrorL":0,"mirrorR":0}.get(tl["p"],.25); nt.links.new(ge.outputs["Normal"],mv.inputs[4]); nt.links.new(vt.outputs[0],mv.inputs[5]); nn=N_("ShaderNodeVectorMath"); nn.operation="NORMALIZE"; nt.links.new(mv.outputs[1],nn.inputs[0]); nt.links.new(nn.outputs[0],bu.inputs["Normal"]); nt.links.new(nn.outputs[0],p.inputs["Coat Normal"])
            mx=N_("ShaderNodeMixShader"); nt.links.new(ds[0].outputs[1],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[1]); nt.links.new(p.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],to)
paint9()
def okverts(o,tl):
    me=o.data; nv=len(me.vertices)//3; ok=np.zeros(nv,bool); uvd=me.uv_layers[0].data; idm=TMASK(OB_ID[o],tl)
    for l_ in me.loops:
        if l_.vertex_index<nv: a_,b_=uvd[l_.index].uv; ok[l_.vertex_index]=idm[min(H*3-1,max(0,int((1-b_)*H*3))),min(W*3-1,max(0,int(a_*W*3)))]
    return np.array([v.co for v in me.vertices][:nv])[ok]
LS={}; RIB=("hood","roof","deck","door")
def mkls():
    for k in LIN:
        Z=[okverts(o,tl) for o,tl,mir,s_ in OB if tl["p"]==k and not mir and not tl.get("under")]; Z=np.vstack([z for z in Z if len(z)]); P=PN[k]; d_=Z-np.array(P["c"]); u,v,h=d_@np.array(P["U"]),d_@np.array(P["V"]),d_@np.array(P["n"]); q=max(1,len(u)//2500); u,v,h=u[::q],v[::q],h[::q]
        B=lambda u,v:np.stack([np.ones_like(u),u,v,u*u,u*v,v*v],1); co=np.linalg.lstsq(B(u,v),h,rcond=None)[0]; r=h-B(u,v)@co; vs=np.linspace(v.min()+.008,v.max()-.008,25); lo_=np.array([np.percentile(u[abs(v-x)<.035],1) if (abs(v-x)<.035).sum()>3 else np.nan for x in vs]); hi_=np.array([np.percentile(u[abs(v-x)<.035],99) if (abs(v-x)<.035).sum()>3 else np.nan for x in vs]); g_=~np.isnan(lo_); lo_=np.interp(vs,vs[g_],lo_[g_]); hi_=np.interp(vs,vs[g_],hi_[g_]); ke=np.array([1,2,3,2,1])/9; sm=lambda a:np.convolve(np.pad(a,2,"edge"),ke,"valid")
        LS[k]=dict(u=u,v=v,r=r,co=co,B=B,vs=vs,lo=sm(lo_)+.012,hi=sm(hi_)-.012)
mkls()
def lsurf(k,s_,u,v,dp):
    L=LS[k]; P=PN[k]; u=np.atleast_1d(u).astype(float); v=np.atleast_1d(v).astype(float); u=np.clip(u,np.interp(v,L["vs"],L["lo"]),np.interp(v,L["vs"],L["hi"])); w=np.exp(-((u[:,None]-L["u"])**2+(v[:,None]-L["v"])**2)/(2*.035**2))+1e-12; h=L["B"](u,v)@L["co"]+(w*L["r"]).sum(1)/w.sum(1)-dp
    return (np.array(P["c"])+np.outer(u,P["U"])+np.outer(v,P["V"])+np.outer(h,P["n"]))*np.array(s_)
def inner(k,s_,tl):
    P_=PN[k]; K=Mesh(); L=LS[k]; ce=np.array(PN[k]["cell"]); l0=np.array(PN[k]["lo"])+np.array([tl["iu"],tl["iv"]])*ce; l1=l0+ce; v0=max(l0[1],L["vs"][0]); v1=min(l1[1],L["vs"][-1])
    if v1-v0<.03: return K
    n=14; vv=np.linspace(v0,v1,n+1); a=np.maximum(l0[0],np.interp(vv,L["vs"],L["lo"])); b=np.minimum(l1[0],np.interp(vv,L["vs"],L["hi"]))
    if (b-a).max()<.03: return K
    b=np.maximum(a+.001,b); t_=np.linspace(0,1,n+1); G_=[(a[i]+(b[i]-a[i])*x,vv[i]) for i in range(n+1) for x in t_]; g=np.array(G_); K.add(lsurf(k,s_,g[:,0],g[:,1],.020 if k in RIB else .045),[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(n) for j in range(n)],bK)
    if k not in RIB or (b-a).mean()<.10 or v1-v0<.10: return K
    pt=lambda x,y:(np.interp(y,t_,a)+(np.interp(y,t_,b)-np.interp(y,t_,a))*x,v0+(v1-v0)*y)
    for x0,y0,x1,y1,w_,mt in((.1,.1,.9,.1,.012,dK),(.1,.9,.9,.9,.012,dK),(.1,.1,.1,.9,.012,dK),(.9,.1,.9,.9,.012,dK),(.12,.12,.88,.88,.008,tI),(.12,.88,.88,.12,.008,tI)):
        p=np.array([pt(x0+(x1-x0)*q,y0+(y1-y0)*q) for q in np.linspace(0,1,9)]); K.pipe(list(lsurf(k,s_,p[:,0],p[:,1],.028)),w_,mt,8,3)
    for x in(.1,.9):
        for y in(.1,.9): p=pt(x,y); q0=lsurf(k,s_,p[0],p[1],.024)[0]; q1=lsurf(k,s_,p[0],p[1],.046)[0]; rod(K,q0,q1,.014,gD,12)
    return K
for o,tl,mir,s_ in OB:
    k=tl["p"]
    if PN[k].get("wheel") or k in GLS: continue
    PAN.setdefault(("door" if k=="mirrorL" else "roof" if k=="mirrorR" else "corner" if k=="intakeL" else k,mir),[]).append((o,tl,s_))
    if k not in LIN or tl.get("under"): continue
    K=inner(k,s_,tl)
    if not K.n: continue
    o["bk"]=1; z=mm("bk7",K,Q7); z.parent=None; PAN[("door" if k=="mirrorL" else "roof" if k=="mirrorR" else "corner" if k=="intakeL" else k,mir)][-1]+=(z,)
# ---- 천장과 운전석 문: 움직이는 동안은 매끈하게 새로 뜬 판을 쓰고, 잠기는 순간 사진 판으로 이어받는다 ----
GLZ=pbr("glz",(.012,.014,.015),0,.05); QC=[PNT,GLZ,BLK,ALU,GOLD,STEEL[1]]
def clean(k,s_,v0=0.,v1=1.,th=.034,off=0.,seed=5):
    """겉판 k 의 매끈한 면(v0~v1 구간). 바깥 도장면, 둥근 테두리, 안쪽 덮개와 보강대"""
    L=LS[k]; P=PN[k]; vs=L["vs"]; q=np.linspace(-1,1,len(vs)); pl,ph=np.polyfit(q,L["lo"],4),np.polyfit(q,L["hi"],4); nv,nu=34,34; K=Mesh()
    def S_(u,v,dp): 
        w=np.exp(-((u[:,None]-L["u"])**2+(v[:,None]-L["v"])**2)/(2*.09**2))+1e-9; h=L["B"](u,v)@L["co"]+.8*(w*L["r"]).sum(1)/w.sum(1)-dp; return (np.array(P["c"])+np.outer(u,P["U"])+np.outer(v,P["V"])+np.outer(h,P["n"]))*np.array(s_)
    T=lambda x,y:(lambda a,b:(a+(b-a)*x))(np.polyval(pl,2*y-1)-.012,np.polyval(ph,2*y-1)+.012)
    def G(dp,ins,n1=nu,n2=nv):
        x,y=np.meshgrid(np.linspace(ins,1-ins,n1),np.linspace(v0+ins*(v1-v0),v1-ins*(v1-v0),n2)); x,y=x.ravel(),y.ravel(); return S_(T(x,y),vs[0]+(vs[-1]-vs[0])*y,dp)
    qd=lambda n1,n2,o=0,r=0:[(o+a*n1+b,o+a*n1+b+1,o+(a+1)*n1+b+1,o+(a+1)*n1+b)[::-1 if r else 1] for a in range(n2-1) for b in range(n1-1)]
    A=G(off,0); B_=G(off+th,.03); N=nu*nv; ring=[*range(nu)]+[a*nu+nu-1 for a in range(1,nv)]+[N-1-b for b in range(1,nu)]+[N-nu-a*nu for a in range(1,nv-1)]
    M1=G(off+th*.35,-.004); K.add(np.vstack([A,M1]),qd(nu,nv)+[(ring[a],ring[(a+1)%len(ring)],N+ring[(a+1)%len(ring)],N+ring[a]) for a in range(len(ring))],0)
    K.add(np.vstack([M1,B_]),[(ring[a],ring[(a+1)%len(ring)],N+ring[(a+1)%len(ring)],N+ring[a]) for a in range(len(ring))]+qd(nu,nv,N,1),2)
    sg=np.array(s_); n=np.array(P["n"])*sg
    for x in(.14,.38,.62,.86): y=np.linspace(v0+.08*(v1-v0),v1-.08*(v1-v0),12); K.pipe(list(S_(T(np.full(12,x),y),vs[0]+(vs[-1]-vs[0])*y,off+th+.006)),.011,5,10,4) if 0 else Mesh_raw_pipe(K,S_(T(np.full(12,x),y),vs[0]+(vs[-1]-vs[0])*y,off+th+.004),.010,5,12,4)
    for y_ in(.12,.5,.88): x=np.linspace(.08,.92,12); y=np.full(12,v0+(v1-v0)*y_); Mesh_raw_pipe(K,S_(T(x,y),vs[0]+(vs[-1]-vs[0])*y,off+th+.004),.010,5,12,4)
    return mm("cln",K,QC)
def shell7(uv,off,th,nu=40,nv=26,ribs=True,name="cln",sm=.16,kr=.75):
    """uv(x,y)->(u,v) 로 테두리를 정한 천장 조각. 바깥 도장면 + 둥근 테두리 + 안쪽 덮개"""
    L=LS["roof"]; P=PN["roof"]; sg=np.array([s_ for o,tl,mir,s_ in OB if tl["p"]=="roof"][0]); K=Mesh()
    def S_(u,v,dp):
        w=np.exp(-((u[:,None]-L["u"])**2+(v[:,None]-L["v"])**2)/(2*sm**2))+1e-9; h=L["B"](u,v)@L["co"]+kr*(w*L["r"]).sum(1)/w.sum(1)-dp; return (np.array(P["c"])+np.outer(u,P["U"])+np.outer(v,P["V"])+np.outer(h,P["n"]))*sg
    def G(dp,ix,iy): x,y=np.meshgrid(np.linspace(ix,1-ix,nu),np.linspace(iy,1-iy,nv)); return S_(*uv(x.ravel(),y.ravel()),dp)
    N=nu*nv; ring=[*range(nu)]+[a*nu+nu-1 for a in range(1,nv)]+[N-1-b for b in range(1,nu)]+[N-nu-a*nu for a in range(1,nv-1)]; q=len(ring)
    f=lambda o=0,r=0:[(o+a*nu+b,o+a*nu+b+1,o+(a+1)*nu+b+1,o+(a+1)*nu+b)[::-1 if r else 1] for a in range(nv-1) for b in range(nu-1)]; side=[(ring[a],ring[(a+1)%q],N+ring[(a+1)%q],N+ring[a]) for a in range(q)]
    e=.02 if ribs else .10; A=G(off,e*.3,e*.3); M1=G(off+th*.4,0,0); B_=G(off+th,e,e)
    K.add(np.vstack([A,M1]),f()+side,0); K.add(np.vstack([M1,B_]),side+f(N,1),2)
    if ribs:
        for x in(.2,.5,.8): Mesh_raw_pipe(K,S_(*uv(np.full(12,x),np.linspace(.08,.92,12)),off+th+.004),.010,5,12,4)
        for y in(.15,.85): Mesh_raw_pipe(K,S_(*uv(np.linspace(.06,.94,16),np.full(16,y)),off+th+.004),.010,5,12,4)
    return mm(name,K,[RPT]+QC[1:]),K
def roof_set():
    """사진 속 천장의 앞 테두리 곡선과 운전석 쪽 기둥 모양을 그대로 따라간다(앞유리 자리는 비운다)"""
    L=LS["roof"]; u,v=L["u"],L["v"]; hd=(v>-.10)&(u<.375); us=np.linspace(-.66,.36,22); fv=np.array([np.percentile(v[hd&(abs(u-x)<.05)],3) if (hd&(abs(u-x)<.05)).any() else np.nan for x in us]); g=~np.isnan(fv); fv=np.interp(us,us[g],fv[g]); pf=np.polyfit(us,fv,6)
    pl=(v<-.02)&(u>.30); vs=np.linspace(-.955,-.03,14); lo=np.array([u[pl&(abs(v-x)<.05)].min() for x in vs]); hi=np.array([u[pl&(abs(v-x)<.05)].max() for x in vs]); po,ph=np.polyfit(vs,lo,3),np.polyfit(vs,hi,3)
    plate=lambda x,y:(lambda U:(U,(lambda a:a+(.56-a)*y)(np.polyval(pf,U))))(-.68+1.05*x)
    pil=lambda x,y:(lambda V_:(lambda a,b:(a+(b-a)*x,V_))(np.polyval(po,V_)-.006,np.polyval(ph,V_)+.006))(-.965+(.10+.965)*y)
    print("기둥",lo.round(2),hi.round(2),"앞테두리",fv.round(2)); return [shell7(plate,.004,.030)[0],shell7(pil,.003,.030,10,30,False,"cln",.07,1.)[0]]
RPT=pbr("rpt",(.016,.024,.026),.55,.16)
for n_ in RPT.node_tree.nodes:
    if n_.type=="MAP_RANGE": n_.inputs["To Min"].default_value=.12; n_.inputs["To Max"].default_value=.20
RPT.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=1; RPT.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value=.03
CLR=roof_set()
_sd=[s_ for o,tl,mir,s_ in OB if tl["p"]=="door" and not mir][0]; CLD=[clean("door",_sd,.09,.52,off=.002),clean("door",_sd,.50,1.,off=.006)]
for k_ in("roof","door"): print("범위",k_,{a_:np.round(b_,2).tolist() for a_,b_ in PN[k_].items() if a_ in("c","U","V","n")},LS[k_]["vs"][[0,-1]],LS[k_]["lo"][[0,12,-1]],LS[k_]["hi"][[0,12,-1]])
#      이름:      시작  걸리는시간  처음 자리(가운데 기준점)     처음 기울기(축,각)   바깥으로 들리는 거리  팔 뿌리
SPEC={"door":(7.10,.46,(.25,.38,.45),("Z",70),.22,(.3,.3,.40)),"scoop":(6.42,.46,(-.45,.34,.40),("Z",75),.30,(-.45,.30,.33)),"sill":(6.54,.40,(.10,.40,.15),("X",-95),.16,(.10,.35,.20)),"quarter":(6.70,.46,(-.95,.36,.48),("Z",-80),.32,(-1.0,.30,.45)),"deck":(6.92,.40,(-1.1,.20,.70),("X",60),.10,(-1.1,.2,.62)),
"fender":(7.06,.46,(1.35,.38,.45),("X",85),.30,(1.25,.30,.45)),"fenderR":(7.14,.42,(1.35,-.38,.45),("X",-85),.30,(1.25,-.30,.45)),"corner":(7.30,.42,(1.75,.42,.35),("Z",80),.26,(1.70,.35,.35)),"intakeR":(7.36,.40,(1.75,-.42,.35),("Z",-80),.26,(1.70,-.35,.35)),"grille":(7.50,.38,(1.85,0,.25),("Y",85),.20,(1.80,.0,.28)),"nose":(7.66,.36,(1.80,0,.50),("Y",-75),.18,(1.75,0,.48)),"lampL":(7.56,.34,(1.70,.50,.55),("Y",-80),.14,(1.70,.45,.5)),"lampR":(7.60,.34,(1.70,-.50,.55),("Y",-80),.14,(1.70,-.45,.5))}
def armobj():
    K=Mesh(); K.box((0,0,.5),(.030,.040,1),dK,ch=.2); K.box((0,.022,.5),(.012,.008,.92),aL,ch=.2); K2=Mesh(); K2.cyl((0,0,.5),.013,1,"Z",aL,14); J=Mesh(); J.cyl((0,0,0),.032,.06,"Y",gD,18); return mm("a71",K,Q7),mm("a72",K2,Q7),mm("a7j",J,Q7)
ARM7={g:armobj() for g in PAN}; ALL7=[]
def chain(tl,s_,fold):
    """판 묶음 안의 작은 판이 이웃 판에 경첩으로 매달려 접힌다. fold: 1 접힘, 0 펴짐"""
    P=PN[tl["p"]]; m=I4
    if tl["p"] in("mirrorL","mirrorR") or fold<=0: return m
    c,U_,W_,n_=[V(P[q]*s_) for q in("c","U","V","n")]; nu,nv_=P["nn"]; lo=P["lo"]; ce=P["cell"]
    ku,kv=(nu-1)//2,(nv_-1 if tl["p"] in("door","hood","roof") else (nv_-1)//2)                                   # 가운데 판이 팔에 붙어 있고 나머지는 그 밑에서 미끄러져 나온다
    d=V((0,0,0))
    for i_,k_,D,cz in((tl["iu"],ku,U_,ce[0]),(tl["iv"],kv,W_,ce[1])):
        n1=abs(i_-k_); sg=1 if i_>k_ else -1
        for q in range(n1): a=ez(max(0,min(1,fold*1.6-.45*q))); d-=D*(sg*cz*.93*a)+n_*(.016*ez(min(1,a*6)))
    return Tr(d)
def pmat(g,t):
    """겉판 묶음 g 의 (행렬, 접힘, 보임, 팔 뿌리)"""
    k,mir=g; sy=-1 if mir else 1
    if k=="door" and not mir:                       # 앞 경첩에서 토막이 차례로 미끄러져 나와 칼날처럼 들린 채 기다리다가 닫힌다
        c=V((.27,.93,.55)); t0=5.62
        if t<t0: return None
        o1=pin(t,t0,.18); up=ez(seg(t,t0+.10,t0+.62)); cl=pin(t,7.44,.34) if t>7.44 else 0; an=40*up*(1-cl); w=1-cl
        return Tr(0,-.40*(1-o1)+.13*up*w,-.16*(1-o1)+.04*up*w)@door(max(0,an))["DL"]@(lambda g,h:Tr(h)@Sc(g,g,g)@Tr(-h))(lerp(.22,1,ez(seg(t,t0,t0+.18))),V((.62,.45,.38))),1-ez(seg(t,t0+.14,t0+.66)),c,V((.95,.62,.45)),t<7.80
    if k=="hood":
        t0=6.86; c=V((1.6,-.07,.70))
        if t<t0: return None
        a=lerp(38,76,ez(seg(t,t0,t0+.45))); a=a*(1-kf(t,[(7.88,0),(7.96,-.05),(8.18,1,"in")])) if t>7.88 else a+.6*math.sin(t*9)
        return Tr(0,0,-.30*(1-pin(t,t0,.20)))@about((.95,0,.86),RY(-a)),1-ez(seg(t,t0+.08,t0+.56)),c,V((1.30,.25,.55)),t<8.18
    if k=="roof":                                  # 뒤에서 앞으로 뼈대를 타고 미끄러져 덮인다
        t0=6.98; c=V((.08,0,1.07))
        if t<t0: return None
        return Tr(0,0,-.16*(1-pin(t,t0,.18)))@about((-.72,0,1.03),RY(-9*(1-pin(t,t0+.40,.22)))),1-ez(seg(t,t0+.10,t0+.52)),c,V((-.62,.30,.60)),t<t0+.62
    t0,d,p0,(ax,an),out,root=SPEC[k]; t0+=.07 if mir and k!="door" else 0
    if t<t0: return None
    tl0=PAN[g][0][1]; s_=PAN[g][0][2]; c=V(PN[k]["c"]*s_); n=V(PN[k]["n"]*s_); p0=V((p0[0],p0[1]*sy,p0[2])); e=ez(seg(t,t0,t0+d*.78)); lk=pin(t,t0+d*.70,d*.30); an*=sy if ax!="Y" else 1
    pre=c+n*.085; p=p0*(1-e)**2+((p0+pre)/2+n*out*1.6+V((0,0,.10)))*2*e*(1-e)+pre*e*e; p=p-n*.085*max(-.3,lk) if t>t0+d*.70 else p
    r=M.Rotation(math.radians(an*(1-ez(seg(t,t0+.03,t0+d*.74)))),4,ax); return Tr(p)@r@Tr(-c),1-ez(seg(t,t0+.05,t0+d*.72)),c,V((root[0],root[1]*sy,root[2])),t<t0+d+.05
for (k,mir) in PAN:
    sy=-1 if mir else 1
    if k in SPEC and not(k=="door" and not mir): t0,d=SPEC[k][:2]; c=PN[k]["c"]; lockat(t0+d+(.07 if mir else 0),(c[0],c[1]*sy,c[2]),1.0)
    elif k=="door": lockat(7.78,(.3,sy*.95,.5),1.3)
    elif k=="hood": lockat(8.18,(2.0,.3,.65),1.6)
def aim(o,p,q): d=q-p; o.matrix_world=Tr(p)@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4()@Sc(1,1,max(.01,d.length))
def LOCK7(g): k,mir=g; return 7.80 if k=="door" and not mir else 8.16 if k=="hood" else 7.60 if k=="roof" else SPEC[k][0]+SPEC[k][1]+(.07 if mir else 0)
def panels7(t,DZ):
    BSV.default_value=1
    for g,L_ in PAN.items():
        r=pmat(g,t); A1,A2,AJ=ARM7[g]
        if r is None and g[0]=="door" and not g[1]: [hide(q,True) for q in CLD]
        if r is None: [hide(q,True) for z in L_ for q in((z[0],)+z[3:])]; [hide(q,True) for q in(A1,A2,AJ)]; continue
        m,fo,c,root,arm_=r
        if g==("door",False) or (g[0]=="door" and not g[1]):
            nw=t<7.80; ex=ez(seg(t,5.76,6.24)); W_=np.array(PN["door"]["V"])*np.array(_sd)*(LS["door"]["vs"][-1]-LS["door"]["vs"][0])
            for q,sf in zip(CLD,(0,1)): hide(q,not nw); key(q,DZ@m@Tr(V((-W_*.47*(1-ex)*sf).tolist()))@Tr(V((-np.array(PN["door"]["n"])*np.array(_sd)*.03*(1-ex)*sf).tolist())))
            if nw: [hide(q,True) for z in L_ if z[1]["p"]!="mirrorL" for q in((z[0],)+z[3:])]; L_=[z for z in L_ if z[1]["p"]=="mirrorL"]
        if g[0]=="roof":                              # 천장은 유리 컷에서 눈앞에서 밀려와 덮인다(여기서는 감춘다)
            for z in L_:
                if z[1]["p"]!="mirrorR": [hide(q,True) for q in((z[0],)+z[3:])]
            [hide(q,True) for q in(A1,A2,AJ)]; L_=[z for z in L_ if z[1]["p"]=="mirrorR"]; arm_=False
        for z in L_:
            o,tl,s_=z[:3]; mt=DZ@m@chain(tl,s_,fo); hide(o,False); key(o,mt); o.color=(1 if tl["p"] not in("lampL","lampR") else .45,1-ez(seg(t,LOCK7(g)-.05,min(8.295,LOCK7(g)+.30))),0,1)
            for q in z[3:]: hide(q,False); key(q,mt)
        vis=arm_ and fo<1.01 and g[0] not in("sill",); p=DZ@root; n=V(PN[g[0]]["n"]*L_[0][2]); q=DZ@m@(c-n*.05); d=q-p; L0=.42; h=math.sqrt(max(.0004,L0*L0-min(d.length,2*L0-.01)**2/4)); el=(p+q)/2+V((0,0,1))*h if d.length>.05 else p
        [hide(z,not vis) for z in(A1,A2,AJ)]; aim(A1,p,el); aim(A2,el,q); key(AJ,Tr(el))
# ================= 불꽃, 증기 =================
SP7=[]; gs=np.random.default_rng(21)
SPM=bpy.data.meshes["spk"]
for t_,p,s in EV:
    if s<.6 or t_>8.3: continue
    for _ in range(int(5*s)): o=bpy.data.objects.new("s7",SPM); LK(o); d=gs.normal(0,1,3); d[1]+=np.sign(p[1])*.8; d[2]=abs(d[2])*.7+.2; SP7.append((o,t_+float(gs.uniform(0,.03)),V(p),V((d/np.linalg.norm(d)*float(gs.uniform(.6,2.0))).tolist()),float(gs.uniform(.12,.28))))
P7=[]; n0=len(PUF)
for x_ in(1.35,-1.35):
    for s_ in(-1,1):
        for k in range(9): a=float(gp.uniform(0,6.28)); d=V((math.cos(a),math.sin(a)*.8+s_*.5,float(gp.uniform(.08,.35)))); puff(TL+float(gp.uniform(0,.07)),(x_+d.x*.15,s_*.95+d.y*.1,.06),d*float(gp.uniform(1.0,2.2)),.18,float(gp.uniform(.6,1.1)),float(gp.uniform(.5,.9)),float(gp.uniform(.35,.6)),(.50,.47,.42),k)
for t_,p in((2.22,(CX,0,.35)),(2.95,(1.5,0,.25)),(4.72,(EX,.2,.5)),(5.30,(EX,-.2,.6)),(7.60,(-.3,.5,1.0)),(8.19,(1.9,.5,.68)),(8.20,(1.9,-.4,.68))):
    for k in range(5): d=V((float(gp.uniform(-1,1)),float(gp.uniform(-1,1)),float(gp.uniform(.1,.9)))); puff(t_+.03*k,p,d*float(gp.uniform(.7,1.6)),.10,float(gp.uniform(.35,.6)),float(gp.uniform(.35,.6)),float(gp.uniform(.25,.45)),(.95,.97,1.0),k+int(t_*10))
P7=PUF[n0:]; del PUF[n0:]; CH7=[]
for x_ in(1.35,-1.35):
    for s_ in(-1,1):
        for k in range(10): o=bpy.data.objects.new("chip",cme); LK(o); CH7.append((o,TL+.01,V((x_+float(gp.uniform(-.2,.2)),s_*1.0,.03)),V((float(gp.uniform(-1.4,1.4)),s_*float(gp.uniform(.2,1.8)),float(gp.uniform(1.0,2.6)))),float(gp.uniform(.008,.020)),float(gp.uniform(5,20))))
KL=bpy.data.lights.new("k7","AREA"); KL.size=1.6; RC=bpy.data.collections.new("rc7"); RC.objects.link(PG); RC.objects.link(PW); KL.color=(1,.96,.90); KLO=bpy.data.objects.new("k7",KL); LK(KLO); KLO.light_linking.receiver_collection=RC
for c_ in RC.collection_objects: c_.light_linking.link_state="EXCLUDE"
# ================= 카메라 =================
CUT6=list(CUT); _cam6=camera
def camera(t):
    """film6 시간으로 부르는 카메라: 그쪽 컷 시각으로 계산한다(뒷모습 컷은 전조등 가까운 컷으로 바꿈)"""
    if 6.98<=t<7.45: return look(V(kf(t,[(6.98,(4.30,1.10,.50)),(7.45,(4.05,1.45,.66))])),V(kf(t,[(6.98,(1.95,.52,.56)),(7.45,(1.90,.62,.58))])),kf(t,[(6.98,-8),(7.45,3)])+shake(t,2)*.9)@Tr(shake(t,0)*.012,shake(t,1)*.012,0),kf(t,[(6.98,40),(7.45,31)])
    if t>=7.45: u=kf(t,[(7.45,0),(8.75,1)]); return look(V((4.75,2.15,.78)).lerp(PP,u),V((.95,.42,.62)).lerp(PP+PF*8.2,u),kf(t,[(7.45,5),(8.75,0)])+shake(t,2)*.9)@Tr(shake(t,0)*.012,shake(t,1)*.012,0),(kf(t,[(7.45,29),(8.75,PL*1.02)]) if t<8.75 else PL*(1.02+.08*(lambda x:x*x/1.2 if x<.6 else x-.3)(t-8.75)/1.6))
    c7=list(CUT); CUT[:]=CUT6
    try: return _cam6(t)
    finally: CUT[:]=c7
CUT[:]=[0,1.10,2.10,3.08,4.38,5.30,6.36,7.26,8.30,8.90,9.33,9.80]
HIT7=[(t_,.45*s) for t_,p,s in EV if s>=.7]+[(TL,2.6),(8.18,2.0),(2.12,1.4)]
def shake7(t,k): a=min(2.6,sum(q*math.exp(-(t-h)*11) for h,q in HIT7 if t>=h)); return a*(math.sin(t*36+k*2.1)*.65+math.sin(t*53+k)*.35)+.16*math.sin(t*2.7+k*1.7)+.09*math.sin(t*6.1+k*2.9)
cam6=camera
def camera7(t):
    if t<T_A: return cam6(t)
    if t>=T_B: return cam6(t-SH)
    k=.010
    if t<3.08:  # 등뼈가 화면 쪽으로 뻗어 나온다
        p=polar(kf(t,[(2.10,20),(3.08,38)]),kf(t,[(2.10,2.0),(2.40,1.75),(3.08,3.35,"s")]),kf(t,[(2.10,.62),(2.5,.80),(3.08,1.10)]),C); q=(kf(t,[(2.10,.3),(3.08,.75)]),0,.26); l=kf(t,[(2.10,26),(2.40,32),(3.08,27)]); ro=kf(t,[(2.10,-11),(2.5,8),(3.08,-4)])
    elif t<4.38: # 앞바퀴 하나가 처음부터 끝까지 조립된다
        p=kf(t,[(3.08,(2.20,1.72,.86)),(3.70,(1.92,2.10,.66)),(4.12,(2.20,2.35,.48)),(4.38,(2.40,2.55,.44))]); q=kf(t,[(3.08,(1.30,.48,.40)),(3.70,(1.32,.78,.42)),(4.38,(1.28,.84,.36))]); l=kf(t,[(3.08,27),(3.55,33),(3.95,37),(4.13,38),(4.30,30,"in"),(4.38,28)]); ro=kf(t,[(3.08,9),(3.7,-6),(4.13,-9),(4.30,3,"in"),(4.38,5)])
    elif t<5.30: # 엔진: 위에서 내려다본다
        p=kf(t,[(4.38,(.55,1.55,1.95)),(5.30,(.10,1.85,1.55))]); q=kf(t,[(4.38,(-.90,.0,.42)),(5.30,(-1.02,.0,.56))]); l=kf(t,[(4.38,29),(4.75,33),(5.05,40),(5.30,33)]); ro=kf(t,[(4.38,14),(4.9,-4),(5.30,7)])
    elif t<6.36: # 좌석·배터리·지붕 뼈대
        p=kf(t,[(5.30,(1.95,2.75,1.55)),(6.36,(3.3,2.9,1.10))]); q=kf(t,[(5.30,(.15,.25,.40)),(6.36,(.35,.10,.58))]); l=kf(t,[(5.30,27),(5.60,32),(5.95,27),(6.36,26)]); ro=kf(t,[(5.30,-9),(5.85,5),(6.36,-3)])
    elif t<7.26: # 옆면 겉판이 뒤에서 앞으로 한 장씩
        p=kf(t,[(6.36,(2.7,3.35,.95)),(7.26,(3.9,3.0,.80))]); q=kf(t,[(6.36,(-.35,.45,.55)),(6.9,(.15,.45,.60)),(7.26,(.85,.40,.60))]); l=kf(t,[(6.36,27),(6.66,32),(6.95,28),(7.26,29)]); ro=kf(t,[(6.36,8),(6.8,-5),(7.26,4)])
    else:       # 앞모습이 닫히고 보닛이 마지막에 덮인다
        p=kf(t,[(7.26,(4.7,2.05,.85)),(7.90,(4.9,1.95,.80)),(8.18,(4.35,1.70,.72),"in"),(8.30,(4.6,1.8,.74),"out")]); q=kf(t,[(7.26,(1.35,.10,.72)),(7.90,(1.25,.08,.78)),(8.18,(1.6,.08,.58),"in"),(8.30,(1.6,.08,.57))]); l=kf(t,[(7.26,27),(7.60,31),(7.90,27),(8.18,31,"in"),(8.30,28)]); ro=kf(t,[(7.26,-8),(7.7,5),(8.10,-4),(8.18,1,"in"),(8.30,3)])
    return look(V(p),V(q),ro+shake7(t,2)*.8)@Tr(shake7(t,0)*k,shake7(t,1)*k,0),l
MINE=CLR+CLD+[o for o,_ in PARTS]+[q for L_ in PAN.values() for z in L_ for q in z[3:]]+[q for a in ARM7.values() for q in a]+[z[0] for z in SP7]+[z[0] for z in P7]+[z[0] for z in CH7]
CARS=[o for o,*_ in OB]; LATE=[SPL,WING,DIF,RFA,RLA,TUB,BDY,LOU,*SEA,*[o for o,_ in EH],*[o for o,_ in HL]]
def pose7(t):
    tt=t if t<T_B else t-SH; camfix=camera7(t)
    globals()["camera"]=lambda _t:camfix
    pose5(min(tt,2.98) if t<T_B else tt); [hide(o,True) for o in OLD]
    DZ=Tr(0,0,lift7(t))
    if t<T_B:
        [hide(o,True) for o in CARS+LATE]; hide(MAN,t>=1.10)
        if t>=T_A:
            [hide(o,o.hide_render or t>4.60) for o in SH_+[c[0] for c in COR8]+NEO+IN2]; u=ez(seg(t,2.98,3.4))
            if t>2.98: [hide(o,t>4.60) for o in SH_+[c[0] for c in COR8]]; [hide(o,True) for o in NEO]
            for o in SUITE-{MAN}: o.matrix_world=Tr(0,0,-.03*u)@o.matrix_world
        cyS.default_value=.45*kf(t,[(.60,0),(.68,14),(.80,5),(.90,14),(1.28,5),(1.36,1.5),(1.50,7),(1.62,12),(2.1,6),(2.6,4),(TL,3.5),(TL+.05,7),(5,3),(8,2.5)])
        for l,_,_ in HLL: l.energy=0
        RL_.energy=0; NL.energy=NL.energy if t<2.4 else 0
        FLO.location=V((.3,0,.35)); FL_.energy=kf(t,[(1.56,0),(1.7,5),(2.08,7),(2.16,30,"out"),(2.6,10),(3.1,3),(5,0)])
    elif t<9.05:                                   # 유리가 덮이는 동안 안에는 진짜 속 부품이 보인다
        g6=kf(t-SH,[(5.98,1.45),(6.50,-1.25,"l")]); wvS.default_value=min(wvS.default_value,1.3)      # 유리 앞머리의 빛줄은 한 줄만, 약하게
        for o,x in EH: hide(o,o.hide_render or abs(x-g6)>.055)
    if t>=8.90: orS.default_value=0                  # 판 사이 틈으로 좌석의 주황 빛줄이 비치지 않게
    [hide(o,True) for o,*_ in HL]                    # 전조등 위에 덧댄 흰 띠는 가까이서 스티커처럼 보여 뺀다(사진 속 등과 바닥 빛만 쓴다)
    hide(RFA,t<6.9); key(RFA,Tr(-2.13,0,.60))
    # 스플리터·윙·디퓨저는 보닛과 함께
    if T_A<=t<T_B:
        for o,a,b,z in((WING,7.62,(-1.70,-2.02),(.80,.98)),(DIF,7.40,(-1.75,-2.12),(.24,.24)),(SPL,7.86,(1.95,2.34),(.150,.150))):
            e=pin(t,a,.26); hide(o,t<a); key(o,DZ@Tr(lerp(*b,e),0,lerp(*z,e))@(RY(-24*(1-e)) if o is WING else I4))
    show=T_A<=t<9.05
    [hide(q,True) for q in CLR+(CLD if not T_A<=t<T_B else [])]
    for o,fn in PARTS:
        m=fn(t) if show else None; hide(o,m is None)
        if m is not None: key(o,DZ@m)
    if T_A<=t<T_B: panels7(t,DZ)
    else: BSV.default_value=0; [hide(q,True) for L_ in PAN.values() for z in L_ for q in z[3:]]; [hide(q,True) for a in ARM7.values() for q in a]
    for o,t0,p,v,lf in SP7:
        a=t-t0; hide(o,not 0<=a<lf)
        if 0<=a<lf: w_=v+V((0,0,-9.8*a)); q=p+v*a+V((0,0,-4.9*a*a)); q.z=max(q.z,.01); key(o,Tr(q)@V((1,0,0)).rotation_difference(w_).to_matrix().to_4x4()@Sc(.011*w_.length+.004,.016*(1-a/lf)+.004,.016*(1-a/lf)+.004))
    for o,t0,p,v,s_,w in CH7:
        a=t-t0; hide(o,not 0<=a<.75)
        if 0<=a<.75: q=p+v*a+V((0,0,-4.9*a*a)); q.z=max(q.z,.008); key(o,Tr(q)@Rt(w*a,"X")@Rt(w*.7*a,"Z")@M.Scale(s_,4))
    Rm=camfix[0].to_3x3().to_4x4()
    for o,t0,p,v,s0_,s1_,lf,al,col,sd in P7:
        a=t-t0; hide(o,not 0<=a<lf)
        if 0<=a<lf: u=a/lf; q=p+v*(1-math.exp(-a*4))/4+V((0,0,.10*a)); key(o,Tr(q)@Rm@Rt(sd*1.3+a*.6,"Z")@M.Scale(s0_+(s1_-s0_)*(1-(1-u)**2.2),4)); o.color=(*col,al*min(1,a*18)*(1-u)**1.5)
    KL.energy=95 if T_A<=t<9.05 else 0
    if KL.energy: pc=camfix[0].translation; KLO.matrix_world=look(V((pc.x*.6+.3,pc.y*.7+1.0,2.9)),V((pc.x*.25,.1,.45)))
pose6=pose5
ALL+= [o for o in MINE if o not in ALL]
for o in ALL: o.rotation_mode="QUATERNION"
def shot7(t,out):
    # 부모 없는 뒤집힌(-1배) 부품은 위치·회전·크기로 나눠도 그대로 유지된다
    for o in ALL+[co]: o.animation_data_clear()
    i=sum(t>=c for c in CUT); s0=.25/30; d1=s0 if sum(t+s0>=c for c in CUT)==i else 0; d0=s0 if sum(t-s0>=c for c in CUT)==i else 0; pq={}
    for fr,dt in((0,-d0),(2,d1),(1,0)):
        pose7(t+dt); bpy.context.view_layer.update()
        for o in ALL+[co]:
            if o.hide_render: continue
            q=o.rotation_quaternion.copy()
            if o in pq and pq[o].dot(q)<0: q.negate(); o.rotation_quaternion=q
            pq[o]=q; [o.keyframe_insert(c,frame=fr) for c in("location","rotation_quaternion","scale")]
    for o in ALL+[co]:
        for c in fcs(o):
            for k in c.keyframe_points: k.interpolation="LINEAR"
    S.frame_set(1); S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.0; S.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a,b,st,w,sp=map(int,sys.argv[1:6]); d=os.environ.get("OUT","f7"); os.makedirs(os.path.join(HERE,d),exist_ok=True); setup(w,round(w*16/9),sp,"gpu" in sys.argv); S.render.film_transparent=False; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=64; S.render.use_persistent_data=True
    print("부품 물체",len(PARTS)+len(PAN),"맞물림",len(EV),flush=True)
    for fr in range(a,b,st):
        o=os.path.join(HERE,d,f"{fr:04d}.png")
        if os.path.exists(o): continue
        q=time.time(); shot7(fr/30,o); print(fr,round(time.time()-q,1),flush=True)
