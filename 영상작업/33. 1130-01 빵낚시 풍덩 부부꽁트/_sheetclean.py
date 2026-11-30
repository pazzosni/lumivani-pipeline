import sys, numpy as np, cv2
sys.path.insert(0,'..'); import wm_clean
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
a=np.asarray(Image.open(src).convert('RGB')).copy(); h,w=a.shape[:2]
s=min(w,h)/1536.0; cx,cy,r=w-255.5*s,h-255.5*s,52*s
st=wm_clean._star(h,w,cx,cy,r+3); m=cv2.dilate(st,np.ones((9,9),np.uint8))*255
a=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA)
Image.fromarray(a).save(dst)
Image.fromarray(a).crop((w-500,h-500,w,h)).save('preview/clean_corner.jpg')
