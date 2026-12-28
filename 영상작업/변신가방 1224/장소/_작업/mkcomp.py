# comp2.py 복사본 → comp_장소.py : 폴더를 인자로 받고, 렌더는 사진판_3D/frames를 읽기만, 옛 공항 울타리 조각은 지운다
s=open("comp2.py",encoding="utf-8").read()
s=s.replace('"""python comp2.py 결과.mp4','"""python comp_장소.py 장소 결과.mp4',1).replace("import cv2,numpy as np,subprocess,sys,json","import cv2,numpy as np,subprocess,sys,json\nfrom align import rd\nPL=sys.argv.pop(1)")
s=s.replace('up(cv2.imread(f)) for f in("BG.png","BAG.png","F.png")','up(rd(f"../{PL}/{f}")) for f in("빈배경.png","가방_닫힘.png","차_있음.png")')
s=s.replace('cv2.imread(f"frames/{min(fr,round(6.0*30)):04d}.png",-1)','cv2.imdecode(np.fromfile(f"../../사진판_3D/frames/{min(fr,round(6.0*30)):04d}.png",np.uint8),-1)')
# 지붕이 제자리에 잠긴 뒤(4.85초~): 지붕 윤곽 바로 바깥에 붙어 온 공항 울타리 조각을 지운다
s=s.replace('a=r[...,3:]/255*RAMP;','a=r[...,3:]/255*RAMP; a=a*(1-CUT*min(1,max(0,(t-4.78)/.07)));')
s=s.replace("ez=lambda x:","""CA=up(cv2.imread("car_a.png",0))[Y0*G:Y1*G].astype(np.float32)[...,None]/255; CUT=np.zeros_like(CA); CUT[(683-Y0)*G:(712-Y0)*G,372*G:560*G]=1; CUT=CUT*(1-CA)
ez=lambda x:""",1)
s=s.replace('f"c_{i}.jpg",frame(int(i))','f"c_{int(i):03d}.png",frame(int(i))')
open("comp_장소.py","w",encoding="utf-8").write(s)
