# face.sh 파일들... → _build/rev/fc_<이름>.jpg (0.25초, 한 줄 10장씩, 위 60%만 확대)
for f in "$@"; do n=$(basename "$f" .mp4); ffmpeg -v error -y -i "$f" -vf "fps=4,crop=720:780:0:240,scale=180:195,tile=10x2" -frames:v 1 "_build/rev/fc_$n.jpg"; done
