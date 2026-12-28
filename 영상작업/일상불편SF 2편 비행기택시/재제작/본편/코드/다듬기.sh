# 다듬기.sh 출력이름 질감영상 밑그림폴더 시작시각 부딪힘|- 세기 다가가기 : 고른빛 -> 손떨림 -> 두 검사 -> 펼친그림
A=/d/AI/ai-toolkit/env/python.exe; R="H:/LUMIVANI/영상작업/일상불편SF 1편 움직이는 도로/재제작"
[ -f _작업/폄/$1_g.mp4 ] && [ _작업/폄/$1_g.mp4 -nt $2 ] || $A -X utf8 코드/고른빛.py $2 $3 _작업/폄/$1_g.mp4 >/dev/null
$A -X utf8 코드/손흔들림2.py _작업/폄/$1_g.mp4 _작업/폄/$1.mp4 $4 $5 $6 $7 >/dev/null
echo "$1 $($A -X utf8 "$R/움직임검사.py" _작업/폄/$1.mp4 "0,81" 1|tail -1) / $($A -X utf8 "$R/끊김검사.py" _작업/폄/$1.mp4|tail -1)"
$A -X utf8 코드/strip.py _보류/s_$1.jpg 3 9 270 _작업/폄/$1.mp4
