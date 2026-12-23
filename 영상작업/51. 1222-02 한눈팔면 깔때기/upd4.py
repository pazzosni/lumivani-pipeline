# -*- coding: utf-8 -*-
p="final/1222-02_업로드정보.txt"; t=open(p,encoding="utf-8").read()
def r(a,b,n):
    global t; assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
r("1222-02_final_v3.mp4 (20.2초","1222-02_final_v4.mp4 (20.6초",1); r("-15.2 LUFS","-15.1 LUFS",1)
r("바니에게 동물병원 깔때기를 쓰게 됨","바니가 씌운 도로용 주황 콘에 머리가 푹 덮임",1)
r("남편도 깔때기를 쓰고 있고","남편도 똑같은 콘을 쓰고 있고",1)
r("두 아내는 하이파이브","두 아내는 하이파이브 → 루미가 콘을 들고 또 훔쳐보다 바니가 텅 눌러 씌움",1)
r("반전(옆 남편도 깔때기)","반전(옆 남편도 콘)",1)
r("She Had a Cone.","She Had a Traffic Cone.",1); r("She had a cone.","She had a traffic cone.",3)
r("So Bani got the cone. 🐰","So Bani grabbed a traffic cone. 🐰🚧",3)
r("0~12.5초만","0~12.2초만",1)
open(p,"w",encoding="utf-8",newline="\n").write(t)
p="final/1222-02_메모.txt"; old=open(p,encoding="utf-8").read()
new='''1222-02 「한눈팔면 깔때기」 제작 메모 v4 (2026-12-22) — 동물병원 깔때기를 도로용 주황 콘으로 바꿈
길이 20.63초 / 1080x1920 30fps / -15.1 LUFS, 최대 -1.5 dBTP / BGM summers-here 0~12.2초
순서: 1 2 3 4 A B C D E (v3 그대로) → F 새로 → 5 (그대로) → 6 7 8 9 새로 → G (털색 보정) → P Q 새로. 전부 1.0배, 정지화면 없음
콘: 주황, 흰 띠 1개, 네모 받침. 기준 그림 c_e.png

새 장면 동작 시간 (원본 16fps 프레임을 눈으로 읽은 값, ±0.06초)
  컷  시작     길이   동작                              시간     쓴 영상
  F   11.03초  1.20   바니가 아래로 몸 숙여 뻗기        0.3초    zG_01
  6   13.03    1.40   콘 내려와 푹 씌워짐               0.35초   z6_02
  7   14.43    0.80   콘 쓴 채 옆으로 휙                0.35초   z7_01
  8   15.23    1.20   옆 남편 콘 끄덕                   0.5초    y8_02
  9   16.43    1.17   루미 콘 끄덕                      0.5초    z9_01
  G   17.60    1.23   하이파이브 (바니 털 베이지→크림)  0.45초   yG_03c (fixG.py)
  P   18.83    0.93   콘 들고 빼꼼                      0.35초   zP_01
  Q   19.77    0.87   바니가 다시 텅 누름               0.2초    zQ_01
안 쓴 것: z8_01(콘이 들썩), y8_01(콘이 뒤집힘), z6_01(콘이 뒤에서 솟음)
알아 둘 점: F에서 몸을 숙인 뒤에는 바니 시선이 아래로 감. 루미 스쿠터 거울은 A~E에만 보임.
고치는 곳: cuts_v4.py → build_1222b_v4.py (D:\\AI\\ai-toolkit\\env\\python.exe) / 효과음 sfx_v4.py / 그림 mkj4.py / 영상 mkv4.py, vid2.py / 썸네일 make_thumb_v4.py / 검수 rev4.py
못 한 확인: 소리를 직접 듣는 것
이전 완성본: final\\이전_v3, 이전_v2, 이전_v1

──────── 아래는 v3 메모 ────────
'''
open(p,"w",encoding="utf-8",newline="\n").write(new+old)
