#!/bin/bash
# Prepare another Windows PC so the LUMIVANI scripts run unchanged (Git Bash).
#   bash kit/setup.sh            folders, python packages, voice model, check
#   bash kit/setup.sh --models   also download the image/video models (big, needs an NVIDIA card)
# Safe to run again. Run it again after a reboot if H: or D: disappeared.
export LC_ALL=C.UTF-8 PYTHONUTF8=1 PATH="/usr/bin:$PATH"
command -v cygpath >/dev/null || { echo "[ERROR] open Git Bash and run this there"; exit 1; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"; cd "$HERE" || exit 1
OK=0; BAD=(); ok() { echo "  [OK]   $*"; }; no() { echo "  [NEED] $*"; BAD+=("$*"); }
win() { cygpath -w "$1"; }

echo "[1/5] folders (scripts expect H:\\LUMIVANI and D:\\AI)"
drive() {   # make drive $1 from folder C:\LUMIVANI_$1 when this PC has no such drive
  [ -d "/$1/" ] && return
  mkdir -p "/c/LUMIVANI_${1^^}"; MSYS_NO_PATHCONV=1 subst "${1^^}:" "C:\\LUMIVANI_${1^^}" >/dev/null
}
drive h; drive d
for x in h d; do mkdir -p "/$x/AI" 2>/dev/null; [ -w "/$x/AI" ] || no "drive ${x^^}: cannot be used (is it a DVD or card reader? give that one another letter in Disk Management)"; done
if [ ! -e /h/LUMIVANI ]; then MSYS_NO_PATHCONV=1 cmd /c mklink /J "H:\\LUMIVANI" "$(win "$HERE")" >/dev/null; fi
t="kit/.here_$$"; : > "$t"
if [ -e "/h/LUMIVANI/$t" ]; then ok "H:\\LUMIVANI -> $(win "$HERE")"; else no "H:\\LUMIVANI is a different folder. The scripts would use that one. Rename it or use it instead of this folder"; fi
rm -f "$t"; mkdir -p /h/AI/output /d/AI 2>/dev/null

echo "[2/5] python"
COMFY=/d/AI/ComfyUI_windows_portable; PY="$COMFY/python_embeded/python.exe"
if [ ! -x "$PY" ]; then PY="$(py -3.13 -c "import sys; print(sys.executable)" 2>/dev/null | tr -d '\r')"; [ -n "$PY" ] && PY="$(cygpath -u "$PY")" || PY="$(command -v python || true)"; case "$PY" in *WindowsApps*) PY="" ;; esac; fi
[ -n "$PY" ] && ! "$PY" -c "import sys; sys.exit(sys.version_info[:2] != (3, 13))" 2>/dev/null && PY=""   # the voice packages need 3.13
if [ -z "$PY" ]; then no "Python 3.13 (winget install Python.Python.3.13), then run this again"
else
  ok "$("$PY" -V 2>&1): $(win "$PY")"
  T="$(win "$HERE/tools/kokoro_py")"
  chk() { "$PY" -c "import sys; sys.path.insert(0, sys.argv[1]); import $1" "$T" >/dev/null 2>&1; }
  chk "kokoro_onnx, soundfile, numpy" || { echo "  installing voice packages..."; "$PY" -m pip install -q --no-warn-script-location --upgrade --target "$T" -r kit/requirements_voice.txt; }
  chk "PIL, scipy, cv2" || { echo "  installing picture packages..."; "$PY" -m pip install -q --no-warn-script-location --target "$T" pillow scipy opencv-python-headless; }
  if chk "kokoro_onnx, soundfile, numpy, PIL, scipy, cv2"; then ok "packages"; else no "python packages did not install"; fi
fi
[ -x "$COMFY/python_embeded/python.exe" ] && ok "ComfyUI" || no "ComfyUI portable in D:\\AI\\ComfyUI_windows_portable (only for new pictures and clips, see kit/모델목록.txt)"
[ -d "$COMFY" ] && [ ! -e "$COMFY/run_lumivani.bat" ] && [ -e kit/run_lumivani.bat ] && cp kit/run_lumivani.bat "$COMFY/"

[ -d tools/kokoro_py ] && echo '*' > tools/kokoro_py/.gitignore   # installed packages: git must never see them

echo "[3/5] voice model"
get() {   # url file sha256
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status; then ok "${2##*/}"; return; fi
  echo "  downloading ${2##*/}..."; curl -fL --retry 3 -# -o "$2.part" "$1" && echo "$3  $2.part" | sha256sum -c --status && mv "$2.part" "$2" && ok "${2##*/}" || no "${2##*/} download failed or is damaged ($1)"
}
mkdir -p 영상작업/kokoro
while read -r sha name url; do [ -n "$url" ] && get "$url" "영상작업/kokoro/$name" "$sha"; done < <(tr -d '\r' < kit/voice_model.txt | grep -v '^#')

echo "[4/5] programs"
command -v ffmpeg >/dev/null && ok ffmpeg || no "ffmpeg (winget install Gyan.FFmpeg, then open a new Git Bash)"
[ -e "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" ] && ok "Microsoft Edge" || no "Microsoft Edge in C:\\Program Files (x86) (used to draw icons)"
gpu="$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null | head -1)"; [ -n "$gpu" ] && ok "graphics card: $gpu" || echo "  [INFO] no NVIDIA card: new clips cannot be made on this PC"

echo "[5/5] image/video models"
if [ -n "$PY" ]; then [ "${1:-}" = --models ] && "$PY" -X utf8 kit/models.py get || "$PY" -X utf8 kit/models.py check; fi
# folders the scripts write to (git does not keep empty folders)
for d in 영상작업/*/제작; do [ -d "$d" ] && mkdir -p "$d/_build" "$d/preview" "$d/후보" "$d/../final"; done
echo; if [ ${#BAD[@]} = 0 ]; then echo "[DONE] ready"; else echo "[DONE] still needed:"; printf '  - %s\n' "${BAD[@]}"; fi
