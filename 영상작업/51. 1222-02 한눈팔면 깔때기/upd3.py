# -*- coding: utf-8 -*-
p="final/1222-02_업로드정보.txt"; t=open(p,encoding="utf-8").read()
def r(a,b,n):
    global t; assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
r("1222-02_final_v2.mp4 (9.0초","1222-02_final_v3.mp4 (20.2초",1)
r("루미가 바니에게 동물병원 깔때기를 쓰게 됨","루미가(직접 보기 → 거울로 훔쳐보기 → 기지개 켜는 척) 바니에게 동물병원 깔때기를 쓰게 됨",1)
r("두 남편이 말없이 끄덕","두 남편이 말없이 끄덕 → 두 아내는 하이파이브",1)
r("He Looked Twice. She Had a Cone.","He Kept Looking. She Had a Cone.",1)
r("He looked twice. She had a cone.","He kept looking. She had a cone.",3)
r("Lumi looked AGAIN... so Bani got the cone. 🐰","He tried the mirror. 🪞 He faked a stretch. 🙆\nSo Bani got the cone. 🐰",3)
r("0~4.0초만","0~12.5초만",1)
open(p,"w",encoding="utf-8",newline="\n").write(t)
p="final/1222-02_메모.txt"; old=open(p,encoding="utf-8").read()
new='''1222-02 「한눈팔면 깔때기」 제작 메모 v3 (2026-12-22) — v2에 새 장면 8개를 넣어 20초로
길이 20.17초 / 1080x1920 30fps / -15.2 LUFS, 최대 -1.5 dBTP / BGM summers-here 0~12.5초 (바니 무표정에서 끊김)
순서: 1 2 3 4 → A B C D E F → 5 6 7 8 9 → G H. 기존 9컷은 v2 그대로. 17컷 모두 1.0배(늘이기·줄이기·정지화면 없음)

새 장면 동작 시간 (원본 16fps 프레임을 눈으로 읽은 값, ±0.06초)
  컷  시작    길이   동작                          시간              목표       쓴 영상
  A   4.00초  1.47   두 앞발로 거울 잡아 돌리기    0.3초             0.3~0.5   yA_03
  B   5.47    1.40   흰 고양이 갸웃 / 눈웃음       0.3 / 0.4초       0.3~0.6   yB_03 (눈웃음은 깜빡임이 아니라 표정)
  C   6.87    1.50   앞발 탁 → 거울 한 바퀴        0.5초             0.3~0.5   yC_01
  D   8.37    1.03   화들짝 고개 들기              0.3초             0.3~0.6   yD_03
  E   9.40    1.63   기지개 / 고개 돌리기          0.3 / 0.4초       0.8 이하 / 0.3~0.6  yE_01
  F   11.03   1.43   가방 뒤적 (꺼냈다 넣기)       0.7초(연속 동작)  -         yF_01
  G   17.50   1.40   하이파이브                    0.45초            0.3~0.5   yG_03
  H   18.90   1.27   깜빡                          0.25초            0.15~0.3  yH_02
안 쓴 것: yB_01·02(귀가 거울 밖으로 나옴), yC_02·03(거울이 안 돌고 얼굴이 녹듯 바뀜), yF_02(가방 안에 흰 것이 비침), yF_03(팔이 이상하게 나옴), yG_01·02(팔이 사라졌다 나옴), yD_01(귀가 접힘)
알아 둘 점: 루미 스쿠터 거울은 A~E에만 보임(기존 컷 그림에는 거울이 없음). G의 바니 털이 다른 컷보다 조금 베이지색.
고치는 곳: cuts_v3.py → build_1222b_v3.py (D:\\AI\\ai-toolkit\\env\\python.exe 로 실행) / 새 효과음 sfx_v3.py / 다시 뽑기 mkv3.py, vid2.py / 검수 rev3.py, spd_final3.py
못 한 확인: 소리를 직접 듣는 것 → 올리기 전에 한 번 들어 볼 것
이전 완성본: final\\이전_v2, final\\이전_v1

──────── 아래는 v2 메모 (기존 9컷) ────────
'''
open(p,"w",encoding="utf-8",newline="\n").write(new+old)
