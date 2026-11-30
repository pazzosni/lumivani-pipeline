# -*- coding: utf-8 -*-
"""미니 드라마 시즌1 EP.2~EP.6 — 편 폴더 만들기 + Flow프롬프트 txt + Seedance프롬프트 txt (2026-11-27)
사용법(영상작업 폴더): python3 make_series_txt.py
"""
import os
UP = os.path.dirname(os.path.abspath(__file__))
SHEET = r"캐릭터시트\LUMIVANI_lumi_sheet.png"
CAT = ("Use the attached images as the reference for the cat and the 3D animated movie style. Keep the cat exactly the same: "
       "small orange tabby cat with a white chest and white paws, big round amber eyes, small teal knitted scarf, stylized 3D animated movie look.\n"
       "Vertical 9:16. Keep the cat and all key objects inside the middle 60% of the image height; the top 20% and bottom 20% show only plain background "
       "(wall or ceiling above, floor below). Realistic photo-like background. ")
SMOKE = "a dark smoky shadow paw made of black smoke with three claws (clearly smoke, not a human hand)"
TAIL = " No text anywhere, no letters, no numbers, no logos. Keep the lower-left corner empty."
COMMON = "흰 발 4개 / 청록 목도리 / 호박색 눈 / 꼬리 1개 / 사람 손 없음 / 깨진 글자·브랜드 로고 없음 / 루미와 핵심 물건이 가운데 띠 안"

EPS = [
 dict(ep=2, code="1130-01", folder="33. 1130-01 미니드라마 EP2 인증코드", date="11/30(월, 사이버먼데이)",
  imgs=[
   ("h1", "new", "Seedance 훅 첫 장면 — 저녁 거실 소파, 루미가 휴대전화를 들고 코드를 읽어 주려는 순간. 화면에 말풍선 아이콘과 빛나는 점 6개",
    "A cozy living room in the evening. The cat sits on a beige sofa, holding a large smartphone with both paws close to its face, about to read it, curious face. "
    "The phone screen shows one simple speech-bubble icon at the top and a row of exactly six glowing blue dots below it.",
    "점 정확히 6개 / 화면에 글자·숫자 없음 / 루미 호기심 표정"),
   ("s1", "new", "1/3 — 루미가 휴대전화를 팔 길이만큼 멀리 들고, 다른 발바닥을 내밀어 '멈춰' 자세. 화면에 빨간 경고 삼각형",
    "Same cozy living room. The cat stands, holding the smartphone at arm's length away from its body with one paw, and holds the other paw up with the paw pad facing the phone in a firm stop gesture, serious face. "
    "The phone screen shows one simple red warning triangle icon.",
    "발바닥 '멈춤' 자세 / 경고 삼각형 1개 / 글자 없음"),
   ("s2", "new", "2/3 — 책상 앞 루미가 휴대전화 화면의 쇼핑백 앱 아이콘 하나를 직접 누름(다른 아이콘은 흐린 색 네모)",
    "A bright tidy desk by a window. A large smartphone stands upright on a phone stand, screen facing the viewer. The screen shows a simple grid of plain pastel rounded-square app icons, "
    "and one bigger teal app icon with a white shopping bag symbol in the center. The cat stands on the right and presses the teal shopping bag icon with one paw, confident face.",
    "쇼핑백 아이콘 1개 / 다른 아이콘에 그림·글자 없음 / 발이 아이콘을 누름"),
   ("s3", "new", "3/3 — 루미가 노트북에서 비밀번호를 바꾸는 중. 화면에 점으로 가린 입력칸 + 자물쇠를 도는 둥근 화살표",
    "A bright home office. The cat sits at a laptop with both paws on the keyboard, determined face. The laptop screen shows one password input field filled with dots, "
    "and above it a large padlock icon with a circular arrow around it (meaning change).",
    "두 발이 자판 위 / 자물쇠+둥근 화살표 / 글자 없음"),
   ("s3b", "edit:s3", "3/3 이어서 — 같은 장면, 노트북 화면만 바뀜: 휴대전화·노트북·태블릿 아이콘 3개에 각각 빠져나가는 문 화살표(모든 기기 로그아웃)",
    "Edit this image. Keep the cat, the desk, the laptop and the room exactly as in the reference, same shape, size, position. Change only: the laptop screen now shows three simple device icons in a row "
    "(a phone, a laptop, a tablet), each with a small exit-door arrow icon next to it.",
    "기기 아이콘 정확히 3개 / 루미·배경 동일"),
   ("c1", "new", "떡밥 — 소파의 루미가 휴대전화 속 슬픈 아기 회색 고양이 사진(철창 뒤)과 빨간 하트를 보고 눈물 글썽",
    "A cozy living room in the evening. The cat sits on the sofa holding the smartphone, eyes watery and touched. The phone screen shows a photo of a sad tiny grey kitten behind thin cage bars, "
    "and one big red heart icon under the photo.",
    "아기 고양이 1마리 + 하트 1개 / 루미 눈물 글썽 / 글자 없음"),
  ],
  hook=dict(first="h1", prompt=(
   "The cat holds the smartphone. The phone screen begins to glow and bulge. " + SMOKE[0].upper() + SMOKE[1:] + " slowly reaches out of the screen with its palm turned up, as if asking for something. "
   "The six glowing blue dots lift off the screen one by one and float toward the smoke paw. At the last moment the cat pulls the phone back to its chest with a shocked face. "
   "Slow push-in camera toward the phone. Keep the cat's look exactly the same. No text, no numbers, no extra objects appear."),
   ko="휴대전화 화면이 빛나며 부풀고, 연기 발이 손바닥을 위로 내밀며 나옴 → 빛나는 점 6개가 하나씩 떠올라 연기 발 쪽으로 → 마지막에 루미가 휴대전화를 가슴으로 확 끌어당김. 카메라는 천천히 다가감")),
 dict(ep=3, code="1201-01", folder="34. 1201-01 미니드라마 EP3 가짜기부", date="12/1(화, 기빙 튜즈데이)",
  imgs=[
   ("h1", "new", "Seedance 훅 첫 장면 — 현관 앞 루미가 빨간 하트가 그려진 종이 기부 상자 위로 금화 하나를 들고 있음",
    "A cozy front porch in winter evening light. A cardboard donation box with a simple red heart drawn on it stands on a small wooden stool. "
    "The cat stands next to it, holding one shiny gold coin above the slot of the box with a kind, happy face.",
    "금화 1개 / 상자 1개 + 빨간 하트 / 글자 없음"),
   ("s1", "new", "1/3 — 노트북 앞 루미가 돋보기로 화면을 살핌. 화면에는 별점 줄 3개(글자 없음)",
    "A bright home office. The cat sits at a laptop holding a big magnifying glass up to the screen, focused face. The laptop screen shows three plain rows, "
    "each with a small heart logo on the left and a row of yellow stars on the right.",
    "돋보기 1개 / 줄 3개 + 별 / 글자 없음"),
   ("s2", "new", "2/3 — 노트북 화면에 거의 똑같은 하트 로고 2개, 오른쪽 것만 하트 모양이 살짝 일그러지고 어두움. 루미가 두 로고를 번갈아 봄",
    "Same home office. The laptop screen shows two nearly identical logos side by side: a red heart with a small white cat paw print inside. "
    "The right logo is slightly darker and its heart shape is slightly misshapen. The cat leans close, comparing the two logos with a suspicious squint.",
    "로고 정확히 2개 / 오른쪽만 살짝 다름 / 글자 없음"),
   ("s3", "new", "3/3 — 루미가 신용카드를 들고 있고, 탁자 위 기프트카드 한 장은 옆으로 밀어 둠",
    "A bright living room table. The cat holds up a plain blue credit card with a gold chip in one paw, confident smile, and with the other paw pushes a plain colorful gift card away to the edge of the table.",
    "신용카드 1장 + 기프트카드 1장 / 카드에 글자·로고 없음"),
   ("c1", "new", "떡밥 — 휴대전화 화면에 루미 것과 똑같은 청록 목도리 광고 + 큰 빨간 % 가격표, 루미 눈이 반짝",
    "A cozy living room in the evening. The cat sits on the sofa holding the smartphone, eyes sparkling with excitement. The phone screen shows a teal knitted scarf exactly like the cat's own scarf, "
    "with one big red price tag icon with a percent sign.",
    "목도리 1개 + % 가격표 1개(% 허용) / 그 밖의 글자 없음"),
  ],
  hook=dict(first="h1", prompt=(
   "The cat drops the gold coin into the donation box slot. The bottom of the box suddenly opens like a trapdoor, and " + SMOKE + " under the stool catches the coin, "
   "then many more gold coins pour out of the box into the smoke paw. The cat's eyes go wide in shock. Slow camera tilt down following the coins. "
   "Keep the cat's look exactly the same. No text, no extra people."),
   ko="루미가 금화를 넣자 상자 바닥이 함정문처럼 열리고, 의자 밑 연기 발이 금화를 받아 챔 → 금화가 와르르 쏟아짐 → 루미 깜짝. 카메라는 금화를 따라 아래로")),
 dict(ep=4, code="1202-01", folder="35. 1202-01 미니드라마 EP4 가짜쇼핑몰", date="12/2(수)",
  imgs=[
   ("h1", "new", "Seedance 훅 첫 장면 — 소파의 루미가 커다란 휴대전화를 들고 있고, 화면 속 청록 목도리 광고가 화면 밖으로 살짝 삐져나옴",
    "A cozy living room in the evening. The cat sits on the sofa holding a large smartphone. The phone screen shows a teal knitted scarf with a big red percent price tag, "
    "and the end of the scarf is already sticking out of the screen into the real room. The cat reaches for it with wide excited eyes.",
    "목도리 1개, 끝이 화면 밖으로 / % 가격표(% 허용) / 그 밖의 글자 없음"),
   ("s1", "new", "1/3 — 노트북 앞 루미가 돋보기로 주소창과 가게 화면을 살핌(글자 없음, 목도리 사진들)",
    "A bright home office. The cat sits at a laptop holding a big magnifying glass to the screen, suspicious squint. The laptop screen shows a blank address bar at the top "
    "and a simple online shop page with a grid of four teal scarf photos.",
    "돋보기 / 주소창 비어 있음 / 목도리 사진 4개 / 글자 없음"),
   ("s2", "new", "2/3 — 진열대 위 고급 가방에 아주 작은 가격표, 루미가 '이게 말이 돼?' 하고 실눈",
    "A bright boutique-style shelf at home. A luxurious leather handbag sits on the shelf with a tiny paper price tag showing only a percent sign. "
    "The cat stands next to it with one eyebrow raised and arms crossed, skeptical face.",
    "가방 1개 + 작은 가격표(% 허용) / 브랜드 로고 없음"),
   ("s3", "new", "3/3 — 루미가 신용카드로 노트북 결제, 화면에 초록 방패 아이콘",
    "A bright home office. The cat holds a plain blue credit card with a gold chip in one paw and types with the other paw on the laptop. The laptop screen shows a simple payment card shape and one green shield icon with a check mark.",
    "신용카드 1장 / 초록 방패 1개 / 글자·로고 없음"),
   ("c1", "new", "떡밥 — 휴대전화 화면에 빨간 X가 붙은 카드 아이콘 + 기프트카드 아이콘, 루미 어리둥절",
    "A cozy living room in the evening. The cat sits on the sofa holding the smartphone with a confused face and one paw scratching its head. "
    "The phone screen shows a credit card icon with a red X on it, and below it a colorful gift card icon with an arrow pointing to it.",
    "카드 아이콘 2개 + 빨간 X / 글자 없음"),
  ],
  hook=dict(first="h1", prompt=(
   "Dozens of teal knitted scarves pour out of the phone screen into the living room like a waterfall, piling up on the sofa. The cat happily reaches to grab one, "
   "but the moment its paw touches the scarves, they all turn into black smoke and drift away, leaving the cat holding nothing, surprised. Medium shot, gentle camera pull-back. "
   "Keep the cat's look and its own scarf exactly the same. No text."),
   ko="화면에서 청록 목도리 수십 개가 폭포처럼 쏟아져 소파에 쌓임 → 루미가 잡으려는 순간 전부 검은 연기로 흩어짐 → 빈손의 루미. 카메라는 살짝 뒤로")),
 dict(ep=5, code="1203-01", folder="36. 1203-01 미니드라마 EP5 기프트카드", date="12/3(목)",
  imgs=[
   ("h1", "new", "Seedance 훅 첫 장면 — 가게 계산대에 알록달록 기프트카드가 높이 쌓여 있고, 루미가 휴대전화를 귀에 대고 불안한 표정",
    "A bright convenience store checkout counter. A tall messy stack of plain colorful gift cards sits on the counter. The cat stands at the counter holding a smartphone to its ear, nervous face, ears back.",
    "카드 더미 / 카드에 글자·로고 없음 / 사람 없음"),
   ("s1", "new", "1/3 — 리본 묶은 기프트카드를 선물처럼 두 발로 내미는 루미(웃음)",
    "A cozy living room with a small decorated holiday tree in the background. The cat holds out one plain colorful gift card tied with a red ribbon bow, like a present, with both paws and a warm smile.",
    "카드 1장 + 리본 / 글자 없음"),
   ("s2", "new", "2/3 — 루미가 휴대전화의 빨간 통화 종료 버튼을 단호하게 누름",
    "Same convenience store. The cat holds the smartphone in front of it and firmly presses a big red end-call button icon on the screen with one paw, determined face.",
    "빨간 종료 아이콘 1개 / 글자 없음"),
   ("s3", "new", "3/3 — 루미가 한 발엔 기프트카드와 영수증을, 다른 발로 휴대전화(초록 통화 아이콘)로 전화 중",
    "A bright home kitchen table. The cat holds a plain gift card and a small paper receipt together in one paw, and holds the smartphone to its ear with the other paw, serious calm face. "
    "The phone screen shows a green call icon.",
    "카드 1장 + 영수증 1장 / 영수증에 읽히는 글자 없음"),
   ("c1", "new", "떡밥 — 밤, 검은 연기로 된 발자국이 바닥을 따라 루미 집 현관문까지 이어짐. 루미가 문 뒤에서 빼꼼",
    "Night inside a cozy hallway. A trail of paw prints made of black smoke leads across the wooden floor to the front door. "
    "The cat peeks from behind a doorway on the right with wide shocked eyes.",
    "연기 발자국 줄 / 루미 놀람 / 사람 없음"),
  ],
  hook=dict(first="h1", prompt=(
   "The cat keeps the phone at its ear. One by one, the gift cards on the counter flip over, and glowing numbers rise from their backs as thin streams of black smoke "
   "that get sucked into the smartphone. The stack shrinks. The cat watches with growing panic. Slow push-in. Keep the cat's look exactly the same. No readable text, no people."),
   ko="루미가 전화를 귀에 댄 채로, 계산대의 기프트카드가 하나씩 뒤집히며 뒷면에서 빛나는 번호가 검은 연기 줄기로 휴대전화 속으로 빨려 들어감 → 카드 더미가 줄어듦 → 루미 점점 당황")),
 dict(ep=6, code="1204-01", folder="37. 1204-01 미니드라마 EP6 계정점검", date="12/4(금, 시즌 끝)",
  imgs=[
   ("h1", "new", "Seedance 훅 첫 장면 — 저녁 거실, 휴대전화·노트북·TV 화면 모두에서 연기 발이 나오고 있고 루미가 가운데서 큰 빛나는 버튼을 들고 있음",
    "A cozy living room in the evening. A smartphone on the table, a laptop on the desk, and a TV on the wall each have " + SMOKE + " reaching out of the screen. "
    "The cat stands in the center holding a large round glowing teal button device with both paws, brave face.",
    "화면 3개에 연기 발 각 1개 / 버튼 1개 / 글자 없음"),
   ("s1", "new", "1/3 — 노트북 화면에 색이 다른 자물쇠 3개가 차례로 잠김, 루미 타자 중",
    "A bright home office. The cat types on the laptop with both paws, focused face. The laptop screen shows three padlock icons in a row, red, blue and green, all closed.",
    "자물쇠 정확히 3개 / 글자 없음"),
   ("s2", "new", "2/3 — 루미가 휴대전화를 보는데, 화면 속 기기 아이콘 3개 옆에서 연기 발이 흩어져 사라짐",
    "A cozy living room. The cat holds the smartphone, satisfied face. The phone screen shows three device icons (phone, laptop, tablet), and a small wisp of black smoke is fading away from the screen edge.",
    "기기 아이콘 3개 / 연기 흩어짐 / 글자 없음"),
   ("s3", "new", "3/3 — 루미가 돋보기로 노트북 설정 화면(톱니바퀴·편지봉투·전화 아이콘)을 살핌",
    "A bright home office. The cat holds a big magnifying glass to the laptop screen. The screen shows a simple settings page with a gear icon at the top and two rows below: an envelope icon and a phone icon, each with a toggle switch.",
    "아이콘 3개 + 스위치 / 글자 없음"),
   ("e1", "new", "끝 — 아늑한 거실, 루미가 두 팔 번쩍 만세, 남은 연기가 반짝이로 흩어짐, 휴대전화엔 초록 방패",
    "A cozy living room in warm evening light. The cat raises both paws in victory with a big happy smile. Small leftover wisps of black smoke turn into golden sparkles and disappear. "
    "A smartphone on the table shows one glowing green shield icon.",
    "만세 / 초록 방패 1개 / 글자 없음"),
  ],
  hook=dict(first="h1", prompt=(
   "The smoke paws push further out of the phone, the laptop and the TV, reaching toward the cat. The cat presses the glowing button with both paws. "
   "A wave of teal light spreads through the room, and the screens switch off one by one - phone, laptop, TV - each smoke paw vanishing with a puff. "
   "Wide shot, slow camera orbit around the cat. Keep the cat's look exactly the same. No text."),
   ko="연기 발들이 루미 쪽으로 더 뻗어 옴 → 루미가 버튼을 꾹 → 청록 빛이 방에 퍼지며 휴대전화·노트북·TV가 차례로 꺼지고 연기 발이 '퍽' 사라짐. 카메라는 루미 둘레를 천천히 돎")),
]

def flow_txt(e):
    L = [f"{e['code']} Flow 프롬프트 — 고양이 미니 드라마 EP.{e['ep']} (업로드 {e['date']}) / Nano Banana Pro / 9:16 / 2K / 후보 x2",
         f"저장 위치: 영상작업\\{e['folder']}\\   (탈락본은 delete 폴더)", "",
         "■ 쓰는 법",
         "- [새로 생성]: Flow 입력창 → + 버튼으로 ★ 참고 이미지를 붙임 → 프롬프트 붙여넣기 → 생성",
         f"   · 루미 캐릭터 시트 = E:\\LUMIVANI\\영상작업\\{SHEET} (Flow 프로젝트에 이미 올라가 있으면 그걸 고름)",
         "- [편집]: ★에 적힌 그림을 Flow에서 열고 → 변경 내용 칸에 프롬프트 붙여넣기 → 생성. 캐릭터 시트는 붙이지 않음",
         "- 프롬프트는 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 복사",
         "- ▶ 체크에 적힌 것만 채택 기준. 애매하면 다시 뽑고, 탈락본은 delete 폴더로",
         "- Claude가 생성하면 그림 제목 줄 끝에 (생성함) 표시", "",
         "■ 참고 이미지 한눈에"]
    for i, (n, kind, ko, _, _) in enumerate(e["imgs"], 1):
        ref = "루미 시트" if kind == "new" else f"{e['code']}_{kind.split(':')[1]}.jpg"
        L.append(f" {i}  {n:4s} {'새로 생성' if kind == 'new' else '편집':5s}  {ref}")
    L += ["", f"■ 모든 그림 공통 체크 (▶ 공통): {COMMON}", ""]
    for i, (n, kind, ko, prompt, chk) in enumerate(e["imgs"], 1):
        L.append("────────────────────────")
        if kind == "new":
            L.append(f"{i}) {e['code']}_{n}.jpg  [새로 생성]")
            L.append(f"★ 참고 이미지(+ 버튼으로 붙이기): {SHEET} (루미 캐릭터 시트)")
            body = CAT + prompt + TAIL
        else:
            src = kind.split(":")[1]
            L.append(f"{i}) {e['code']}_{n}.jpg  [편집] 바탕 그림: {src}")
            L.append(f"★ 참고 이미지(편집할 그림): {e['code']}_{src}.jpg — Flow에서 이 그림을 열고 편집")
            body = prompt
        L += [f"한글 설명: {ko}", "▼ 여기부터 복사", body, "▲ 여기까지 복사", f"▶ 체크: {chk} / ▶ 공통", ""]
    return "\n".join(L)

def seed_txt(e):
    h = e["hook"]
    return "\n".join([
        f"{e['code']} Seedance 훅 — 고양이 미니 드라마 EP.{e['ep']} (업로드 {e['date']})",
        "Dreamina(Seedance 2.5) / 9:16 / 5초 / 720p — 클립 1개(약 85크레딧)", "",
        "■ 순서 (그림 올리기는 사용자가 직접 — 윈도우 파일 창)",
        "1) Dreamina 영상 만들기 → 첫 장면(First frame) 칸에 아래 그림을 올림",
        f"   E:\\LUMIVANI\\영상작업\\{e['folder']}\\Seedance_올릴그림\\첫장면_{e['code']}_{h['first']}.jpg  (반짝이 표시를 지운 그림)",
        "2) 프롬프트 칸에 \"▼ 여기부터 복사\" 아랫줄부터 \"▲ 여기까지 복사\" 윗줄까지 통째로 붙여넣기",
        "3) 9:16 / 5초 선택 → 생성",
        f"4) 받은 영상을 E:\\LUMIVANI\\영상작업\\{e['folder']}\\Seedance_클립\\ 에 \"hook_seedance.mp4\" 이름으로 넣고 채팅에 \"올렸어\"",
        "", f"한글 설명: {h['ko']}", "▼ 여기부터 복사", h["prompt"], "▲ 여기까지 복사", "",
        "▶ 체크: 루미 생김새(흰 발·청록 목도리·호박색 눈) 유지 / 사람 손·사람 없음 / 글자·로고 없음 / 마지막 1초에 갑자기 다른 장면으로 바뀌지 않음",
        "   애매하면 Claude가 0.5초 간격으로 프레임을 뽑아 확인 — 재생성은 같은 훅 최대 2회"])

for e in EPS:
    d = os.path.join(UP, e["folder"])
    for sub in ("final", "delete", "preview", "Seedance_올릴그림", "Seedance_클립"): os.makedirs(os.path.join(d, sub), exist_ok=True)
    with open(os.path.join(d, f"{e['code']}_Flow프롬프트.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f: f.write(flow_txt(e))
    with open(os.path.join(d, f"{e['code']}_Seedance프롬프트.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f: f.write(seed_txt(e))
    print("OK", e["folder"], len(e["imgs"]), "장")
