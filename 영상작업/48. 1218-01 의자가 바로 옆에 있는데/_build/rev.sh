# rev.sh 파일들… → _build/rev/이름.jpg (0.125초 간격, 14칸×3줄)
for f in "$@"; do n=$(basename "$f" .mp4); ffmpeg -v error -y -i "$f" -vf "fps=8,scale=120:-1,tile=14x3:padding=2" -frames:v 1 "_build/rev/$n.jpg"; done
