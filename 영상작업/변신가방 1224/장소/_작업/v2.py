import cv2,numpy as np,json
from align import rd,wr
F=rd("F.png").astype(float); a=cv2.imread("car_a.png",0)[...,None]/255.; wr("후보/골목고정_02_임시차.png",(F*a+rd("후보/골목고정_02.png")*(1-a)).astype(np.uint8))
