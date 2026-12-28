i=0; rm -f _build/st_*.jpg
for n in "$@"; do i=$((i+1)); ffmpeg -y -loglevel error -i 후보v2/$n.mp4 -vf "select='not(mod(n,10))',scale=230:-1,tile=9x1" -frames:v 1 -fps_mode passthrough _build/st_$i.jpg; done
ffmpeg -y -loglevel error -i _build/st_%d.jpg -vf "tile=1x$i" -frames:v 1 _build/st.jpg
