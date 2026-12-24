#!/bin/bash
# LUMIVANI kit: code + materials (no videos) <-> private GitHub repo lumivani-kit
#   on the working PC : bash kit.sh up "what I did"
#   on another PC     : bash kit.sh down
#   see the list only : bash kit.sh list
# Videos, model files, previews, rejected images and API keys are never uploaded.
# Files are only added or updated. Nothing is deleted on either computer.
export LC_ALL=C.UTF-8 PATH="/usr/bin:$PATH"     # Git Bash tools first (Windows has its own find and sort)
FROM_EP=54                        # episode folders with this number or higher
LIMIT_MB=95                       # GitHub refuses files over 100 MB
KIT_URL="${KIT_URL:-https://github.com/pazzosni/lumivani-kit.git}"
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT" || exit 1
MODE="${1:-}"; MSG="${2:-work $(date +%m%d)}"
W=영상작업
stop() { echo "[ERROR] $* - show this screen to Claude"; exit 1; }

# The working PC already has the public code repo in .git, so the kit keeps its history in .git/lumivani-kit.
# On a PC that cloned the kit, .git is the kit itself.
if git config remote.origin.url 2>/dev/null | grep -q lumivani-pipeline; then KGIT="$ROOT/.git/lumivani-kit"; PUBLIC=1; else KGIT="$ROOT/.git"; PUBLIC=0; fi
k() { git --git-dir="$KGIT" --work-tree="$ROOT" -c core.quotepath=false -c core.longpaths=true -c core.safecrlf=false "$@"; }

is_work() {   # is this folder of 영상작업 part of the kit?
  if [[ "$1" =~ ^([0-9]+)\.\  ]]; then [ "${BASH_REMATCH[1]}" -ge "$FROM_EP" ]; return; fi
  case "$1" in __pycache__|delete|fonts|kokoro|채널*|캐릭터시트*|작업관련메모장|"SF시험 1223"*) return 1 ;; esac
}

work_files() {   # $1 = work folder
  # texts that can mention a candidate picture by name (logs do not count)
  local refs; refs="$(mktemp)"
  find "$1" \( -name '_build' -o -name '이전_*' -o -name '로그' \) -prune -o -type f \( -name '*.py' -o -name '*.json' -o -name '*.txt' \) ! -name '기록*.txt' ! -name '*log*' -size -500k -exec cat {} + > "$refs"
  find "$1" \( -name __pycache__ -o -name 'preview*' -o -name delete -o -name 'page[0-9_]*' -o -name _작업 -o -name _work -o -name _chk -o -name '이전_*' -o -name 'edge_*' -o -name .git \) -prune -o -type f -print0 |
  while IFS= read -r -d '' f; do
    case "$f" in
      */_build/*/*) continue ;;
      */_build/*) [[ "${f##*/}" =~ ^l[0-9]+\.wav$ ]] || continue ;;             # voice lines only
      */final/*) case "$f" in *.txt|*thumb*.jpg|*thumb*.png) ;; *) continue ;; esac ;;
      */후보*/*.png|*/후보*/*.jpg) s="${f##*/}"; grep -qF -- "${s%.*}" "$refs" || continue ;;   # only pictures the scripts use
    esac
    printf '%s\0' "$f"
  done
  rm -f "$refs"
}

all_files() {
  local d
  find kit.sh CLAUDE.md README.md sync.sh .gitignore .gitattributes kit comfyui "$W/fonts" "$W/캐릭터시트" -name __pycache__ -prune -o -type f -print0 2>/dev/null
  find "$W" -maxdepth 1 -type f \( -name '*.py' -o -name '*.md' -o -name '*.txt' -o -name 'mixkit-*.mp3' \) ! -name 'comfy_log*' -print0
  find "$W"/캐릭터시트_v2_로컬* -maxdepth 1 -type f \( -name '*_sheet_v2.png' -o -name '*.txt' \) -print0 2>/dev/null
  find "$W"/44.\ * -maxdepth 1 -type f -name '*_sheet_*_real.png' -print0 2>/dev/null          # default sheets of comfyui/gen.py
  find "$W"/46.\ * -maxdepth 1 -type f -name 'make_hook_*.py' -print0 2>/dev/null              # frame smoothing example
  find "$W"/51.\ * -maxdepth 1 -type f \( -name '*.py' -o -name 'v.json' \) -print0 2>/dev/null # fast motion tools
  for d in "$W"/*/; do d="${d%/}"; is_work "${d##*/}" && work_files "$d"; done
}

selected() {   # final filter for every file
  all_files | while IFS= read -r -d '' f; do
    case "${f,,}" in *.mp4|*.mov|*.webm|*.mkv|*.avi|*.m4v|*.onnx|*.safetensors|*.pyc|*.zip|*.log|*.mbtree|*/.env*|.env*|*'/~$'*) continue ;; esac
    printf '%s\0' "$f"
  done | xargs -0 -r stat --printf='%s %n\0' -- | while IFS= read -r -d '' f; do
    if [ "${f%% *}" -gt $((LIMIT_MB*1024*1024)) ]; then echo "   [skip, over ${LIMIT_MB} MB] ${f#* }" >&2; continue; fi
    printf '%s\0' "${f#* }"
  done | sort -zu
}

KEYS='gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|(^|[^A-Za-z0-9])sk-[A-Za-z0-9_-]{30,}|AIza[A-Za-z0-9_-]{35}|hf_[A-Za-z0-9]{30,}|apify_api_[A-Za-z0-9]{30,}|xox[abp]-[A-Za-z0-9-]{20,}|BEGIN [A-Z ]*PRIVATE KEY'
no_keys() {   # file list on stdin; fails if an API key is inside
  local bad; bad="$(xargs -0 -r grep -IlE -e "$KEYS" -- 2>/dev/null)"
  [ -z "$bad" ] || { echo "[STOP] these files look like they contain a password or API key. Nothing was uploaded:"; echo "$bad"; return 1; }
}

prepare() {
  [ -f "$KGIT/HEAD" ] && return
  [ "$PUBLIC" = 1 ] || stop "this folder is not a git clone"
  git --git-dir="$KGIT" init -q || stop "could not create the kit history"
  k symbolic-ref HEAD refs/heads/main; k config core.bare false; k config core.autocrlf false
  k config user.name "$(git config user.name)"; k config user.email "$(git config user.email)"
  k remote add origin "$KIT_URL"
}
merge_remote() {   # get what the other PC uploaded
  k fetch -q origin || stop "could not open $KIT_URL. First time: make an empty PRIVATE repository named lumivani-kit at https://github.com/new (no README), then run this again"
  k rev-parse -q --verify origin/main >/dev/null || return 0
  if ! k rev-parse -q --verify HEAD >/dev/null; then   # first time in a folder that already has LUMIVANI files
    local old="$KGIT/backup_$(date +%m%d_%H%M%S)" list; list="$(mktemp)"
    k reset -q origin/main; k diff --name-only -z --diff-filter=MT > "$list"
    if [ -s "$list" ]; then mkdir -p "$old" && xargs -0 cp -p --parents -t "$old" -- < "$list" || stop "could not back up the old files"; echo "   $(tr -cd '\0' < "$list" | wc -c) older files of this PC were kept in $old"; fi
    rm -f "$list"; k checkout -q -f HEAD -- . || stop "could not write the files"; return 0
  fi
  k merge -q --no-edit origin/main || { k merge --abort 2>/dev/null; stop "the same file was changed on both computers (nothing was overwritten)"; }
}

case "$MODE" in
  list) selected | tr '\0' '\n' ;;
  up)
    [ -n "$(git config user.name)" ] && [ -n "$(git config user.email)" ] || stop "git does not know your name and e-mail yet (git config --global user.name / user.email, same e-mail as GitHub)"
    prepare; L="$(mktemp)"; selected > "$L"
    no_keys < "$L" || exit 1
    if ! k rev-parse -q --verify HEAD >/dev/null; then k fetch -q origin 2>/dev/null; k rev-parse -q --verify origin/main >/dev/null && stop "the kit already has files from another PC. Run first: bash kit.sh down"; fi
    if [ "$PUBLIC" = 1 ]; then
      echo "[1/3] code -> public repo (lumivani-pipeline)"
      git add -A && git diff --cached --name-only -z --diff-filter=d | no_keys || { git reset -q; exit 1; }
      { git diff --cached --quiet || git commit -q -m "$MSG"; } && git pull --no-rebase --no-edit -q && git push -q || stop "public push failed"
    fi
    echo "[2/3] code + materials -> private repo (lumivani-kit)"
    k --literal-pathspecs add -f --pathspec-from-file="$L" --pathspec-file-nul || stop "git add failed"
    k diff --cached --quiet || k commit -q -m "$MSG" || stop "commit failed"
    merge_remote; k push -q -u origin HEAD:main || stop "push to lumivani-kit failed"
    echo "[3/3] check"
    echo "   files: $(tr -cd '\0' < "$L" | wc -c), size: $(xargs -0 stat -c %s < "$L" | awk '{s+=$1} END {printf "%.0f MB", s/1048576}'), history: $(du -sm "$KGIT" | cut -f1) MB (keep under 1000 MB)"
    echo "   videos inside: $(k ls-files | grep -ciE '\.(mp4|mov|webm|mkv|avi|m4v)$')"
    rm -f "$L"; echo "[DONE] uploaded" ;;
  down)
    prepare; merge_remote; echo "[DONE] latest code and materials are here"
    [ "$PUBLIC" = 1 ] || bash "$ROOT/kit/setup.sh" ;;
  *) echo 'usage: bash kit.sh up "what I did" | bash kit.sh down | bash kit.sh list' ;;
esac; exit   # same line: this file may be replaced while it runs
