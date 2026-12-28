# 펴기.sh 이름들: 영상/이름.mp4 -> _작업/폄/이름_폄.mp4 (합격할 때까지 최대 3번) 그리고 두 검사
A=/d/AI/ai-toolkit/env/python.exe; R="H:/LUMIVANI/영상작업/일상불편SF 1편 움직이는 도로/재제작"; mkdir -p _작업/폄
for s in "$@"; do i=영상/$s.mp4; n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $i | tr -d ',\r')
for r in 1 2 3; do $A -X utf8 "$R/박자펴기.py" $i _작업/폄/${s}_$r.mp4 "0,$n" > /dev/null; i=_작업/폄/${s}_$r.mp4; m=$($A -X utf8 "$R/움직임검사.py" $i "0,$n" | tail -1); case "$m" in *불합격*) ;; *) break;; esac; done
cp $i _작업/폄/${s}_폄.mp4; echo "$s ${r}번 $m / $($A -X utf8 "$R/끊김검사.py" $i | tail -1)"; done
