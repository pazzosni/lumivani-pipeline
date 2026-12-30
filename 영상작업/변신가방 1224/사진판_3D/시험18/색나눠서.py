# grade10.py 와 같은 색 보정을 나눠서 한다. python 색나눠서.py k n
import sys,os,glob,cv2,grade10 as g
k,n=map(int,sys.argv[1:3]); os.makedirs("hd12g",exist_ok=True)
for p in sorted(glob.glob("hd12/*.png"))[k::n]:
    b=os.path.basename(p); q="hd12g/"+b
    if not os.path.exists(q): cv2.imwrite(q,g.grade(cv2.imread(p),int(b[:4])))
