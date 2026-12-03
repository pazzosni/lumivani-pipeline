# -*- coding: utf-8 -*-
# 1204-01 고양이 미니 드라마 EP.5 「기프트카드로 내세요」 (업로드 12/4) — build_drama.py 설정
# 근거: FTC 「Gift Card Scams」 / 「Avoiding and Reporting Gift Card Scams」 — 기프트카드로 내라는 사람은 사기꾼, 카드 회사에 즉시 연락, 카드·영수증 보관
EP, EPN = "1204-01", 5
RED, GREEN, YELLOW = (232, 52, 52), (46, 190, 100), (255, 214, 0)
BGM_BELOW_DB = 12.0            # 3번 driving-ambition(기본 12)
LINES = {
    "h0": "Every card, *gone.* Just like that.",
    "n1": "Real stores *never* ask you to pay this way.",
    "n2": "One. Gift cards are for gifts, *not payments.*",
    "n3": "Anyone who demands them *is a scammer.*",
    "n4": "Two. 'Stay on the line'? *Hang up.*",
    "n5": "Then talk to *someone you trust.*",
    "n6": "Three. Already paid? Call the card company *now.*",
    "n7": "Keep the card and the receipt, and *report it.*",
    "c1": "But the thief left a trail...",
    "c2": "Right to *Lumi's door.*",
}
HOOK = dict(len=6.0, lines=[("h0", 4.5)],
            bubbles=[(0.1, 1.4, "Pay with gift cards? Okay..."), (4.6, 5.9, "Where did they go?!")],
            sounds=[(0.9, "air", 0.6), (2.2, "yank", 0.9), (3.6, "air", 1.0), (4.5, "thump", 0.6)])   # 12/4 꽁트형 훅(카드 후루룩 → 털 부스스), 클립 6.02초
HOOK_XF = 0.35   # 훅 클립 → h2(같은 장면 정지) 겹침 전환을 짧게 — 이중으로 보이는 시간 줄임(12/4)
CARD = None
S1, S2, S3 = "1/3  GIFT CARD = SCAM", "2/3  HANG UP", "3/3  CALL & REPORT"
BEATS = [
    dict(key="n1", shots=[("1204-01_h2", 1.00, 1.07, 0.40, 0.45, 0.0)], tags=[("SCAM!", RED, 540, 300, -6, 0.4)]),   # h2 = 훅 클립 마지막 프레임(빈 발·털 부스스) — 카드가 다시 보이지 않게(12/4)
    dict(key="n2", step=S1, shots=[("1204-01_s1", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("giftflip", 0.1)),
    dict(key="n3", step=S1, shots=[("1204-01_s1", 1.45, 1.55, 0.45, 0.45, 0.0)]),
    dict(key="n4", step=S2, shots=[("1204-01_s2", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("hangup", 0.05)),
    dict(key="n5", step=S2, shots=[("1204-01_s2", 1.45, 1.55, 0.45, 0.45, 0.0)]),
    dict(key="n6", step=S3, shots=[("1204-01_s3", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("report", 0.1)),
    dict(key="n7", step=S3, shots=[("1204-01_s3", 1.45, 1.55, 0.40, 0.50, 0.0)]),
]
CLIFF = dict(img="1204-01_c1", cx=0.6, cy=0.5, bubble="Huh?", bubble_until=0.9, line1="c1", lead1=0.9, line2="c2",
             alert="WHO IS IT?", alert_col=RED, end1="TO BE CONTINUED...", end2="FINALE TOMORROW")
THUMB = dict(img="1204-01_h1", clip_t=None, z=1.2, cx=0.5, cy=0.5, lines=["PAY WITH", "GIFT CARDS?"])
