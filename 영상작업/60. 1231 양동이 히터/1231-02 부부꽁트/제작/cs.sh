# 클립 훑어보기: cs.sh 출력 이름...
o=$1; shift; a=""; n=0; f=""
for x in "$@"; do ffmpeg -y -v error -i 후보영상_v2/$x.mp4 -vf "select='not(mod(n,4))',scale=175:-1,tile=11x1" -frames:v 1 preview/_$n.png; a="$a -i preview/_$n.png"; f="$f[$n]"; n=$((n+1)); done
[ $n -gt 1 ] && ffmpeg -y -v error $a -filter_complex "${f}vstack=$n" -frames:v 1 preview/$o.jpg || ffmpeg -y -v error $a preview/$o.jpg; rm -f preview/_*.png
