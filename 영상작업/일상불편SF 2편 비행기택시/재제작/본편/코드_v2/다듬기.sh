# 다듬기.sh 컷 질감영상 밑그림폴더 시작시각 부딪힘|- 세기 다가가기 [색세기 따뜻함] : 고른빛 -> 자리맞춤 -> 색 -> 손떨림 -> 두 검사
A=/d/AI/ai-toolkit/env/python.exe; R="H:/LUMIVANI/영상작업/일상불편SF 1편 움직이는 도로/재제작"; D=_작업_v2/폄
[ -f $D/c$1_g.mp4 ] && [ $D/c$1_g.mp4 -nt $2 ] || $A -X utf8 코드_v2/고른빛.py $2 $3 $D/c$1_g.mp4
[ -f $D/c$1_j.mp4 ] && [ $D/c$1_j.mp4 -nt $D/c$1_g.mp4 ] || $A -X utf8 코드_v2/자리맞춤.py $D/c$1_g.mp4 $3 $D/c$1_j.mp4 .15
$A -X utf8 코드_v2/색.py $D/c$1_j.mp4 $D/c$1_c.mp4 ${8:-1} ${9:-1}
$A -X utf8 코드_v2/손흔들림2.py $D/c$1_c.mp4 $D/c$1.mp4 $4 $5 $6 $7
echo "$1 $($A -X utf8 "$R/움직임검사.py" $D/c$1.mp4 "0,81" 1|tail -1) / $($A -X utf8 "$R/끊김검사.py" $D/c$1.mp4|tail -1)"
