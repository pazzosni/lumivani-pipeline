import cv2,numpy as np
F=cv2.imread("F.png"); 
from align import rd
c=rd("후보/백화점_04_맞춤.png"); d=(c.astype(int)-F).mean(2)
for y in range(1150,1650,60): print(y,[int(cv2.blur(d.astype(np.float32),(31,31))[y,x]) for x in range(30,928,110)])
cv2.imwrite("x.png",np.hstack([F[1050:1500,:600],c[1050:1500,:600]]))
