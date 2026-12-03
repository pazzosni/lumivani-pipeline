# -*- coding: utf-8 -*-
"""미니 드라마 EP.3~EP.6 업로드정보 txt 만들기 (플랫폼마다 본문 통째로 — 2026-11-13 사용자 규칙)"""
import os
UP = os.path.dirname(os.path.abspath(__file__))
EPS = [
 dict(code="1201-01", folder="34. 1201-01 미니드라마 EP3 가짜기부", ep=3, date="2026-12-01(화, 미국 기빙 튜즈데이)",
  title="I Donated to a Fake Charity on Giving Tuesday... (EP.3) #Shorts", hook="A sad kitten post. A donation box. And the coins went... where?",
  tips=[("Search the charity's name plus \"scam\" or \"review\"", "Check what charity rating groups like BBB Wise Giving Alliance or CharityWatch say."),
        ("Check the exact name and link", "Scammers pick names that look like real charities."),
        ("Give by credit card or check", "If they only take gift cards, wire transfers, payment apps or crypto, it's likely a scam.")],
  short=["Search the name + \"scam\" or \"review\" before you give", "Check the exact name — fakes copy real charities", "Give by credit card or check — gift cards or wire only = scam"],
  src="FTC Consumer Alert (\"Donate to charities (not scammers) on Giving Tuesday\")", src_s="FTC", next="EP.4 coming soon", tags="#givingtuesday #charityscam #scamalert #donate", pin="Where do YOU check a charity before giving? 👀 EP.4 coming soon."),
 dict(code="1203-01", folder="36. 1203-01 미니드라마 EP4 가짜쇼핑몰", ep=4, date="2026-12-03(목)",
  title="90% Off Scarf? It Was a Fake Shop... (EP.4) #Shorts", hook="A bright red scarf, 90% off, right out of the screen. The shop looked real.",
  tips=[("Search the shop's name and web address", "Add \"review,\" \"complaint\" or \"scam\" and read what others say."),
        ("A big brand at a tiny price? Be suspicious", "Ads in your feed aren't always checked by the platform."),
        ("Pay with a credit card", "If the item never comes or isn't what you ordered, you can dispute the charge.")],
  short=["Search the shop name + web address + \"review\" or \"scam\"", "Huge brand discounts in ads = red flag", "Pay with a credit card so you can dispute the charge"],
  src="FTC Consumer Alerts (\"How to avoid an online shopping scam this holiday season\", \"Are ads on social media vetted or checked for scams?\")", src_s="FTC", next="EP.5 tomorrow", tags="#onlineshopping #fakeshop #scamalert #cyberweek", pin="Ever seen a deal that was too good to be true? 👀 EP.5 tomorrow."),
 dict(code="1204-01", folder="37. 1204-01 미니드라마 EP5 기프트카드", ep=5, date="2026-12-04(금)",
  title="\"Pay With Gift Cards\" — It's Always a Scam (EP.5) #Shorts", hook="\"Pay with gift cards,\" said the caller. One card went in... then the phone slurped up every last one.",
  tips=[("Gift cards are for gifts, not payments", "Anyone who demands payment by gift card is a scammer."),
        ("\"Stay on the line\"? Hang up", "Scammers keep you on the phone so you can't ask anyone. Hang up and talk to someone you trust."),
        ("Already paid? Call the card company right away", "Keep the gift card and the receipt, and report it at ReportFraud.ftc.gov.")],
  short=["Gift cards are for gifts, not payments — anyone demanding them is a scammer", "\"Stay on the line\"? Hang up and ask someone you trust", "Already paid? Call the card company now, keep the card + receipt, report it"],
  src="FTC Consumer Advice (\"Avoiding and Reporting Gift Card Scams\")", src_s="FTC", next="The finale is tomorrow", tags="#giftcardscam #scamalert #holidayscams #onlineshopping", pin="Who do you think the thief is? 👀 Finale tomorrow."),
 dict(code="1205-01", folder="38. 1205-01 미니드라마 EP6 계정점검", ep=6, date="2026-12-05(토, 시즌 1 끝)",
  title="How Lumi Kicked Out the Account Thief for Good (Season Finale) #Shorts", hook="The thief showed up on every screen. Time for Lumi's final check.",
  tips=[("Change your password", "Also change it anywhere you used the same password."),
        ("Sign out of every device", "Anyone still logged in gets kicked out."),
        ("Check your account settings", "Make sure the recovery email and phone are yours, and delete forwarding rules you didn't set.")],
  short=["Change your password — and anywhere you reused it", "Sign out of every device", "Check recovery email/phone and forwarding rules"],
  src="FTC Consumer Advice (\"How To Recover Your Hacked Email or Social Media Account\")", src_s="FTC", next="Thanks for watching Season 1", tags="#accountsecurity #cybersafety #scamalert #onlineshopping", pin="Which episode helped you most? EP.1–6 👇"),
]
EMO = ["1️⃣", "2️⃣", "3️⃣"]
def block(name, body, note=""):
    s = ["════════════════════════", f"■ {name}", "════════════════════════"]
    return s + body + ([note] if note else []) + [""]
def make(e):
    tips_long = []
    for i, (h, b) in enumerate(e["tips"], 1): tips_long += [f"{i}. {h}", b, ""]
    yt_desc = [e["hook"], ""] + tips_long + [f"{e['next']}. Send this to someone who shops online.", "",
              f"Sources: {e['src']}", "Phone and laptop screens in this video are illustrations, not real screenshots. Names of shops and charities are made up. Not affiliated with any store or charity.",
              "Lumi (the cat) and Bani (the bunny) are LUMIVANI's characters.", "This video was created with AI (images: Nano Banana in Google Flow, video: Seedance, AI voice).", "", e["tags"] + " #Shorts"]
    ig = [f"EP.{e['ep']} — {e['title'].split(' (EP')[0].split(' (Season')[0]}", ""] + [f"{EMO[i]} {t}" for i, t in enumerate(e["short"])] + ["", f"{e['next']} 👀", "Send this to someone who shops online 📩", "", f"Sources: {e['src_s']}", "Made with AI (Nano Banana in Google Flow, Seedance, AI voice).", "", e["tags"] + " #cybersafety"]
    fb = ig[:-3] + ["Made with AI.", "", e["tags"] + " #facebookreels"]
    tt = [f"EP.{e['ep']} - {e['title'].split(' (EP')[0].split(' (Season')[0]}"] + [f"{i + 1}. {t}" for i, t in enumerate(e["short"])] + [f"{e['next']}. Send this to someone who shops online.", f"Sources: {e['src_s']}. Made with AI.", e["tags"] + " #fyp"]
    L = [f"{e['code']} 「고양이 미니 드라마 EP.{e['ep']}」 업로드 정보",
         f"파일: final\\{e['code']}_final.mp4 / 썸네일: final\\{e['code']}_thumb.jpg / 업로드일 {e['date']}",
         "컨셉: 고양이 미니 드라마 시즌 1 — 새 편집 방식(띠 없는 전체 화면·가운데 큰 자막)",
         "쓰는 법: 플랫폼마다 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사해 붙여넣으면 됩니다.", ""]
    L += block("유튜브 쇼츠", ["[제목]", "▼ 여기부터 복사", e["title"], "▲ 여기까지 복사", "", "[설명]", "▼ 여기부터 복사"] + yt_desc + ["▲ 여기까지 복사", "",
               "[고정 댓글] — 올린 뒤 채널 계정으로 댓글을 달고 '고정'", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
               f"설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서 {e['code']}_thumb.jpg 올리기")
    L += block("인스타그램 릴스", ["▼ 여기부터 복사"] + ig + ["▲ 여기까지 복사", "", "[고정 댓글]", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
               f"설정: 커버 수정 → {e['code']}_thumb.jpg / 'AI 라벨' 켬 / 격자 미리보기에서 글자 잘림 확인")
    L += block("페이스북 릴스", ["▼ 여기부터 복사"] + fb + ["▲ 여기까지 복사"], f"설정: LUMIVANI 페이지로 게시 / 썸네일(커버) → {e['code']}_thumb.jpg / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬")
    L += block("틱톡 (@lumivani.global)", ["▼ 여기부터 복사"] + tt + ["▲ 여기까지 복사"], f"설정: 공개 범위 '모두' / 자동 콘텐츠 검사 켬 / 'AI 생성 콘텐츠' 켬 / 앱에서 음악 얹지 않음 / 커버 수정 → 커버 업로드 → {e['code']}_thumb.jpg (3:4로 잘리니 글자가 다 들어가게 맞추기)")
    L += block("공통", [f"- 4개 플랫폼 같은 날 업로드, 썸네일: 4개 플랫폼 모두 {e['code']}_thumb.jpg", "- 업로드 뒤 주소를 Claude에 전달 → 제작관리표 + 카페 보고글(작성자 코멘트 포함)",
                       "- 시리즈 비교: 앞 편과 나란히 48시간 조회수 / 본 비율 / 공유 / 팔로우 증가 확인"])
    p = os.path.join(UP, e["folder"], "final", f"{e['code']}_업로드정보.txt")
    with open(p, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(L))
    print("OK", p)
for e in EPS: make(e)
