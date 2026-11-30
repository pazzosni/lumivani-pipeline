# -*- coding: utf-8 -*-
# 1205-01 고양이 미니 드라마 EP.6 「마지막 점검」 (업로드 12/5, 시즌 1 끝) — build_drama.py 설정
# 근거: FTC 「How To Recover Your Hacked Email or Social Media Account」 — 비밀번호 변경(같은 비밀번호 쓴 곳도), 모든 기기 로그아웃, 복구 정보·자동 전달 규칙 확인
EP, EPN = "1205-01", 6
RED, GREEN, YELLOW, TEAL = (232, 52, 52), (46, 190, 100), (255, 214, 0), (64, 205, 190)
BGM_BELOW_DB = 18.0            # 4번 owies-ukulele = 18
LINES = {
    "h0": "Every screen. *One last attack.*",
    "n1": "Time for Lumi's *final check.*",
    "n2": "One. Change the password.",
    "n3": "And anywhere you used *the same one.*",
    "n4": "Two. Sign out of *every device.*",
    "n5": "Anyone still logged in gets *kicked out.*",
    "n6": "Three. Check your *recovery email and phone.*",
    "n7": "And delete any forwarding rule *you didn't set.*",
    "c1": "And the thief? *Gone for good.*",
    "c2": "Send this to someone who *shops online.*",
}
HOOK = dict(len=5.0, lines=[("h0", 3.4)],
            bubbles=[(0.1, 1.4, "Not this time!")],
            sounds=[(0.15, "pop", 0.8), (1.0, "air", 1.0), (2.2, "thump", 1.0)])
CARD = None
S1, S2, S3 = "1/3  NEW PASSWORDS", "2/3  SIGN OUT ALL", "3/3  CHECK SETTINGS"
BEATS = [
    dict(key="n1", shots=[("1205-01_h1", 1.30, 1.40, 0.5, 0.5, 0.0)], tags=[("FINAL CHECK", GREEN, 540, 300, -6, 0.4)]),
    dict(key="n2", step=S1, shots=[("1205-01_s1", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("keyswap", 0.05)),
    dict(key="n3", step=S1, shots=[("1205-01_s1", 1.45, 1.55, 0.40, 0.45, 0.0)]),
    dict(key="n4", step=S2, shots=[("1205-01_s2", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("mappins", 0.05)),
    dict(key="n5", step=S2, shots=[("1205-01_s2", 1.45, 1.55, 0.45, 0.45, 0.0)]),
    dict(key="n6", step=S3, shots=[("1205-01_s3", 1.00, 1.06, 0.50, 0.50, 0.0)], fx=("toggles", 0.1)),
    dict(key="n7", step=S3, shots=[("1205-01_s3", 1.45, 1.55, 0.35, 0.45, 0.0)]),
]
# 시즌 끝: 반전 대신 축하 — 빨강 깜빡임 대신 초록, 세피아 대신 원래 색
CLIFF = dict(img="1205-01_e1", cx=0.5, cy=0.5, bubble="We did it!", bubble_until=0.9, line1="c1", lead1=0.9, line2="c2",
             alert="SAFE!", alert_col=GREEN, tint=(40, 180, 120), sepia=False, end1="SEASON 1 END", end2="THANKS FOR WATCHING")
THUMB = dict(img="1205-01_h1", clip_t=None, z=1.15, cx=0.5, cy=0.5, lines=["THE THIEF IS IN", "EVERY SCREEN"])
