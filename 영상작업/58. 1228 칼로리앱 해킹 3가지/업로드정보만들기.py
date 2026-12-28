import os; LINE="═"*24
LINE="═"*24; R=os.path.dirname(os.path.abspath(__file__))
def box(s): return "▼ 여기부터 복사\n"+s+"\n▲ 여기까지 복사\n"
def make(ep,name,title,tko,first,firstko,pin,pinko,ai,day):
    body=f"""🚨 {first}
The calorie app Yazio says an outsider got into its user data in November. About 26.5 million users are affected worldwide. The data may include names, emails, birthdays, weight and some billing details. Passwords and full card numbers were not taken, and no misuse has been reported so far.

But a scammer could use details like these to send a real-looking bill. So do this today:
1️⃣ Got a surprise bill? Don't tap the link
2️⃣ Open the app yourself and check your plan there
3️⃣ Never send a password or card number by email. Yazio says it never asks for them that way

Save this before your New Year diet. Share it with your family now. 💛
Follow LumiVani for more news with 3 smart tips.

{ai}"""
    made="Made with AI (images, video and voice)." if "실사" in name else "Illustrated animation. Voice made with AI."
    src="Sources: Yazio notice to users (California Attorney General), Malwarebytes (Dec 22, 2026), heise online and Notebookcheck (Dec 23, 2026). The 26.5 million figure comes from the data protection authority in Thuringia, Germany, as reported by Notebookcheck."
    tags="#Yazio #DataBreach #ScamAlert #OnlineSafety"
    o=f"{name} 업로드 정보\n파일: {ep}_final_{'v4' if ep=='1228-01' else 'v2'}.mp4 / 썸네일: {ep}_thumb.jpg\n{day}\n"
    o+=f"{LINE}\n■ 유튜브 쇼츠\n{LINE}\n[제목]\n{box(title+' #shorts')}\n[설명]\n{box(body+chr(10)+chr(10)+src+chr(10)+made+chr(10)+chr(10)+tags+' #Shorts #LumiVani')}\n[고정 댓글]\n{box(pin)}설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서\n"
    b2=body+"\n"+made+"\n\n"+tags+" #LumiVani"
    o+=f"{LINE}\n■ 인스타그램 릴스\n{LINE}\n{box(b2)}\n[고정 댓글]\n{box(pin)}설정: 커버 → 썸네일 / 'AI 라벨' 켬\n"
    o+=f"{LINE}\n■ 페이스북 릴스\n{LINE}\n{box(b2+' #facebookreels')}설정: LUMIVANI 페이지로 게시 / 커버 → 썸네일 / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬\n"
    o+=f"{LINE}\n■ 틱톡\n{LINE}\n{box(b2+' #fyp')}설정: 공개 범위 '모두' / 'AI 생성 콘텐츠' 켬 / 커버 → 썸네일\n"
    o+=f"""{LINE}
■ 공통
{LINE}
- 제목 뜻: {tko}
- 첫 줄 뜻: {firstko}
- 고정 댓글 뜻: {pinko}
- 출처 주소
  Yazio 안내문: https://oag.ca.gov/ecrime/databreach/reports/sb24-634656
  Malwarebytes: https://www.malwarebytes.com/blog/data-breaches/2026/12/yazio-breach-exposes-deeply-personal-data-of-millions-of-users
  Notebookcheck: https://www.notebookcheck.net/Yazio-data-breach-What-26-5-million-affected-users-should-do-now.1486927.0.html
  heise: https://www.heise.de/en/news/Data-breaches-at-Yazio-calorie-counting-app-and-Nestle-11570354.html
- 업로드 뒤 주소를 Claude에 전달 → 카페글·제작관리표·동기화 명령어
"""
    open(os.path.join(R,{"1228-01":"1228-01 실사","1228-02":"1228-02 그림체"}[ep],"final",ep+"_업로드정보.txt"),"w",encoding="utf-8").write(o)
make("1228-01","1228-01 「칼로리 앱 Yazio 해킹」 실사판","A Hacker Could Know Your Weight. Do These 3 Things","해커가 당신의 몸무게를 알 수도 있어요. 이 3가지를 하세요","A hacker could know your weight and your birthday.","해커가 당신의 몸무게와 생일을 알 수도 있어요","Do you use a calorie app? Which one? 👇","칼로리 앱 쓰세요? 어떤 거요?","This is an AI dramatization. The people, the anchor and the scenes are not real. The breach is real: see the sources." ,"2026-12-28 업로드용 (실사판 먼저). 1228-02와 비교하려고 제목을 같게 맞춤.")
make("1228-02","1228-02 「칼로리 앱 Yazio 해킹」 그림체판","A Hacker Could Know Your Weight. Do These 3 Things","해커가 당신의 몸무게를 알 수도 있어요. 이 3가지를 하세요","Your weight could be in a hacker's hands.","당신의 몸무게가 해커 손에 있을 수도 있어요","Would you spot a fake bill? Yes or no 👇","가짜 청구서, 알아볼 수 있나요? 예/아니요","The breach is real: see the sources.","2026-12-29 업로드용 (1228-01과 같은 시각에). 비교하려고 제목을 같게 맞춤.")
