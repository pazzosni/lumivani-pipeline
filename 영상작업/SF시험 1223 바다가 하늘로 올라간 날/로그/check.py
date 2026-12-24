import subprocess,numpy as np
p=subprocess.run(["ffmpeg","-v","error","-i","final/SF시험_v1.mp4","-vf","scale=270:480","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
f=np.frombuffer(p,np.uint8).reshape(-1,480,270).astype(float); print("프레임",len(f))
d=np.abs(np.diff(f,axis=0)).mean((1,2)); print("끝→처음 차이 %.2f, 보통 이웃 차이 중앙값 %.2f"%(np.abs(f[-1]-f[0]).mean(),np.median(d)))
print("멈춘 프레임(차이<0.25배)",[round(i/30,2) for i in np.where(d<np.median(d)*.25)[0]][:12])
m=f.mean((1,2)); j=np.abs(m[2:]-2*m[1:-1]+m[:-2]); print("밝기 튐 상위",[(round((i+1)/30,2),round(j[i],2)) for i in np.argsort(j)[-6:]])
s=np.array([d[i]-(d[i-1]+d[i+1])/2 for i in range(1,len(d)-1)]); print("움직임 튐 상위",[(round((i+1)/30,2),round(s[i],2)) for i in np.argsort(s)[-6:]])
