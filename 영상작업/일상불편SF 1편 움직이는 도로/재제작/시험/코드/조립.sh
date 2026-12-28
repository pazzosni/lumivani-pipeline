#!/bin/bash
# bash 조립.sh 결과이름 영상1 영상2 ...   (영상 폴더의 이름, 확장자 없이). 81장을 30fps 그대로 잇는다. 속도 변경·보간·복제 없음
cd "$(dirname "$0")/.."; o="$1"; shift; in=(); f=""; n=0
for v in "$@"; do in+=(-i "영상/$v.mp4"); f+="[$n:v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,setsar=1,unsharp=3:3:0.3[v$n];"; n=$((n+1)); done
f+=$(for i in $(seq 0 $((n-1))); do echo -n "[v$i]"; done)"concat=n=$n:v=1:a=0[o]"
ffmpeg -v error -y "${in[@]}" -filter_complex "$f" -map "[o]" -r 30 -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart "$o.mp4"
ffmpeg -v error -y -i "$o.mp4" -vf scale=720:1280:flags=lanczos -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart "${o}_휴대폰용.mp4"
ls -l "$o"*.mp4
