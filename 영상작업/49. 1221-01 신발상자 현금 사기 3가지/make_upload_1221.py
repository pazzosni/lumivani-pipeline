# -*- coding: utf-8 -*-
"""1221-01 업로드정보 txt (플랫폼마다 본문 통째로 — 2026-11-13 사용자 규칙). 「Today's News. 3 Smart Tips.」"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
e = dict(code="1221-01", date="2026-12-21(월)",
  title="Told to Mail Cash in a Shoebox? 😱 It's a Scam — 3 Things to Know #shorts",
  hook="Nobody official will ask for your cash in a shoebox. The FTC warns that scammers are still pretending to be its own chairman: after a surprise call, text or computer pop-up, the \"official\" tells people to put all their money in a shoebox and mail it. Here are 3 things to know.",
  tips=[("The FTC will never tell you to mail cash", "No one from the FTC will tell you to withdraw money, mail it, or hand it to a courier. They also won't call out of the blue asking for money, your bank details or your Social Security number, or threaten arrest or fines."),
        ("A surprise call or pop-up with a number? Hang up", "Don't call the number on a pop-up or in a message. Find the agency's real contact info yourself on its official .gov website."),
        ("Search the name plus the word \"scam,\" and report it", "A quick search often shows the same story from other people. Report it at ReportFraud.ftc.gov.")],
  short=["The FTC never asks you to mail cash or use a courier", "Surprise call or pop-up? Hang up, find the real .gov number", "Search the name + \"scam\", report at ReportFraud.ftc.gov"],
  src="FTC Consumer Alert, \"Scammers are still pretending to be Chairman Andrew Ferguson\" (Dec 17, 2026)",
  src_s="FTC Consumer Alert (Dec 17)",
  tags="#scamalert #FTC #cashscam #catcomedy #staysafe",
  pin="Would you ever mail cash because someone \"official\" called? 📦💵 Yes or no 👇")
EMO = ["1️⃣", "2️⃣", "3️⃣"]
def block(name, body, note=""):
    s = ["════════════════════════", f"■ {name}", "════════════════════════"]
    return s + body + ([note] if note else []) + [""]
tips_long = []
for i, (h, b) in enumerate(e["tips"], 1): tips_long += [f"{i}. {h}", b, ""]
yt = ["Today's News. 3 Smart Tips.", "", e["hook"], ""] + tips_long + ["Share this with your family now.", "",
      f"Sources: {e['src']}", "This is an animated skit, not a real incident. Not affiliated with or endorsed by the FTC.",
      "Lumi (the cat) and Bani (the rabbit) are LUMIVANI characters. This video was created with AI (video: Wan 2.2, images: Qwen Image Edit, AI voice).", "", e["tags"] + " #Shorts"]
ig = ["📦 Cash in a shoebox? It's a scam!", "The FTC warns scammers are posing as its own chairman, telling people to mail all their money.", ""] + \
     [f"{EMO[i]} {t}" for i, t in enumerate(e["short"])] + ["", "Share this with your family now 📩", "", f"Sources: {e['src_s']}", "Made with AI (Wan 2.2, Qwen Image Edit, AI voice).", "", e["tags"]]
fb = ig[:-3] + ["Made with AI.", "", e["tags"] + " #facebookreels"]
tt = ["📦 Told to mail cash in a shoebox? It's a scam. 3 things to know"] + [f"{i + 1}. {t}" for i, t in enumerate(e["short"])] + \
     ["Share this with your family now.", f"Sources: {e['src_s']}. Made with AI.", e["tags"] + " #fyp"]
L = [f"{e['code']} 「신발상자 현금 사기 3가지」 업로드 정보",
     f"파일: final\\{e['code']}_final.mp4 / 썸네일: {e['code']}_thumb.jpg / 업로드일 {e['date']}",
     "포맷: Today's News. 3 Smart Tips. (오너 12/6 회의 결과) · 뉴스 꽁트 영상판 · 썸네일 상단 SECURITY ALERT",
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
