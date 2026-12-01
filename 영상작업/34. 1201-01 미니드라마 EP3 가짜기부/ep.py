# -*- coding: utf-8 -*-
# 1201-01 고양이 미니 드라마 EP.3 「보호소 고양이를 도와주세요」 (업로드 12/1 기빙 튜즈데이) — build_drama.py 설정
# 근거: FTC 소비자 경보 「Donate to charities (not scammers) on Giving Tuesday」(2025-11-25)
EP, EPN = "1201-01", 3
RED, GREEN, YELLOW = (232, 52, 52), (46, 190, 100), (255, 214, 0)
BGM_BELOW_DB = 12.0            # 1번 bridge-n(기본 12)
LINES = {
    "h0": "Wait... where did the coins *go?*",
    "n1": "A fake charity. *Not a shelter.*",
    "n2": "One. Search the name plus *'scam' or 'review.'*",
    "n3": "And check a charity rating site.",
    "n4": "Two. Check the *exact name* and link.",
    "n5": "Fakes copy *real charity names.*",
    "n6": "Three. Give by *credit card or check.*",
    "n7": "Gift cards or wire only? *That's a scam.*",
    "c1": "Then, a deal made just for him...",
    "c2": "*Ninety percent off?* Really?",
}
HOOK = dict(len=5.0, lines=[("h0", 3.3)],
            bubbles=[(0.1, 1.4, "For the shelter cats!")],
            sounds=[(0.15, "pop", 0.8), (1.2, "thump", 1.0), (1.6, "air", 1.0)])
CARD = None
S1, S2, S3 = "1/3  LOOK IT UP", "2/3  CHECK THE NAME", "3/3  PAY SAFELY"
BEATS = [
    dict(key="n1", shots=[("1201-01_h1", 1.40, 1.50, 0.45, 0.55, 0.0)], tags=[("FAKE!", RED, 540, 300, -6, 0.4)]),
    dict(key="n2", step=S1, shots=[("1201-01_s1", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("search", 0.1)),
    dict(key="n3", step=S1, shots=[("1201-01_s1", 1.45, 1.55, 0.40, 0.45, 0.0)]),
    dict(key="n4", step=S2, shots=[("1201-01_s2", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("lookalike", 0.1)),
    dict(key="n5", step=S2, shots=[("1201-01_s2", 1.50, 1.60, 0.42, 0.45, 0.0)]),
    dict(key="n6", step=S3, shots=[("1201-01_s3", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("payment", 0.1)),
    dict(key="n7", step=S3, shots=[("1201-01_s3", 1.45, 1.55, 0.60, 0.52, 0.0)]),
]
CLIFF = dict(img="1201-01_c1", cx=0.55, cy=0.47, bubble="A scarf just like mine!", bubble_until=1.0, line1="c1", lead1=1.0, line2="c2",
             alert="90% OFF!", alert_col=RED, end1="TO BE CONTINUED...", end2="EP.4 COMING SOON")
THUMB = dict(img="1201-01_h1", clip_t=None, z=1.25, cx=0.5, cy=0.5, lines=["I DONATED TO", "A FAKE CHARITY"])
