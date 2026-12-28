from PIL import Image
G=8; W=2000; w=(W-3*G)//4
F=["../고른_앞.png","앞_1.png","앞_2.png","앞_3.png"]; B=["../고른_뒤.png","뒤_1.png","뒤_2.png","뒤_3.png"]
r=[[Image.open(f).convert("RGB") for f in L] for L in (F,B)]
hs=[w*L[0].height//L[0].width for L in r]
s=Image.new("RGB",(4*w+3*G,sum(hs)+G),"white"); y=0
for L,h in zip(r,hs):
    for i,m in enumerate(L): s.paste(m.resize((w,h),Image.LANCZOS),(i*(w+G),y))
    y+=h+G
s.save("단계비교.jpg",quality=93); print(s.size)
