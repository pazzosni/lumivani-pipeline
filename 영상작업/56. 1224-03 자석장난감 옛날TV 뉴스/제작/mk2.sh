PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; F=../final/1224-03_final_v2.mp4; V3=$(grep -o 'v3_0[0-9]' cuts.json | head -1)
# 앵커 컷만 이어 붙인 확인용
f=""; n=0; for r in 0:0.98 1.52:3.27 4.767:5.967 18.4:20.3 22.267:23 33.133:37.733 37.733:39.4; do a=${r%:*}; z=${r#*:}; f="$f[0:v]trim=$a:$z,setpts=PTS-STARTPTS[v$n];[0:a]atrim=$a:$z,asetpts=PTS-STARTPTS[a$n];"; c="$c[v$n][a$n]"; n=$((n+1)); done
ffmpeg -y -v error -i $F -filter_complex "$f${c}concat=n=$n:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../final/1224-03_앵커싱크_확인.mp4 &
$PY -X utf8 contact.py $F ../final/1224-03_scenes_v2.jpg 6 0,0.7,1.15,1.4,2.4,3.0,4.4,5.2,7.6,8.8,12.6,13.6,15.8,18.2,18.7,20.0,21.8,22.5,24.3,26.0,26.9,28.5,30.8,33.4,34.45,36.5,37.9,38.8,39.2,39.76 &
$PY -X utf8 run.py strip.py v1_01 0 3.35 "" 6 & $PY -X utf8 run.py strip.py x_01:v2 4.7 6.03 "" 6 & $PY -X utf8 run.py strip.py $V3 18.4 20.35 "" 6 & $PY -X utf8 run.py strip.py x_01:v4 22.2 23.05 "" 6 & $PY -X utf8 run.py strip.py v5_01 33.1 37.75 "" 6 & $PY -X utf8 run.py strip.py x_01:v6 37.7 39.3 "" 6 & wait
$PY -X utf8 - $V3 <<'P'
import sys; from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('arialbd.ttf',30); L=[('v1_01','Do not let your child open that gift! / Good evening. It is...'),('x_01v2','Nearly seven thousand magnetic'),(sys.argv[1],'No injuries are reported so far.'),('x_01v4','So do this tonight.'),('v5_01','One missed gift... Save this. Share this...'),('x_01v6','Stay safe. Stay smart.')]
I=[(Image.open(f'preview/strip_{n}.jpg'),t) for n,t in L]; S=Image.new('RGB',(840,sum(i.height+50 for i,_ in I)),(16,16,20)); d=ImageDraw.Draw(S); y=0
for i,t in I: d.text((8,y+8),t,(255,226,70),f if d.textlength(t,f)<820 else ImageFont.truetype('arialbd.ttf',26)); S.paste(i,(0,y+50)); y+=i.height+50
S.save('../final/1224-03_sync.jpg',quality=88); print(S.size)
P
cp ../final/1224-03_mobile_v2.mp4 page3/video.mp4; cp ../final/1224-03_scenes_v2.jpg page3/scenes.jpg; cp ../final/1224-03_sync.jpg page3/sync.jpg; ls -la page3
