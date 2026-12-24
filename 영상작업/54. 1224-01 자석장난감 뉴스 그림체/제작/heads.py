# -*- coding: utf-8 -*-
"""머리 그림: 파이썬 SVG → 투명 PNG (Edge 로 그림). python heads.py  → heads/{사람}_{층}.png 와 heads/_모음.jpg"""
import os, subprocess, tempfile, sys, time
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "heads"); TMP = os.path.normpath(sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir())
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SK, SH, CH, MO, INK = "#FFDDB8", "#F2B98B", "#FFB8A0", "#9C3A34", "#3A2A22"
def ln(d, c, w): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def P(d, c): return f'<path d="{d}" fill="{c}"/>'
FACE = "M225 400 C225 260 330 180 500 180 C670 180 775 260 775 400 L775 560 C775 740 670 872 500 872 C330 872 225 740 225 560 Z"
EARS = f'<ellipse cx="205" cy="545" rx="62" ry="74" fill="{SK}"/><ellipse cx="795" cy="545" rx="62" ry="74" fill="{SK}"/>' + ln("M190 520 Q222 540 204 578", SH, 12) + ln("M810 520 Q778 540 796 578", SH, 12)
FEAT = f'<ellipse cx="315" cy="655" rx="58" ry="38" fill="{CH}"/><ellipse cx="685" cy="655" rx="58" ry="38" fill="{CH}"/>' + ln("M488 598 Q502 614 516 598", SH, 13)
# 사람: 머리색, 밝은 결, 뒤쪽 머리, 앞머리, 결, 위에 얹는 것(안경)
BR = ln("M330 190 C390 140 470 135 530 165", "{L}", 16) + ln("M610 165 C670 185 715 225 730 275", "{L}", 16)
SPIKE = "M196 470 C175 390 178 330 200 285 L150 270 L215 215 L190 150 L285 155 L290 80 L375 120 L420 40 L490 105 L570 35 L600 115 L690 75 L700 155 L800 140 L780 220 L845 265 L797 290 C822 340 822 400 804 470 "
WHO = {
 "A": dict(c="#5A3A29", l="#7D5642", back="", hair="M200 470 C180 330 215 100 480 100 C510 66 598 66 610 112 C770 130 835 290 800 470 C775 440 765 400 758 352 C680 370 600 350 545 296 C480 365 350 388 262 372 C240 400 225 440 200 470Z", hi=BR),
 "B": dict(c="#23232B", l="#4B4B5A", back="", hair=SPIKE + "C782 440 772 405 764 372 L700 300 L672 372 L600 285 L560 375 L490 285 L440 375 L385 290 L335 378 L290 310 L238 380 C232 410 218 445 196 470Z", hi=ln("M300 215 L345 175", "{L}", 16) + ln("M455 175 L500 150", "{L}", 16) + ln("M650 175 L700 225", "{L}", 16),
     top='<g fill="#ffffff" fill-opacity=".04" stroke="#1B1B22" stroke-width="17"><rect x="283" y="470" width="190" height="140" rx="26"/><rect x="527" y="470" width="190" height="140" rx="26"/></g>' + ln("M473 520 Q500 505 527 520", "#1B1B22", 17) + ln("M283 510 L226 498", "#1B1B22", 15) + ln("M717 510 L774 498", "#1B1B22", 15)),
 "C": dict(c="#3B2A20", l="#5F4636", back="", hair="M214 455 C180 330 225 105 420 95 C520 60 640 78 690 125 C800 180 822 330 788 455 C775 430 768 390 765 345 C745 275 690 235 610 232 C500 262 400 238 330 252 C270 285 242 330 236 372 C232 410 226 435 214 455Z", hi=ln("M330 175 C400 130 480 140 560 150", "{L}", 16) + ln("M620 150 C680 175 720 215 735 265", "{L}", 16)),
 "D": dict(c="#1E1E26", l="#454556", back="", hair="M196 500 C160 300 230 90 500 90 C770 90 840 300 804 500 C785 480 772 440 768 366 L640 370 L628 346 L615 371 L505 374 L492 350 L480 374 L370 371 L358 346 L345 370 L232 366 C228 440 215 480 196 500Z", hi=ln("M300 220 C370 150 480 140 560 150", "{L}", 18) + ln("M650 175 C700 205 735 250 745 300", "{L}", 18)),
 "E": dict(c="#8E3B2A", l="#B8604A", back="M500 85 C210 85 150 300 150 480 C150 620 140 700 120 760 C200 800 290 790 330 760 L670 760 C710 790 800 800 880 760 C860 700 850 620 850 480 C850 300 790 85 500 85Z", ears=False,
     hair="M176 640 C140 330 220 90 500 90 C780 90 860 330 824 640 C790 560 780 470 762 400 C680 390 610 340 580 262 C520 350 380 400 250 392 C232 460 215 560 176 640Z", hi=ln("M290 230 C350 160 440 140 530 150", "{L}", 18) + ln("M660 180 C715 220 750 280 762 340", "{L}", 18)),
 "F": dict(c="#B07A42", l="#D6A468", back="", hair="M196 470 C160 330 190 240 215 215 L175 150 L270 160 L270 85 L360 118 L430 30 L480 100 L560 50 L600 112 L705 92 L700 160 L790 175 L775 235 C825 300 820 400 804 470 C785 440 775 400 768 360 C735 350 700 330 675 292 C660 340 610 365 560 372 C575 345 575 320 566 296 C500 365 380 395 255 372 C238 400 225 440 196 470Z", hi=ln("M320 200 C370 165 410 160 450 165", "{L}", 16) + ln("M600 180 C660 195 705 235 722 280", "{L}", 16)),
}
def eyes(k, c):
    e = lambda x, y=540, rx=27, ry=36: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{INK}"/><circle cx="{x+9}" cy="{y-13}" r="9" fill="#fff"/>'
    B = lambda a, b: ln(a, c, 25) + ln(b, c, 25)
    if k == "calm": return B("M330 448 Q380 424 425 445", "M575 445 Q620 424 670 448") + e(380) + e(620)
    if k == "sad": return B("M318 468 Q370 420 430 412", "M682 468 Q630 420 570 412") + e(380, 548, 27, 34) + e(620, 548, 27, 34) + ln("M340 518 Q380 500 420 512", INK, 11) + ln("M660 518 Q620 500 580 512", INK, 11) + '<path d="M668 588 C640 625 652 650 672 650 C692 650 700 625 668 588Z" fill="#7CC4F5" stroke="#4A9ADB" stroke-width="6"/>'
    if k == "wow": return B("M322 420 Q378 372 432 412", "M568 412 Q622 372 678 420") + "".join(f'<circle cx="{x}" cy="535" r="54" fill="#fff" stroke="{INK}" stroke-width="13"/><circle cx="{x}" cy="535" r="17" fill="{INK}"/>' for x in (378, 622))
    if k == "joy": return B("M325 432 Q380 392 432 428", "M568 428 Q620 392 675 432") + ln("M332 556 Q380 488 428 556", INK, 21) + ln("M572 556 Q620 488 668 556", INK, 21)
    if k == "firm": return B("M322 425 L436 474", "M678 425 L564 474") + e(380, 548, 27, 32) + e(620, 548, 27, 32) + ln("M338 508 L424 528", INK, 13) + ln("M662 508 L576 528", INK, 13)
    if k == "hmm": return B("M325 462 L432 472", "M570 432 Q622 385 676 428") + "".join(f'<path d="M{x-40} 534 A40 34 0 0 0 {x+40} 534Z" fill="#fff"/><path d="M{x-8} 534 A20 22 0 0 0 {x+32} 534Z" fill="{INK}"/>' + ln(f"M{x-46} 532 L{x+46} 532", INK, 14) for x in (380, 620))
    if k == "ser": return B("M326 436 L430 452", "M674 436 L570 452") + e(380) + e(620)
    if k == "blink": return B("M330 452 Q380 432 425 450", "M575 450 Q620 432 670 452") + ln("M338 542 Q380 566 422 542", INK, 17) + ln("M578 542 Q620 566 662 542", INK, 17)
EY = ["calm", "sad", "wow", "joy", "firm", "hmm", "blink", "ser"]
TONG = lambda cx, cy, rx, ry: f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#E8776C"/>'
def D(w, h, y=708): return f'M{500-w} {y} Q500 {y+14} {500+w} {y} C{500+w} {y+h*.75} {500+w*.55} {y+h} 500 {y+h} C{500-w*.55} {y+h} {500-w} {y+h*.75} {500-w} {y}Z'
def op(d, t): return f'<clipPath id="c{abs(hash(d))}"><path d="{d}"/></clipPath>' + P(d, MO) + f'<g clip-path="url(#c{abs(hash(d))})">{t}</g>'
MOUTH = {   # p=밝은 표정, n=슬픔·단호·놀람
 "p0": ln("M445 722 Q500 752 555 722", INK, 18), "p1": op(D(40, 48), TONG(500, 770, 26, 20)), "p2": op(D(62, 92), TONG(500, 806, 40, 30)),
 "p3": op(D(86, 128, 700), '<rect x="425" y="690" width="150" height="32" rx="8" fill="#fff"/>' + TONG(500, 830, 56, 40)),
 "n0": ln("M448 745 Q500 722 552 745", INK, 18), "n1": f'<ellipse cx="500" cy="742" rx="34" ry="24" fill="{MO}"/>', "n2": f'<ellipse cx="500" cy="750" rx="42" ry="50" fill="{MO}"/>' + TONG(500, 783, 24, 14), "n3": f'<ellipse cx="500" cy="758" rx="60" ry="76" fill="{MO}"/>' + TONG(500, 812, 36, 20)}
def back(p):   # 뒤통수: 목 → 귀 → 머리 + 세로 결
    lx = [300, 365, 430, 500, 570, 635, 700]; n = p.get("name")
    neck = f'<path d="M405 720 L595 720 L612 930 Q500 960 388 930Z" fill="{SK}"/>' + ln("M430 850 Q500 878 570 850", SH, 10)
    if n in "BF": sil = SPIKE + "C800 600 740 690 700 735 L660 800 L610 745 L560 815 L500 750 L440 815 L390 745 L340 800 L300 735 C250 690 200 600 196 470Z"
    elif n == "E": sil = p["back"].replace("330 760 L670 760", "330 780 Q500 830 670 780")
    else: sil = "M196 470 C175 300 230 92 500 92 C770 92 825 300 804 470 C800 610 740 720 660 775 Q500 815 340 775 C260 720 200 610 196 470Z"
    g = "".join(ln(f"M{500+(x-500)*.55:.0f} {185+abs(x-500)*.35:.0f} Q{500+(x-500)*1.25:.0f} 430 {x} {690-abs(x-500)*.25:.0f}", p["l"], 11) for x in lx)
    return neck + ("" if n == "E" else EARS) + P(sil, p["c"]) + g
def tiles(n):
    p = WHO[n]; p["name"] = n; o = {}
    base = (P(p["back"], p["c"]) if p["back"] else "") + (EARS if p.get("ears", True) else "") + P(FACE, SK) + FEAT + P(p["hair"], p["c"]) + p["hi"].replace("{L}", p["l"])
    o["base"] = base; o["top"] = p.get("top", ""); o["back"] = back(p)
    bc = {"A": "#40261D", "B": "#1B1B22", "C": "#2C1E16", "D": "#17171E", "E": "#6B2A1D", "F": "#8A5A2B"}[n]
    for k in EY: o[k] = eyes(k, bc)
    return o
def render(name, t):
    ks = list(t); c = 5; r = -(-len(ks) // c); s = "".join(f'<g transform="translate({i%c*1000} {i//c*1000})">{t[k]}</g>' for i, k in enumerate(ks))
    h, png = os.path.join(TMP, name + ".html"), os.path.join(TMP, name + ".png")
    open(h, "w", encoding="utf-8").write(f'<body style="margin:0;overflow:hidden;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="{c*1000}" height="{r*1000}">{s}</svg>')
    if os.path.exists(png): os.remove(png)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--force-device-scale-factor=1", "--hide-scrollbars", "--default-background-color=00000000", "--user-data-dir=" + os.path.join(TMP, "edge_" + name), f"--window-size={c*1000},{r*1000}", "--screenshot=" + png, "file:///" + h.replace("\\", "/")], check=True, capture_output=True, timeout=90)
    for _ in range(80):                                              # Edge 는 뒤에서 마저 저장하므로 기다림
        time.sleep(.5)
        try: Image.open(png).load(); break
        except (OSError, SyntaxError): pass
    im = Image.open(png).convert("RGBA"); assert im.size == (c * 1000, r * 1000), im.size
    for i, k in enumerate(ks): im.crop((i % c * 1000, i // c * 1000, i % c * 1000 + 1000, i // c * 1000 + 1000)).save(os.path.join(OUT, f"{name}_{k}.png"))
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a: render(*a), [(n, tiles(n)) for n in WHO] + [("M", MOUTH)]))
    L = lambda n, k: Image.open(os.path.join(OUT, f"{n}_{k}.png")); sh = Image.new("RGB", (9 * 300, 6 * 300), (110, 140, 160))
    for r, n in enumerate(WHO):
        for c, k in enumerate(EY + ["back"]):
            if k == "back": im = L(n, "back")
            else:
                im = L(n, "base"); im.alpha_composite(L(n, k)); im.alpha_composite(L("M", ("n" if k in ("sad", "wow", "firm", "ser") else "p") + str((r + c) % 4))); im.alpha_composite(L(n, "top"))
            im = im.resize((300, 300), Image.LANCZOS); sh.paste(im, (c * 300, r * 300), im)
    sh.save(os.path.join(OUT, "_모음.jpg"), quality=90)
