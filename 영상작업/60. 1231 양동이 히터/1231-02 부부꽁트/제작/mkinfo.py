# 업로드 정보 만들기
D='''This heater was recalled to the trash can. 🗑️
Lumi just wanted one hot bath. 🥶🛁
Bani turned around for two seconds.

"What heater?" 😇🔌

Six years in this house. Watch the red knob. 🔴

⚠️ For real: U.S. safety officials (CPSC) warn that some bucket (immersion) water heaters can catch fire within minutes when they are out of water. If you have one of the 11 brands in the warning, unplug it, stop using it and throw it away. Please don't sell it or give it away.
The 11 brands: GYPNS, HAIYEATBNB, Haster, HeavenBird, Laboomkey, Lakkzoom, LOYCEGUO, Melvyfiore, NJ FOREVER, ODAUSI, YIBEICO
Source: U.S. Consumer Product Safety Commission (cpsc.gov)

Lumi (the husband cat) and Bani (the wife bunny) are LUMIVANI's characters. This video was made with AI (images and video). No real animals were involved.
'''.replace("This heater was recalled to the trash can. 🗑️","Bani threw the dangerous heater away. 🗑️")
T="He Hid the Heater. She Saw the Plug. 😹 #Shorts"; C="Who's the Lumi in your house? 😹"
box=lambda s:"▼ 여기부터 복사\n"+s.strip()+"\n▲ 여기까지 복사\n"; L="════════════════════════\n"
H="#catcomedy #funnycats #bunny #couplecomedy #aianimation"
o='''1231-02 「찬물 6년」 부부꽁트 업로드 정보
파일: 1231-02_final.mp4 / 썸네일: 1231-02_thumb.jpg (영상 속 장면 그대로, 글자 없음)
내용: 바니가 불날 수 있는 히터를 버림 → 루미가 몰래 꺼내 숨김 → 플러그가 넥타이처럼 나와 들킴 → 욕조에 풍덩 → 바니가 빨간 꼭지를 돌리니 뜨거운 물이 나옴 → 6년을 산 집
주의: 마지막 반전(뜨거운 물 꼭지)은 제목에 쓰지 않음. 날짜 표현이 없어 언제 올려도 됨.
'''
o+=L+"■ 유튜브 쇼츠\n"+L+"[제목]\n"+box(T)+"\n[설명]\n"+box(D+"\n"+H+" #Shorts")+"\n[고정 댓글]\n"+box(C)+"설정: 시청자층 '아동용 아님' / '변경되거나 합성된 콘텐츠' 예 / 썸네일은 스튜디오(PC)에서\n"
o+=L+"■ 인스타그램 릴스\n"+L+box(D+"\n"+H)+"\n[고정 댓글]\n"+box(C)+"설정: 커버 → 썸네일 / 'AI 라벨' 켬\n"
o+=L+"■ 페이스북 릴스\n"+L+box(D+"\n"+H+" #facebookreels")+"설정: LUMIVANI 페이지로 게시 / 커버 → 썸네일 / '리믹스 및 오리지널 오디오 사용' 끔 / AI 표시 켬\n"
o+=L+"■ 틱톡\n"+L+box(D+"\n"+H+" #fyp")+"설정: 공개 범위 '모두' / 'AI 생성 콘텐츠' 켬 / 커버 → 썸네일\n"
o+=L+"■ 공통\n"+L+"- 제목 뜻: 그는 히터를 숨겼다. 그녀는 플러그를 봤다.\n- 고정 댓글 뜻: 여러분 집의 루미는 누구인가요?\n- 출처 주소: https://www.cpsc.gov/Warnings/2027/CPSC-Orders-Manufacturers-Importers-and-Retailers-of-Immersion-Water-Heaters-to-Stop-Sale-and-Provide-Notice-Due-to-Risk-of-Serious-Injury-and-Death-from-Fire-Hazard-Consumers-Urged-to-Stop-Use-Immediately-One-Death-Reported\n- 음악: Mixkit bridge-n-98 (무료 사용 가능)\n"
open("../final/1231-02_업로드정보.txt","w",encoding="utf8").write(o)
