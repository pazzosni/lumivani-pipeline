# 사람 영역(자막·글자 아래)이 멈춘 구간 찾기
import subprocess,numpy as np
w,h=270,480; r=subprocess.run(['ffmpeg','-v','error','-i','../final/1224-02_final.mp4','-vf','scale=270:480,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,h,w).astype(np.int16)[:,190:325,60:235]; d=np.abs(np.diff(a,axis=0)); d=np.sort(d.reshape(len(d),-1),1)[:,-1200:].mean(1)
st=None
for i,q in enumerate(list(d<1.6)+[False]):
    if q and st is None: st=i
    if not q and st is not None:
        if i-st>=9: print('거의 멈춤 %.2f~%.2f'%(st/30,i/30))
        st=None
