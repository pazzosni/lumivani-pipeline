# -*- coding: utf-8 -*-
"""직접 그린 게임 아이콘 2개 (실제 로고를 보거나 따라 그리지 않음): SVG → 투명 PNG.  python icons.py 임시폴더 → icons/{ark,maple}.png"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import heads
from heads import P, ln
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "icons"); os.makedirs(OUT, exist_ok=True); heads.OUT = OUT
def ark():
    sh = "M500 250 C600 315 700 330 790 325 C800 560 720 760 500 890 C280 760 200 560 210 325 C300 330 400 315 500 250Z"
    sword = '<g transform="rotate(38 500 520)">' + P("M455 700 L455 130 L500 50 L545 130 L545 700Z", "#DDF3FF") + P("M500 50 L545 130 L545 700 L500 700Z", "#9FD4F7") + ln("M500 170 L500 660", "#FFFFFF", 12) + \
        '<rect x="345" y="690" width="310" height="62" rx="31" fill="#2C4FA8"/><circle cx="500" cy="721" r="24" fill="#8CEBFF"/><rect x="466" y="750" width="68" height="140" rx="22" fill="#24345F"/>' + ln("M470 790 L530 806 M470 832 L530 848", "#5B78C4", 13) + '<circle cx="500" cy="910" r="42" fill="#2C4FA8"/></g>'
    inner = '<g transform="translate(500 545) scale(.8) translate(-500 -545)">' + P(sh, "#3E8BEA") + P("M500 250 C600 315 700 330 790 325 C800 560 720 760 500 890Z", "#2F70D0") + '</g>'
    star = P("M500 400 L535 505 L640 540 L535 575 L500 690 L465 575 L360 540 L465 505Z", "#C9F5FF")
    return sword + '<g transform="translate(500 570) scale(.84) translate(-500 -570)">' + P(sh, "#24428F") + inner + star + ln("M285 400 C290 500 310 580 350 650", "#8CC4FF", 20) + "</g>"
def maple():
    R = [(500, 90), (560, 235), (655, 185), (640, 370), (770, 285), (790, 370), (915, 385), (835, 500), (880, 565), (690, 680), (705, 760), (500, 735)]
    pts = R + [(1000 - x, y) for x, y in R[-2:0:-1]]
    leaf = "M" + " L".join(f"{x} {y}" for x, y in pts) + "Z"
    e = lambda x: f'<ellipse cx="{x}" cy="520" rx="25" ry="33" fill="{heads.INK}"/><circle cx="{x+8}" cy="508" r="9" fill="#fff"/>'
    return ln("M500 700 C500 800 520 870 575 925", "#B4571B", 44) + f'<path d="{leaf}" fill="#FF9A2E" stroke="#FF9A2E" stroke-width="46" stroke-linejoin="round"/>' + \
        ln("M500 690 L500 200 M500 640 L770 400 M500 640 L230 400", "#F07C16", 17) + ln("M250 330 L300 360", "#FFD08A", 20) + \
        e(412) + e(588) + '<ellipse cx="340" cy="585" rx="42" ry="26" fill="#FF6F4A"/><ellipse cx="660" cy="585" rx="42" ry="26" fill="#FF6F4A"/>' + heads.op(heads.D(38, 50, 575), heads.TONG(500, 638, 24, 16))
if __name__ == "__main__":
    heads.TMP = os.path.normpath(sys.argv[1]); heads.render("icon", {"ark": ark(), "maple": maple()})
    for k in ("ark", "maple"): os.replace(os.path.join(OUT, f"icon_{k}.png"), os.path.join(OUT, k + ".png"))
