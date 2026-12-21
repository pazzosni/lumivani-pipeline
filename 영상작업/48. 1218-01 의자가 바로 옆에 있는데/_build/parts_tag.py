def tag(text):
    s = 2; f = ImageFont.truetype(FB, 38 * s); tw = f.getlength(text); w, h = int(tw + 56 * s), int(66 * s)
    im = Image.new("RGBA", (w + 40 * s, h + 40 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * s, 24 * s, 20 * s + w, 24 * s + h), radius=h // 2, fill=(0, 0, 0, 70)); im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im); d.rounded_rectangle((20 * s, 20 * s, 20 * s + w, 20 * s + h), radius=h // 2, fill=(20, 22, 28, 190), outline=(255, 255, 255, 110), width=2 * s)
    d.text((20 * s + w / 2, 20 * s + h / 2), text, font=f, fill="white", anchor="mm")
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
