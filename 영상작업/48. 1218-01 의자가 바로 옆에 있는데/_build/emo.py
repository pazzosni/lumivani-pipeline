from PIL import Image, ImageDraw, ImageFont
import PIL; print(PIL.__version__)
f = ImageFont.truetype(r"C:\Windows\Fonts\seguiemj.ttf", 109)
im = Image.new("RGBA", (560, 160), (255,255,255,255)); d = ImageDraw.Draw(im)
d.text((10, 10), "😑🤦😤🙄", font=f, embedded_color=True)
im.save(r"_build\geo\emo.png")
