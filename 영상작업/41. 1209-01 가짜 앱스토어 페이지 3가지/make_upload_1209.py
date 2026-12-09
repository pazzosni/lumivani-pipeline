# -*- coding: utf-8 -*-
"""1209-01 업로드정보 txt (플랫폼마다 본문 통째로 — 2026-11-13 사용자 규칙). 「Today's News. 3 Smart Tips.」"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
e = dict(code="1209-01", date="2026-12-09(수)",
  title="That Install Button Might Be Fake — 36,000 Fake App Store Pages #Shorts",
  hook="A security firm says it found more than 36,000 fake Google Play and App Store pages. Ads with AI-made celebrity faces send people there, and tapping \"Install\" adds a web app that pushes casino alerts and steers you to unlicensed offshore casinos.",
  tips=[("Never install from an ad", "Open the real Google Play or App Store app yourself and search for the app there."),
        ("Check the address", "A \"store\" page that opens in your browser on some random website is not the real store."),
        ("Already added one? Clean it up", "Delete the icon from your home screen, then turn off its notifications in your browser's site settings.")],
  short=["Never install from an ad — open the real store app", "Check the address: random website = fake store", "Delete the icon + turn off its notifications"],
  src="CTM360 FameBait report (Dec 2026); BleepingComputer, \"CTM360: Fake Google Play and App Store pages push casino scams\" (Dec 5, 2026)",
  src_s="CTM360 report, BleepingComputer (Dec 5)",
  tags="#scamalert #appstore #googleplay #cybersecurity #securityalert",
  pin="Have you ever seen one of these fake store pages? Tell us where it showed up 👇")
EMO = ["1️⃣", "2️⃣", "3️⃣"]
def block(name, body, note=""):
    s = ["════════════════════════", f"■ {name}", "════════════════════════"]
    return s + body + ([note] if note else []) + [""]
tips_long = []
for i, (h, b) in enumerate(e["tips"], 1): tips_long += [f"{i}. {h}", b, ""]
yt = ["Today's News. 3 Smart Tips.", "", e["hook"], ""] + tips_long + ["Share this with someone who taps every ad.", "",
      f"Sources: {e['src']}", "Page counts are CTM360's own figures (pages, not victims). The report says these web apps push casino alerts; it does not say they install malware. The phone screens in this video are illustrations, not real screenshots. Not affiliated with Google, Apple or CTM360.",
      "Lumi (the cat) is a LUMIVANI character. This video was created with AI (images: Nano Banana in Google Flow, AI voice).", "", e["tags"] + " #Shorts"]
ig = ["🚨 Today's News: 36,000+ fake app store pages", "A security firm found fake Google Play & App Store pages pushing casino web apps through AI celebrity ads.", ""] + \
     [f"{EMO[i]} {t}" for i, t in enumerate(e["short"])] + ["", "Share this with someone who taps every ad 📩", "", f"Sources: {e['src_s']}", "Made with AI (Nano Banana in Google Flow, AI voice).", "", e["tags"] + " #techtips"]
fb = ig[:-3] + ["Made with AI.", "", e["tags"] + " #facebookreels"]
tt = ["🚨 That Install button might be fake — do these 3 things"] + [f"{i + 1}. {t}" for i, t in enumerate(e["short"])] + \
     ["Share this with someone who taps every ad.", f"Sources: {e['src_s']}. Made with AI.", e["tags"] + " #fyp"]
L = [f"{e['code']} 「가짜 구글플레이·앱스토어 페이지 — 3가지」 업로드 정보",
     f"파일: final\\{e['code']}_final.mp4 / 썸네일: {e['code']}_thumb.jpg / 업로드일 {e['date']}",
     "포맷: Today's News. 3 Smart Tips. (오너 12/6 회의 결과) · 썸네일 상단 SECURITY ALERT",
     "쓰는 법: 플랫폼마다 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사해 붙여넣으면 됩니다.", ""]
L += block("유튜브 쇼츠", ["[제목]", "▼ 여기부터 복사", e["title"], "▲ 여기까지 복사", "", "[설명]", "▼ 여기부터 복사"] + yt + ["▲ 여기까지 복사", "",
           "[고정 댓글] — 올린 뒤 채널 계정으로 댓글을 달고 '고정'", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서 {e['code']}_thumb.jpg 올리기")
L += block("인스타그램 릴스", ["▼ 여기부터 복사"] + ig + ["▲ 여기까지 복사", "", "[고정 댓글]", "▼ 여기부터 복사", e["pin"], "▲ 여기까지 복사"],
           f"설정: 커버 수정 → {e['code']}_thumb.jpg / 'AI 라벨' 켬 / 격자 미리보기에서 글자 잘림 확인 (인스타는 PC나 폰 앱에서 — 내장 브라우저로는 들어가지 않음)")
L += block("페이스북 릴스", ["▼ 여기부터 복사"] + fb + ["▲ 여기까지 복사"], f"설정: LUMIVANI 페이지로 게시 / 썸네일(커버) → {e['code']}_thumb.jpg / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬")
L += block("틱톡 (@lumivani.global)", ["▼ 여기부터 복사"] + tt + ["▲ 여기까지 복사"], f"설정: 공개 범위 '모두' / 자동 콘텐츠 검사 켬 / 'AI 생성 콘텐츠' 켬 / 앱에서 음악 얹지 않음 / 커버 업로드 → {e['code']}_thumb.jpg (3:4로 잘리니 글자가 다 들어가게 맞추기)")
L += block("공통", ["- 4개 플랫폼 같은 날 업로드, 썸네일 4곳 모두 같은 파일",
                   "- 새로 생긴 Flow 'AI' 표시는 그림에서 지웠으므로, 각 플랫폼의 AI 표시(라벨) 설정은 반드시 켜기",
                   "- 업로드 뒤 주소를 Claude에 전달 → 제작관리표·12월 계획표 갱신 + 카페 보고글(작성자 코멘트 포함)",
                   "- 새 포맷 비교: 업로드 24시간·7일 조회수 / 본 비율 / 공유 / 팔로우 증가를 같은 시각에 기록"])
os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
p = os.path.join(HERE, "final", f"{e['code']}_업로드정보.txt")
with open(p, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(L))
print("OK", p)
