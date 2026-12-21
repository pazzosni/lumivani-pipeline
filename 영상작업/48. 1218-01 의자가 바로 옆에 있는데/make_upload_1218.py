# -*- coding: utf-8 -*-
"""1218-01 업로드정보 txt — 대사 없는 부부꽁트. 플랫폼마다 제목·본문·해시태그를 통째로(다른 칸을 가리키지 않음, 2026-11-13 사용자 규칙)"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = "1218-01"
TITLE = "The Chair Was RIGHT THERE 🪑😹 #Shorts"
ASK = "Tag someone who never sees the chair 🪑😹"
TAGS = "#catcomedy #funnycats #bunny #couplecomedy #aianimation"
AI_YT = "Lumi (the husband cat) and Bani (the wife bunny) are LUMIVANI's characters. This video was created with AI (video: Wan 2.2, images: Qwen Image Edit). No real animals were involved."
AI_S = "Made with AI (Wan 2.2, Qwen Image Edit)."
STORY = ["Lumi spotted the red tin on top of the fridge. 🥫", "Attempt 1. Attempt 2. Attempt 3... 😹", "The chair was in the corner the whole time. 🪑", "Bani sighed, dragged it over, climbed up and grabbed the tin herself. 🐰", "And THEN Lumi used the chair... 🫠"]

def block(name, body, note):
    return ["════════════════════════", f"■ {name}", "════════════════════════"] + body + [note, ""]
yt = STORY + ["", ASK, "", AI_YT, "", TAGS + " #Shorts"]
ig = ["The chair was right there 🪑😹", ""] + STORY + ["", ASK + " 📩", "", "Lumi = husband cat 🐱 Bani = wife bunny 🐰", AI_S, "", TAGS + " #catsofinstagram"]
fb = ["The chair was right there 🪑😹", ""] + STORY + ["", ASK, "", "Lumi = husband cat 🐱 Bani = wife bunny 🐰", AI_S, "", TAGS + " #facebookreels"]
tt = ["The chair was right there 🪑😹 Attempt #3...", "Lumi never saw the chair. Bani dragged it over and grabbed the tin herself.", ASK, AI_S, TAGS + " #fyp"]
L = [f"{CODE} 「의자가 바로 옆에 있는데」 업로드 정보",
     f"파일: final\\{CODE}_final.mp4 (19.6초, 1080×1920, 30fps, BGM 없음·효과음만) / 썸네일: final\\{CODE}_thumb.jpg / 업로드일 2026-12-18(금)",
     "컨셉: 금요일 대사 없는 루미·바니 부부꽁트 — 냉장고 위 빨간 통에 세 번 매달리고 점프(시도2는 끝까지 기어올랐다 쭉 미끄러짐), 구석 의자가 말풍선으로 답답해함 → 바니가 한숨 쉬고 의자 테두리가 빛나며 깜빡 → 의자를 끌고 와 올라가 통을 꺼내 안고 나감 → 루미가 그제야 의자에 올라가 보지만 텅 빔. 영상 전체 Wan 2.2(ComfyUI), BGM 없이 효과음만(v4 사용자 요청)",
     "쓰는 법: 플랫폼마다 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사해 붙여넣으면 됩니다.", ""]
L += block("유튜브 쇼츠", ["[제목]", "▼ 여기부터 복사", TITLE, "▲ 여기까지 복사", "", "[설명]", "▼ 여기부터 복사"] + yt + ["▲ 여기까지 복사", "",
           "[고정 댓글] — 올린 뒤 채널 계정으로 댓글을 달고 '고정'", "▼ 여기부터 복사", ASK, "▲ 여기까지 복사"],
           f"설정: 시청자층 '아동용 아님' / AI 표시: '변경되거나 합성된 콘텐츠' 예 (꼭 켜기) / 썸네일은 스튜디오(PC)에서 {CODE}_thumb.jpg 올리기")
L += block("인스타그램 릴스", ["▼ 여기부터 복사"] + ig + ["▲ 여기까지 복사", "", "[고정 댓글]", "▼ 여기부터 복사", ASK, "▲ 여기까지 복사"],
           f"설정: 커버 수정 → {CODE}_thumb.jpg / AI 표시: 'AI 라벨' 켬 (꼭 켜기) / 격자 미리보기에서 글자 잘림 확인 (인스타는 PC나 폰 앱에서 — 내장 브라우저로는 들어가지 않음)")
L += block("페이스북 릴스", ["▼ 여기부터 복사"] + fb + ["▲ 여기까지 복사"],
           f"설정: LUMIVANI 페이지로 게시 / 썸네일(커버) → {CODE}_thumb.jpg / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬 (꼭 켜기)")
L += block("틱톡 (@lumivani.global)", ["▼ 여기부터 복사"] + tt + ["▲ 여기까지 복사"],
           f"설정: 공개 범위 '모두' / 자동 콘텐츠 검사 켬 / AI 표시: 'AI 생성 콘텐츠' 켬 (꼭 켜기) / 앱에서 음악 얹지 않음 / 커버 업로드 → {CODE}_thumb.jpg (3:4로 잘리니 글자가 다 들어가게 맞추기)")
L += block("공통", ["- BGM을 넣지 않은 편: 틱톡·릴스에서도 음악을 얹지 않고 그대로 올림",
                   "- 영상·그림 모두 AI로 만들었으므로 4곳 모두 AI 표시(라벨)를 반드시 켜기",
                   "- 인스타그램은 밀린 편 순서대로 올리는 중이면 이 편은 순서가 되면 올림",
                   "- 업로드 뒤 주소를 Claude에 전달 → 제작관리표·12월 계획표 갱신 + 카페 보고글"], "")
os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
p = os.path.join(HERE, "final", f"{CODE}_업로드정보.txt")
with open(p, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(L))
print("OK", p)
