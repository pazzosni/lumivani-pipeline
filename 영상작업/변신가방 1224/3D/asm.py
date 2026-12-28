import sys,glob; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from comp import *; import subprocess
d,w,h,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
SH={"a":(3.3,436,700,7),"b":(1.45,432,665,4),"c":(1.22,424,635,2)}
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(w,h),"-r","30","-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE); T=0
for n in "abc":
    z,x,y,b=SH[n]; pl=plate(z,x,y,w,h,b*w/720); fs=sorted(glob.glob(d+"/%s_*.png"%n)); hit=dict(a=[21],b=[51],c=[9,87])[n]
    for k,f in enumerate(fs):
        o=over(pl,cv2.imread(f,-1)); u=k/len(fs); t=T/30; s=1.012+.03*u
        q=sum(np.exp(-(k-i)/4.)*np.sin((k-i)*2.2)*(k>=i) for i in hit)*3.0*w/720
        dx=(np.sin(t*1.7)+.5*np.sin(t*3.1+1))*1.3*w/720; dy=(np.sin(t*2.1+2)+.5*np.sin(t*3.7))*1.3*w/720+q
        M=np.float32([[s,0,w/2*(1-s)+dx],[0,s,h/2*(1-s)+dy]]); o=cv2.warpAffine(o,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        p.stdin.write(cv2.cvtColor(o,cv2.COLOR_BGR2RGB).tobytes()); T+=1
p.stdin.close(); p.wait(); print(T)
