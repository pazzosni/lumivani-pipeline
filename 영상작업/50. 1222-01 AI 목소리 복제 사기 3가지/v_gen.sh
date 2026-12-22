cd "/h/LUMIVANI/영상작업/50. 1222-01 AI 목소리 복제 사기 3가지"
P=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; O="H:\\LUMIVANI\\영상작업\\50. 1222-01 AI 목소리 복제 사기 3가지\\후보v2"
export WAN_NEG="眯眼，半闭的眼睛，小眼睛，眼皮下垂，困倦的眼神，眨眼，写实动物，眼睛变小，说话，张大嘴，露出牙齿，大笑，龅牙，转身，背对镜头，低头，侧脸，跳起来，运动模糊，单眼眨眼，闭一只眼，五官变形，脸部扭曲，人类手指，多余的尾巴，多余的爪子，文字，字母"
F=${F:-1222-01_영상프롬프트.txt}; N=${N:-1}
for c in ${CUTS:-hA:49 hB:65 nope:33 n1:49 n2:81 t1a:33 t1b:25 t2a:37 t2b:49 t3a:33 t3b:21 cta:65}; do
  $P -X utf8 /h/LUMIVANI/comfyui/gen.py $F --ep v --out "$O" -n $N --frames ${c#*:} --quality --vlora lumivani_wan_v2_s1500 --cuts ${c%%:*}
done
