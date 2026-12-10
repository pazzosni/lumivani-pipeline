# -*- coding: utf-8 -*-
"""1210-01 업로드정보 txt (플랫폼마다 본문 통째로 — 2026-11-13 사용자 규칙). 「Today's News. 3 Smart Tips.」"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
e = dict(code="1210-01", date="2026-12-10(목)",
  title="She's Calling for Help... But She's Right There | AI Voice Scam #Shorts",
  hook="A loved one calls in tears and needs money right now. But is it really them? On December 9, Michigan's Attorney General reissued an alert about family emergency scams, warning that caller ID can be spoofed and AI can be used to clone a familiar voice. The FTC says video can be faked too.",
  tips=[("Hang up and call the number you already have", "Don't call back the number that just called you. Use the one saved in your phone."),
        ("Pick a family code word", "Choose a phrase only your family knows. No code word, no money."),
        ("\"Keep it secret\" is a red flag", "Stop and call another family member or friend to check the story.")],
  short=["Hang up, then call the number you already have", "Pick a family code word", "\"Keep it secret\"? Red flag. Call another family member"],
  src="Michigan Department of Attorney General, press release on family emergency scams (Dec 9, 2026); FTC Consumer Alert, \"Grandpa, I need your help!\" How to spot and avoid grandkid scams (Nov 18, 2026)",
  src_s="Michigan Attorney General (Dec 9), FTC (Nov 18)",
  tags="#scamalert #aivoice #familysafety #catcomedy #mustknow",
  pin="Does your family have a code word? (Don't tell us what it is 🤫) Yes or no 👇")
EMO = ["1️⃣", "2️⃣", "3️⃣"]
def block(name, body, note=""):
    s = ["════════════════════════", f"■ {name}", "════════════════════════"]
    return s + body + ([note] if note else []) + [""]
tips_long = []
for i, (h, b) in enumerate(e["tips"], 1): tips_long += [f"{i}. {h}", b, ""]
yt = ["Today's News. 3 Smart Tips.", "", e["hook"], ""] + tips_long + ["Share this with your family now.", "",
      f"Sources: {e['src']}", "This is an animated skit, not a real incident. Not affiliated with the Michigan Attorney General or the FTC.",
      "Lumi (the cat) and Bani (the rabbit) are LUMIVANI characters. This video was created with AI (video: Seedance, images: Nano Banana in Google Flow, AI voice).", "", e["tags"] + " #Shorts"]
ig = ["😭 She's calling for help... but she's RIGHT THERE", "Officials are warning families: scammers can use AI to fake a loved one's voice.", ""] + \
     [f"{EMO[i]} {t}" for i, t in enumerate(e["short"])] + ["", "Share this with your family now 📩", "", f"Sources: {e['src_s']}", "Made with AI (Seedance, Nano Banana in Google Flow, AI voice).", "", e["tags"]]
fb = ig[:-3] + ["Made with AI.", "", e["tags"] + " #facebookreels"]
tt = ["😭 She's calling for help... but she's RIGHT THERE. Do these 3 things"] + [f"{i + 1}. {t}" for i, t in enumerate(e["short"])] + \
     ["Share this with your family now.", f"Sources: {e['src_s']}. Made with AI.", e["tags"] + " #fyp"]
L = [f"{e['code']} 「가족 사칭 긴급전화 — 3가지」 업로드 정보",
     f"파일: final\\{e['code']}_final_v2.mp4 / 썸네일: {e['code']}_thumb.jpg / 업로드일 {e['date']}",
     "포맷: Today's News. 3 Smart Tips. (오너 12/6 회의 결과) · 뉴스 꽁트 영상판 첫 편 · 썸네일 상단 MUST KNOW",
     "쓰는 법: 플랫폼마다 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사해 붙여넣으면 됩니다.", ""]
L += block("유튜브 쇼츠", ["[제목]", "▼ 여기부터 복사", e["title"], "▲ 여기까지 복사", "", "[설명]", "▼ 여기부터 복사"] + yt + ["▲ 여기까지 복사", "",
           "[고정 댓글] — 올린 뒤 채널 계정으로 댓글을 달고 '고정'", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서 {e['code']}_thumb.jpg 올리기")
L += block("인스타그램 릴스", ["▼ 여기부터 복사"] + ig + ["▲ 여기까지 복사", "", "[고정 댓글]", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 커버 수정 → {e['code']}_thumb.jpg / 'AI 라벨' 켬 / 격자 미리보기에서 글자 잘림 확인 (인스타는 PC나 폰 앱에서 — 내장 브라우저로는 들어가지 않음)")
L += block("페이스북 릴스", ["▼ 여기부터 복사"] + fb + ["▲ 여기까지 복사"], f"설정: LUMIVANI 페이지로 게시 / 썸네일(커버) → {e['code']}_thumb.jpg / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬")
L += block("틱톡 (@lumivani.global)", ["▼ 여기부터 복사"] + tt + ["▲ 여기까지 복사"], f"설정: 공개 범위 '모두' / 자동 콘텐츠 검사 켬 / 'AI 생성 콘텐츠' 켬 / 앱에서 음악 얹지 않음 / 커버 업로드 → {e['code']}_thumb.jpg (3:4로 잘리니 글자가 다 들어가게 맞추기)")
L += block("공통", ["- 오늘 이 편은 유튜브·페이스북·틱톡 3곳 / 인스타그램에는 밀린 순서대로 1204-01(EP.5)을 올림 (이 편 인스타는 순서가 되면)",
                   "- 새로 생긴 Flow 'AI' 표시는 그림에서 지웠으므로, 각 플랫폼의 AI 표시(라벨) 설정은 반드시 켜기",
                   "- 업로드 뒤 주소를 Claude에 전달 → 제작관리표·12월 계획표 갱신 + 카페 보고글(작성자 코멘트 포함)",
                   "- 새 포맷 비교: 업로드 24시간·7일 조회수 / 평균 시청 시간·끝까지 본 비율 / 공유 / 팔로우 증가를 같은 시각에 기록"])
os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
p = os.path.join(HERE, "final", f"{e['code']}_업로드정보.txt")
with open(p, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(L))
print("OK", p)
