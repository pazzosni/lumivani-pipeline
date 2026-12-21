# nextstart.sh 앞클립.mp4 이름 "추가설명" → 그림후보v5/1218-01_<이름>_0N.png 3장 + _build/rev/ns_<이름>.jpg (원본 끝프레임 + 3장)
P=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe
ffmpeg -v error -y -sseof -0.1 -i "$1" -update 1 -frames:v 1 "그림후보v5/last_$2.png"
$P -X utf8 'H:\LUMIVANI\comfyui\fixface.py' "그림후보v5/last_$2.png" 그림후보v5 "1218-01_$2" -n 3 --extra "$3" 2>&1 | grep 완료
$P -X utf8 -c "
from PIL import Image; import glob
fs=['그림후보v5/last_$2.png']+sorted(glob.glob('그림후보v5/1218-01_$2_0*.png'))[-3:]; out=Image.new('RGB',(len(fs)*360,640))
for i,f in enumerate(fs): out.paste(Image.open(f).convert('RGB').resize((360,640)),(i*360,0))
out.save('_build/rev/ns_$2.jpg')"
