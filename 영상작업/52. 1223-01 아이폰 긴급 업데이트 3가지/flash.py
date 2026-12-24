# 훅 3초의 번쩍임 세기(WCAG 방식 근사): 화면 25% 이상이 상대휘도 0.1 이상 오르내린 횟수, 빨강 번쩍임도
import subprocess,numpy as np
r=subprocess.run(["ffmpeg","-loglevel","error","-t","3","-i","final/1223-01_final_v2.mp4","-vf","scale=54:96","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,96,54,3)/255.;L=np.where(F<=.04045,F/12.92,((F+.055)/1.055)**2.4);Y=L@[.2126,.7152,.0722];print("평균 밝기",np.round(Y.mean((1,2)),2).tolist())
E=[(round((i+1)/30,2),round(float((d>.1).mean()),2),round(float((d<-.1).mean()),2)) for i,d in enumerate(np.diff(Y,axis=0)) if max((d>.1).mean(),(d<-.1).mean())>.25];print("큰 밝기 변화(시각, 밝아진 넓이, 어두워진 넓이)",E)
