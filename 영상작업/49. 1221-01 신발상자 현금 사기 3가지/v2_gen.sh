cd "/h/LUMIVANI/영상작업/49. 1221-01 신발상자 현금 사기 3가지"
P=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; O="H:\\LUMIVANI\\영상작업\\49. 1221-01 신발상자 현금 사기 3가지\\후보v2"
export WAN_NEG="眯眼，半闭的眼睛，小眼睛，眼皮下垂，困倦的眼神，眨眼，写实动物，眼睛变小，说话，张大嘴，露出牙齿，大笑，龅牙，转身，背对镜头，低头，侧脸，跳起来，运动模糊，单眼眨眼，闭一只眼，五官变形，脸部扭曲"
F=${F:-1221-01_v2_영상프롬프트.txt}; N=${N:-1}
for c in ${CUTS:-n1:49 n2:81 t1a:65 t1b:33 t2a:49 t2b:65 t3a:49 t3b:65 cta:81}; do
  $P -X utf8 /h/LUMIVANI/comfyui/gen.py $F --ep v2 --out "$O" -n $N --frames ${c#*:} --quality --cuts ${c%%:*}
done
