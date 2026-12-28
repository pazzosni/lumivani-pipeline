import cv2,sys,numpy as np
f,x0,y0,x1,y1,s,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]; im=cv2.imdecode(np.fromfile(f,np.uint8),1)[y0:y1,x0:x1]
if len(sys.argv)>8: im=np.clip(255*(im/255.)**float(sys.argv[8]),0,255).astype(np.uint8)
o=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
for x in range((x0+9)//10*10,x1,10): cv2.line(o,((x-x0)*s,0),((x-x0)*s,o.shape[0]),(0,255,255) if x%50==0 else (0,140,0),1); (x%50==0 or s>6 and x%20==0) and cv2.putText(o,str(x),((x-x0)*s+2,12),0,.45,(0,0,255),1)
for y in range((y0+9)//10*10,y1,10): cv2.line(o,(0,(y-y0)*s),(o.shape[1],(y-y0)*s),(0,255,255) if y%50==0 else (0,140,0),1); (y%50==0 or s>6 and y%20==0) and cv2.putText(o,str(y),(2,(y-y0)*s+12),0,.45,(0,0,255),1)
cv2.imwrite(out,o)
