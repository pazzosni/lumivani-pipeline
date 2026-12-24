# -*- coding: utf-8 -*-
"""뉴스 소품(직접 그린 SVG → 투명 PNG, icons 폴더).  run.py props.py [이름,이름]"""
import os, sys, subprocess, time, math
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "icons"); TMP = os.path.join(H, "_build", "svg"); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
DEF = '''<defs><radialGradient id="b" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="#C79BFF"/><stop offset=".35" stop-color="#8E4FE8"/><stop offset=".8" stop-color="#5A1FB4"/><stop offset="1" stop-color="#3B1080"/></radialGradient>
<linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="#E8303A"/><stop offset=".62" stop-color="#C8141F"/><stop offset="1" stop-color="#8E0A14"/></linearGradient>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#FFE27A"/><stop offset="1" stop-color="#E0A21C"/></linearGradient>
<linearGradient id="k" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3A3D46"/><stop offset="1" stop-color="#15161B"/></linearGradient>
<linearGradient id="x" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0C2C44"/><stop offset="1" stop-color="#04121F"/></linearGradient></defs>'''
bal = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#b)"/><ellipse cx="{x-r*.34:.0f}" cy="{y-r*.42:.0f}" rx="{r*.24:.0f}" ry="{r*.15:.0f}" fill="#fff" opacity=".65" transform="rotate(-32 {x-r*.34:.0f} {y-r*.42:.0f})"/>'
def ln(d, c, w, o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
gut = "M330 760 C330 690 420 690 480 720 C540 745 660 690 672 760 C682 820 600 822 520 806 C440 792 330 800 332 868 C334 930 430 916 500 896 C580 874 676 884 672 948 C668 1010 580 1004 500 984 C440 968 372 976 380 1030"
P = {
 "ball": (400, 400, bal(200, 200, 190)),
 "box": (1000, 760, '<path d="M90 60 H910 V730 H90Z" fill="url(#r)"/><path d="M90 60 H910 V130 H90Z" fill="#5E0510" opacity=".45"/><rect x="430" y="60" width="140" height="670" fill="url(#g)"/>'),
 "boxin": (1000, 200, '<path d="M90 190 L170 20 H830 L910 190Z" fill="#3A030A"/><path d="M170 20 H830 L910 190 H880 L815 45 H185 L120 190 H90Z" fill="#A50F1B"/>'),
 "lid": (1000, 460, '<path d="M50 260 H950 V430 H50Z" fill="url(#r)"/><rect x="420" y="260" width="160" height="170" fill="url(#g)"/><path d="M490 262 C380 60 190 50 205 160 C215 250 380 262 490 262Z M510 262 C620 60 810 50 795 160 C785 250 620 262 510 262Z" fill="url(#g)" stroke="#B87C0E" stroke-width="10"/><path d="M480 250 C410 160 300 110 270 155 M520 250 C590 160 700 110 730 155" fill="none" stroke="#B87C0E" stroke-width="10"/><rect x="452" y="205" width="96" height="72" rx="26" fill="#FFD45A" stroke="#B87C0E" stroke-width="10"/>'),
 "case": (900, 520, '<rect x="30" y="60" width="840" height="430" rx="120" fill="url(#k)" stroke="#000" stroke-width="10"/><rect x="62" y="92" width="776" height="366" rx="96" fill="none" stroke="#666B78" stroke-width="10" stroke-dasharray="16 12"/><path d="M60 235 H840" stroke="#8B909C" stroke-width="16" stroke-dasharray="12 8"/><rect x="655" y="210" width="60" height="50" rx="10" fill="#C9CDD6"/><rect x="673" y="252" width="26" height="86" rx="12" fill="#AEB3BE"/>' + ln("M150 150 C260 120 420 118 540 124", "#777C88", 14, .7)),
 "xray": (1000, 1240, '<rect x="8" y="8" width="984" height="1224" rx="34" fill="url(#x)" stroke="#B9D8EA" stroke-width="16"/>'
    + '<path d="M250 40 C150 120 170 330 215 480 C250 610 238 700 205 830 C180 950 200 1100 240 1215 H760 C800 1100 820 950 795 830 C762 700 750 610 785 480 C830 330 850 120 750 40Z" fill="#5FA9CF" opacity=".28" stroke="#A9E0FA" stroke-width="9"/>'
    + "".join(f'<rect x="470" y="{70+i*84}" width="60" height="62" rx="16" fill="#D9F3FF" opacity=".5"/>' for i in range(8))
    + "".join(ln(f"M465 {110+i*78} C{380-i*6} {80+i*78} {265} {130+i*78} {268+i*6} {205+i*76}", "#D9F3FF", 21, .42) + ln(f"M535 {110+i*78} C{620+i*6} {80+i*78} {735} {130+i*78} {732-i*6} {205+i*76}", "#D9F3FF", 21, .42) for i in range(5))
    + '<path d="M250 1080 C300 990 420 1060 500 1130 C580 1060 700 990 750 1080 C770 1150 700 1200 640 1215 H360 C300 1200 230 1150 250 1080Z" fill="#D9F3FF" opacity=".25"/>'
    + ln(gut, "#1B4E6C", 74) + ln(gut, "#8FD3F3", 60, .75) + ln(gut, "#CFF1FF", 14, .5)),
 "bagback": (800, 940, '<path d="M50 90 H750 L735 900 Q400 935 65 900Z" fill="#CFE6F5" opacity=".55"/>'),
 "bagfront": (800, 940, '<path d="M50 90 H750 L735 900 Q400 935 65 900Z" fill="#E8F6FF" opacity=".22" stroke="#fff" stroke-width="14"/><path d="M50 90 H750 V165 H50Z" fill="#2E7BE0"/><path d="M50 127 H750" stroke="#BFDcff" stroke-width="10"/>' + ln("M130 230 C110 420 118 620 132 800", "#fff", 22, .7) + ln("M190 240 C182 300 180 340 182 400", "#fff", 14, .6)),
 "phone": (760, 1300, '<rect x="10" y="10" width="740" height="1280" rx="96" fill="#101216" stroke="#C6CBD4" stroke-width="12"/><rect x="44" y="44" width="672" height="1212" rx="66" fill="#F4F7FB"/><rect x="290" y="66" width="180" height="40" rx="20" fill="#101216"/>'),
 "save": (300, 300, '<rect x="8" y="8" width="284" height="284" rx="70" fill="#FFDE28"/><path d="M95 62 H205 V240 L150 192 L95 240Z" fill="#15161B"/>'),
 "share": (300, 300, '<rect x="8" y="8" width="284" height="284" rx="70" fill="#fff"/><path d="M168 66 L250 142 L168 218 V172 C110 170 74 190 50 232 C54 160 96 116 168 112Z" fill="#15161B"/>'),
 "warn": (400, 360, '<path d="M200 22 L382 338 H18Z" fill="#FFDE28" stroke="#15161B" stroke-width="22" stroke-linejoin="round"/><rect x="180" y="118" width="40" height="122" rx="18" fill="#15161B"/><circle cx="200" cy="284" r="24" fill="#15161B"/>'),
 "check": (200, 200, '<circle cx="100" cy="100" r="94" fill="#19B45B"/>' + ln("M54 104 L88 138 L148 68", "#fff", 24)),
 "cross": (300, 300, '<rect x="8" y="8" width="284" height="284" rx="50" fill="#E3202B"/><path d="M120 60 H180 V120 H240 V180 H180 V240 H120 V180 H60 V120 H120Z" fill="#fff"/>'),
}
def render(n):
    w, h, s = P[n]; f, png = os.path.join(TMP, n + ".html"), os.path.join(TMP, n + ".png"); W, H_ = max(w, 600), max(h, 600)
    open(f, "w", encoding="utf-8").write(f'<body style="margin:0;overflow:hidden;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="display:block">{DEF}{s}</svg>')
    if os.path.exists(png): os.remove(png)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--force-device-scale-factor=1", "--hide-scrollbars", "--default-background-color=00000000", "--user-data-dir=" + os.path.join(TMP, "edge_" + n), f"--window-size={W},{H_}", "--screenshot=" + png, "file:///" + f.replace("\\", "/").replace("#", "%23")], check=True, capture_output=True, timeout=90)
    for _ in range(80):
        try: Image.open(png).load(); break
        except (OSError, SyntaxError): time.sleep(.4)
    Image.open(png).convert("RGBA").crop((0, 0, w, h)).save(os.path.join(OUT, n + ".png"))
if __name__ == "__main__":
    ks = sys.argv[1].split(",") if len(sys.argv) > 1 else list(P)
    with ThreadPoolExecutor(5) as ex: list(ex.map(render, ks))
    sh = Image.new("RGB", (1750, 1060), (90, 110, 130))
    for i, n in enumerate(P):
        im = Image.open(os.path.join(OUT, n + ".png")); im.thumbnail((330, 330)); sh.paste(im, (i % 5 * 350 + 8, i // 5 * 350 + 8), im)
    sh.save(os.path.join(H, "preview", "props.jpg"), quality=88)
