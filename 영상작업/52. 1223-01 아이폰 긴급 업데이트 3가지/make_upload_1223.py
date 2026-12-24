# -*- coding: utf-8 -*-
"""1223-01 업로드정보 txt (플랫폼마다 본문 통째로 — 2026-11-13 사용자 규칙). 「Today's News. 3 Smart Tips.」"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
e = dict(code="1223-01", date="2026-12-23(수)",
  title="Hackers Could Break Into Your iPhone! 😱 Do These 3 Things #shorts",
  hook="Hackers could break into your iPhone. Update it today. On Dec 21, 2026, Apple released iOS 27.3.1 (iPhone 11 and later) and patched a flaw it says may have been used in an extremely sophisticated attack against specific targeted individuals. It was not a mass attack, and this does not mean your iPhone has been hacked. But until you update, that hole can stay open. CISA added the flaw to its list of known exploited vulnerabilities on Dec 22 and told U.S. federal agencies to fix it by Dec 25. Here are 3 things to do.",
  tips=[("Update to iOS 27.3.1 today", "Go to Settings > General > Software Update and install it."),
        ("Turn on Automatic Updates", "Settings > General > Software Update > Automatic Updates. That way you don't miss the next fix."),
        ("A pop-up says you're hacked? Nope.", "Close it. Don't tap it and don't call the number. Update only in Settings.")],
  short=["Install iOS 27.3.1 today: Settings > General > Software Update", "Turn on Automatic Updates so you don't miss the next fix", "A pop-up says you're hacked? Close it. Update only in Settings"],
  src="Apple security update, Dec 21, 2026: https://support.apple.com/en-us/150281\nHow to update your iPhone: https://support.apple.com/118575\nFake security pop-ups: https://support.apple.com/102568\nCISA Known Exploited Vulnerabilities (added Dec 22), as reported by itWire",
  src_s="Apple security update (Dec 21) support.apple.com/en-us/150281 · CISA (Dec 22)",
  tags="#iPhone #iOS #securityalert #techtips #staysafe",
  pin="Did your iPhone update yet? 📱 Yes or no 👇")
TARGET = "Reports point to attacks on specific individuals, not a mass attack."
EMO = ["1️⃣", "2️⃣", "3️⃣"]
def block(name, body, note=""):
    s = ["════════════════════════", f"■ {name}", "════════════════════════"]
    return s + body + ([note] if note else []) + [""]
tips_long = []
for i, (h, b) in enumerate(e["tips"], 1): tips_long += [f"{i}. {h}", b, ""]
SAVE = "Save this, and share it with your family now."
yt = ["Today's News. 3 Smart Tips.", "", e["hook"], ""] + tips_long + ["Mom's old update could leave her phone open, too. " + SAVE, "",
      "Sources:", *e["src"].split("\n"), "", "This is an animated skit, not a real incident. Not affiliated with or endorsed by Apple or CISA.",
      "Lumi (the cat) and Bani (the rabbit) are LUMIVANI characters. This video was created with AI (video: Wan 2.2, images: Qwen Image Edit, AI voice).", "", e["tags"] + " #Shorts"]
ig = ["🚨 Hackers could break into your iPhone! Update it today.", "Apple just patched a flaw it says may have been used in real attacks. " + TARGET, ""] + \
     [f"{EMO[i]} {t}" for i, t in enumerate(e["short"])] + ["", "Mom's old update could leave her phone open, too. " + SAVE + " 📩", "", f"Sources: {e['src_s']}", "Animated skit, not a real incident. Not affiliated with Apple or CISA. Made with AI (Wan 2.2, Qwen Image Edit, AI voice).", "", e["tags"]]
fb = ig[:-1] + [e["tags"] + " #facebookreels"]
tt = ["🚨 Hackers could break into your iPhone! Do these 3 things"] + [f"{i + 1}. {t}" for i, t in enumerate(e["short"])] + \
     [TARGET, SAVE, f"Sources: {e['src_s']}. Animated skit, made with AI.", e["tags"] + " #fyp"]
L = [f"{e['code']} 「아이폰 긴급 보안 업데이트, 지금 할 3가지」 업로드 정보",
     f"파일: final\\{e['code']}_final_v2.mp4 / 썸네일: {e['code']}_thumb.jpg / 업로드일 {e['date']}",
     "포맷: Today's News. 3 Smart Tips. (오너 12/6 회의 결과) · 뉴스 꽁트 영상판 · 썸네일 상단 SECURITY ALERT (해킹·보안)",
     "쓰는 법: 플랫폼마다 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사해 붙여넣으면 됩니다.", ""]
L += block("유튜브 쇼츠", ["[제목]", "▼ 여기부터 복사", e["title"], "▲ 여기까지 복사", "", "[설명]", "▼ 여기부터 복사"] + yt + ["▲ 여기까지 복사", "",
           "[고정 댓글] — 올린 뒤 채널 계정으로 댓글을 달고 '고정'", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서 {e['code']}_thumb.jpg 올리기")
L += block("인스타그램 릴스", ["▼ 여기부터 복사"] + ig + ["▲ 여기까지 복사", "", "[고정 댓글]", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 커버 수정 → {e['code']}_thumb.jpg / 'AI 라벨' 켬 / 격자 미리보기에서 글자 잘림 확인 (인스타는 PC나 폰 앱에서 — 내장 브라우저로는 들어가지 않음)")
L += block("페이스북 릴스", ["▼ 여기부터 복사"] + fb + ["▲ 여기까지 복사"], f"설정: LUMIVANI 페이지로 게시 / 썸네일(커버) → {e['code']}_thumb.jpg / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬")
L += block("틱톡 (@lumivani.global)", ["▼ 여기부터 복사"] + tt + ["▲ 여기까지 복사"], f"설정: 공개 범위 '모두' / 자동 콘텐츠 검사 켬 / 'AI 생성 콘텐츠' 켬 / 앱에서 음악 얹지 않음 / 커버 업로드 → {e['code']}_thumb.jpg (3:4로 잘리니 글자가 다 들어가게 맞추기)")
L += block("공통", ["- 오늘 이 편은 유튜브·페이스북·틱톡 3곳 / 인스타그램은 밀린 편 순서대로 (이 편 인스타는 순서가 되면)",
                   "- 그림·영상·목소리 모두 AI로 만들었으므로, 각 플랫폼의 AI 표시(라벨) 설정은 반드시 켜기",
                   "- 업로드 뒤 주소를 Claude에 전달 → 제작관리표·12월 계획표 갱신 + 카페 보고글(작성자 코멘트 포함)",
                   "- 새 포맷 비교: 업로드 24시간·7일 조회수 / 평균 시청 시간·끝까지 본 비율 / 공유 / 팔로우 증가를 같은 시각에 기록"])
os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
p = os.path.join(HERE, "final", f"{e['code']}_업로드정보.txt")
with open(p, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(L))
print("OK", p)
