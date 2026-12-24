from build import *
im = room(.7, pic("room"), clip("a1", .7), 1.); im = im.transform((w, h), Image.AFFINE, (1, 0, 0, 0, 1, 70), Image.BICUBIC, fillcolor=(30, 28, 26)); k = np.asarray(im).copy(); k[h - 70:] = k[h - 140:h - 70][::-1]; im = Image.fromarray(k)
d = ImageDraw.Draw(im); d.rectangle([82, 172, 638, 286], (0, 0, 0)); d.rectangle([76, 166, 632, 280], (165, 14, 18)); d.rectangle([82, 172, 626, 274], None, (240, 232, 205), 3); tx(d, 354, 222, "MUST KNOW", 136, (250, 244, 214), "mm", 5)
d.rectangle([40, 640, 680, 890], (12, 20, 74)); d.rectangle([48, 648, 672, 882], None, (240, 232, 205), 4); tx(d, 360, 706, "CHECK YOUR TREE", 94, (250, 246, 230), "mm", 5); tx(d, 360, 806, "TONIGHT!", 150, (255, 226, 70), "mm", 6)
d.rectangle([40, 1034, 680, 1106], (165, 14, 18)); tx(d, 360, 1068, "MAGNET TOYS RECALLED", 78, (250, 246, 230), "mm", 4)
o = vhs(im, .7, 21, []); a = tag("AI DRAMATIZATION", 28); o.paste(a, (118, 432), a); o.save(os.path.join(FIN, EP + "_thumb.jpg"), quality=93); o.resize((540, 960)).save("preview/th.jpg")
