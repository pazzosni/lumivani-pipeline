from PIL import Image, ImageDraw, ImageFont
import glob
R=[("0초",["k1j_02","k1i_03","k1k_05"]),("1초",["k2j_01","k2i_02","k2j_04"]),("2초",["k3g_01","k3g_02","k3e_05"])]
W=680;h=1190;B=64;F=ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf",38)
G=Image.new("RGB",(W*3+40,(h+B)*3),"#181818");D=ImageDraw.Draw(G)
for r,(t,L) in enumerate(R):
    for c,n in enumerate(L):
        G.paste(Image.open(f"후보_훅v2/{n}.png").convert("RGB").resize((W,h),Image.LANCZOS),(c*(W+20),r*(h+B)+B)); D.text((c*(W+20)+12,r*(h+B)+6),f"{t}  {n}.png",fill="white",font=F)
G.save("preview/훅v2_그림후보.jpg",quality=90);print(G.size)
Z=[("k1j_02",(100,480,420,800)),("k1i_03",(0,540,470,1010)),("k1k_05",(20,350,720,1050)),("k2j_01",(0,820,330,1150)),("k2i_02",(0,820,330,1150)),("k2j_04",(0,820,330,1150)),("k2j_01",(0,250,420,670)),("k2i_02",(0,250,420,670)),("k2j_04",(0,250,420,670)),("k3g_01",(20,560,640,1180)),("k3g_02",(20,560,640,1180)),("k3e_05",(20,560,640,1180))]
S=Image.new("RGB",(2000,1500))
for i,(n,b) in enumerate(Z):
    im=Image.open(f"후보_훅v2/{n}.png").convert("RGB").crop(b).resize((500,500),Image.LANCZOS);ImageDraw.Draw(im).text((4,470),n,fill="lime",font_size=22);S.paste(im,(i%4*500,i//4*500))
S.save("preview/hk2_zoom.jpg",quality=90)
