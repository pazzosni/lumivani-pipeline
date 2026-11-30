# -*- coding: utf-8 -*-
# 1130-01 고양이 미니 드라마 EP.2 「코드를 읽어 주세요」 (업로드 11/30 사이버먼데이) — build_drama.py 설정
# 근거: FTC 「What's a verification code and why would someone ask me for it?」(2024-03-07) / 「How To Recover Your Hacked Email or Social Media Account」
EP, EPN = "1130-01", 2
RED, GREEN = (232, 52, 52), (46, 190, 100)
BGM_BELOW_DB = 12.0            # 5번 summers-here(기본 12)
LINES = {
    "h0": "Wait, Lumi. *Don't!*",
    "n1": "That code is the key to *his account.*",
    "n2": "One. Anyone who asks for your code *is a scammer.*",
    "n3": "Two. Don't call their number or tap their link.",
    "n4": "Open the store's app *yourself.*",
    "n5": "Three. Got a code you didn't ask for?",
    "n6": "Someone may have your password. *Change it.*",
    "n7": "Then *sign out* of every device.",
    "c1": "Then a post he couldn't scroll past...",
    "c2": "Who is *really* asking?",
}
HOOK = dict(len=5.0, lines=[("h0", 3.4)],
            bubbles=[(0.1, 1.4, "Store security? Sure, here's my code!")],
            sounds=[(0.15, "pop", 0.8), (1.0, "air", 1.0), (3.9, "yank", 1.0)])
CARD = None
S1, S2, S3 = "1/3  NEVER SHARE CODES", "2/3  USE THE APP", "3/3  CHANGE PASSWORD"
BEATS = [   # shots: (그림, z0, z1, cx, cy, 시작비율)
    dict(key="n1", shots=[("1130-01_h1", 1.55, 1.65, 0.47, 0.52, 0.0)], tags=[("CODE = KEY", RED, 540, 300, -6, 0.5)]),
    dict(key="n2", step=S1, shots=[("1130-01_s1", 1.00, 1.06, 0.50, 0.50, 0.0), ("1130-01_s1", 1.45, 1.55, 0.45, 0.45, 0.55)], fx=("codes", 0.15)),
    dict(key="n3", step=S2, shots=[("1130-01_s2", 1.00, 1.06, 0.55, 0.50, 0.0)], fx=("nolink", 0.05)),
    dict(key="n4", step=S2, shots=[("1130-01_s2", 1.45, 1.55, 0.45, 0.42, 0.0)]),
    dict(key="n5", step=S3, shots=[("1130-01_s3", 1.00, 1.06, 0.50, 0.50, 0.0)]),
    dict(key="n6", step=S3, shots=[("1130-01_s3", 1.55, 1.65, 0.28, 0.45, 0.0)]),
    dict(key="n7", step=S3, shots=[("1130-01_s3", 1.10, 1.16, 0.45, 0.50, 0.0)], fx=("signout", 0.0)),
]
CLIFF = dict(img="1130-01_c1", cx=0.55, cy=0.47, bubble="Aww...", bubble_until=0.9, line1="c1", lead1=0.9, line2="c2",
             alert="DONATE NOW!", alert_col=RED, end1="TO BE CONTINUED...", end2="EP.3 TOMORROW")

THUMB = dict(img="1130-01_h1", clip_t=None, z=1.25, cx=0.45, cy=0.50, lines=["THEY ASKED", "FOR MY CODE"])
