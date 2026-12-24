from core import *
S=Image.new("RGB",(270*9,480*2)); F=frames_("clump")
for i in range(18):
    f=F[min(len(F)-1,i+2)]; f=f if not isinstance(f,bytes) else Image.frombytes("RGB",(w,h),f); S.paste(f.resize((270,480)),(i%9*270,i//9*480))
S.save("preview/cs.jpg")
