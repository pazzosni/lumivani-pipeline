# -*- coding: utf-8 -*-
# 1203-01 고양이 미니 드라마 EP.4 「목도리 90% 할인」 (업로드 12/3) — build_drama.py 설정
# 근거: FTC 소비자 경보 「How to avoid an online shopping scam this holiday season」(2025-11-25), 「Are ads on social media vetted or checked for scams?」(2026-08)
EP, EPN = "1203-01", 4
RED, GREEN, YELLOW = (232, 52, 52), (46, 190, 100), (255, 214, 0)
BGM_BELOW_DB = 12.0            # 2번 a-very-happy-christmas(기본 12)
LINES = {
    "h0": "The scarves were *never real.*",
    "n1": "A fake shop, dressed like *a real brand.*",
    "n2": "One. Search the shop's name and web address.",
    "n3": "Add *'review'* or *'scam'* and read what others say.",
    "n4": "Two. A big brand at a tiny price? *Be suspicious.*",
    "n5": "Ads in your feed *aren't always checked.*",
    "n6": "Three. Pay with a *credit card.*",
    "n7": "If nothing comes, you can *dispute the charge.*",
    "c1": "Then the shop sent a message...",
    "c2": "*Pay with gift cards?*",
}
HOOK = dict(len=5.0, lines=[("h0", 3.4)],
            bubbles=[(0.1, 1.4, "A scarf like mine? 90% off!")],
            sounds=[(0.15, "pop", 0.8), (0.9, "air", 1.0), (2.6, "yank", 1.0)])
CARD = None
S1, S2, S3 = "1/3  CHECK THE SHOP", "2/3  TOO CHEAP?", "3/3  CREDIT CARD"
BEATS = [
    dict(key="n1", shots=[("1203-01_h1", 1.45, 1.55, 0.45, 0.5, 0.0)], tags=[("FAKE SHOP", RED, 540, 300, -6, 0.4)]),
    dict(key="n2", step=S1, shots=[("1203-01_s1", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("seller", 0.1)),
    dict(key="n3", step=S1, shots=[("1203-01_s1", 1.45, 1.55, 0.40, 0.45, 0.0)]),
    dict(key="n4", step=S2, shots=[("1203-01_s2", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("toocheap", 0.1)),
    dict(key="n5", step=S2, shots=[("1203-01_s2", 1.45, 1.55, 0.40, 0.50, 0.0)]),
    dict(key="n6", step=S3, shots=[("1203-01_s3", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("shield", 0.1)),
    dict(key="n7", step=S3, shots=[("1203-01_s3", 1.45, 1.55, 0.35, 0.48, 0.0)]),
]
CLIFF = dict(img="1203-01_c1", cx=0.55, cy=0.47, bubble="Card declined?", bubble_until=1.0, line1="c1", lead1=1.0, line2="c2",
             alert="GIFT CARDS ONLY", alert_col=RED, end1="TO BE CONTINUED...", end2="EP.5 TOMORROW")
THUMB = dict(img="1203-01_h1", clip_t=None, z=1.2, cx=0.5, cy=0.5, lines=["90% OFF SCARF?", "IT WAS A TRAP"])
