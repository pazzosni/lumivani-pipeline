from panels import *
cv2.imwrite('car_matte.png',matte*255)
o=im.copy(); o[matte==0]=(255,0,255); cv2.imwrite('chk_matte.png',cv2.resize(o[660:1130],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)); print(matte.sum())
