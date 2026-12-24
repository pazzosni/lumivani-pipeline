# 영상 하나를 0.5초 간격 프레임으로 (처음~끝 11장)
for f in "$@"; do b=$(basename $f .mp4); ffmpeg -y -loglevel error -i $f -vf "select='not(mod(n\,8))',scale=360:-1,tile=6x2" -frames:v 1 -fps_mode vfr -q:v 3 로그/프레임_$b.jpg & done; wait
