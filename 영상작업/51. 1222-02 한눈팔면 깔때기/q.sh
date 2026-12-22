# 한 줄로 차례대로: bash q.sh j3.json j4.json ... (묶음마다 ComfyUI 모델 메모리 비움)
P=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe
for j in "$@"; do curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free; $P -X utf8 img.py $j; echo "== $j"; done
