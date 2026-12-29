#!/bin/bash
# LUMIVANI kit: code + materials (no videos) <-> private GitHub repo lumivani-kit
#   on the working PC : bash kit.sh up "what I did"
#   on another PC     : bash kit.sh down
#   see the list only : bash kit.sh list
# Videos, model files, previews, rejected images, rendered frames and API keys are never uploaded.
# New files go up in parts of about 100 MB. If the connection breaks, run the same command again: it continues.
# Files are only added or updated. Nothing is deleted on either computer.
export LC_ALL=C.UTF-8 PATH="/usr/bin:$PATH"     # Git Bash tools first (Windows has its own find and sort)
FROM_EP=54                        # episode folders with this number or higher
LIMIT_MB=95                       # GitHub refuses files over 100 MB
PART_MB="${PART_MB:-100}"                       # size of one upload part
ASK_MB="${ASK_MB:-300}"                        # more new data than this: show the biggest folders first
MAX_MB="${MAX_MB:-1000}"                       # the whole kit must stay under this
KIT_URL="${KIT_URL:-https://github.com/pazzosni/lumivani-kit.git}"
ROOT="${KIT_ROOT:-$(cd "$(dirname "$0")" && pwd)}"; cd "$ROOT" || exit 1
MODE="${1:-}"; MSG="${2:-work $(date +%m%d)}"
W=영상작업
stop() { echo "[ERROR] $* - show this screen to Claude"; exit 1; }

# The working PC already has the public code repo in .git, so the kit keeps its history in .git/lumivani-kit.
# On a PC that cloned the kit, .git is the kit itself.
if git config remote.origin.url 2>/dev/null | grep -q lumivani-pipeline; then KGIT="$ROOT/.git/lumivani-kit"; PUBLIC=1; else KGIT="$ROOT/.git"; PUBLIC=0; fi
k() { git --git-dir="$KGIT" --work-tree="$ROOT" -c core.quotepath=false -c core.longpaths=true -c core.safecrlf=false -c gc.auto=0 "$@"; }
pub() { git -c core.safecrlf=false "$@"; }     # no "LF will be replaced" warnings

is_work() {   # is this folder of 영상작업 part of the kit?
  if [[ "$1" =~ ^([0-9]+)\.\  ]]; then [ "${BASH_REMATCH[1]}" -ge "$FROM_EP" ]; return; fi
  case "$1" in __pycache__|delete|fonts|kokoro|채널*|캐릭터시트*|작업관련메모장|"SF시험 1223"*) return 1 ;; esac
}

# Which files of a work folder can be made again, so they stay here:
#   - rendered frames: 24 or more pictures in a row in one folder (0001.png 0002.png ...), and numbered exr/npz/npy.
#     Pictures with a 4 digit number are frames too
#   - pictures and sounds in scratch folders (_작업 _보류 로그 확인 ...). Scripts and texts in them are kept
#   - numbered candidates (name_01.png) and pictures in 후보 folders that no script or text mentions by name
#   - contact sheets (점검 비교 확인 펼친그림 ...)
#   - older versions: 그림 and 재료 next to a 재제작 folder, 시험 next to 본편, and candidates of 시험12 when there is a 시험14
#     (kept if a newer script opens them by 시험12/folder/name)
PICK='
function base(p) { sub(/.*\//, "", p); return p }
function dir(p) { sub(/\/[^\/]*$/, "", p); return p }
{ p = $0; P[++N] = p; b = base(p); e = ""; s = b
  if (match(b, /\.[^.]*$/)) { e = tolower(substr(b, RSTART + 1)); s = substr(b, 1, RSTART - 1) }
  E[N] = e; ST[N] = s; pic[N] = (e ~ /^(png|jpg|jpeg|webp|exr)$/)
  if (match(p, /\/재제작\//)) remade[substr(p, 1, RSTART)] = 1
  if (match(p, /\/본편\//)) main_[substr(p, 1, RSTART)] = 1
  if (match(p, /\/시험[0-9]+[^\/]*\//)) { ro[N] = RSTART; rn[N] = substr(p, RSTART + 3) + 0; q = substr(p, 1, RSTART); if (rn[N] > top[q]) top[q] = rn[N] }
  if ((pic[N] || e ~ /^np[yz]$/) && s ~ /^(f_?|frame_?)?[0-9]+$/) {
    num = s; gsub(/[^0-9]/, "", num); d = dir(p); isnum[N] = 1
    if (!((d, num + 0) in seen)) { seen[d, num + 0] = 1; cnt[d]++ } } }
END {
  for (k in seen) { split(k, a, SUBSEP); if ((a[1], a[2] + 1) in seen) run[a[1]]++ }
  RS = "\n"; while (mode == "pick" && (getline line < used) > 0) U[line] = 1
  for (n = 1; n <= N; n++) { p = P[n]; d = dir(p); b = base(p); e = E[n]
    if (p ~ /\/_build\//) { if (p !~ /\/_build\/l[0-9]+\.wav$/) continue }          # voice lines only
    else if (p ~ /\/final\//) { if (e != "txt" && !(b ~ /thumb/ && pic[n])) continue }
    else if (isnum[n] && (e ~ /^(exr|npy|npz)$/ || (cnt[d] >= 24 && run[d] >= cnt[d] * .8) || ST[n] ~ /[0-9][0-9][0-9][0-9]$/)) continue
    else if (e !~ /^(py|js|sh|bat|json|jsonl|txt|md|csv)$/ && d "/" ~ /\/(_작업[^\/]*|_work[^\/]*|_chk|_보류|_보기|로그[^\/]*|확인|smoke|[^\/]*_제외)\//) continue
    else if (pic[n] && b ~ /^(점검|확인|비교|펼친|펼침|smk[0-9])|(점검|모음|비교|미리보기|확인판)(_|\.)/) continue
    else if (pic[n] && match(p, /\/(그림|재료)\//) && (substr(p, 1, RSTART) in remade)) continue
    else if (pic[n] && match(p, /\/시험\//) && (substr(p, 1, RSTART) in main_)) continue
    else if (pic[n] && (d "/" ~ /\/후보[^\/]*\// || ST[n] ~ /_[0-9][0-9](_[^\/]*)?$/)) {
      w = ST[n]; if (ro[n] && rn[n] < top[substr(p, 1, ro[n])]) w = substr(d, ro[n] + 1) "/" w     # older round: needs folder/name
      if (mode == "ask") { print w; continue }
      if (!(w in U)) continue }
    if (mode == "pick") printf "%s%c", p, 0 } }'

work_files() {   # $1 = work folder
  local t; t="$(mktemp -d)"
  # texts that can mention a candidate picture by name (logs and scripts that try or compare every candidate do not count)
  find "$1" \( -name '_build' -o -name '이전_*' -o -name '로그*' -o -name __pycache__ -o -name 'edge_*' \) -prune -o -type f \( -name '*.py' -o -name '*.json' -o -name '*.txt' \) ! -name '기록*.txt' ! -name '*log*' ! -name '비교*' ! -name '모아보기*' ! -name '합치기*' -size -500k -exec cat {} + > "$t/refs"
  find "$1" \( -name __pycache__ -o -name 'preview*' -o -name delete -o -name 'page[0-9_]*' -o -name '이전_*' -o -name 'edge_*' -o -name .git \) -prune -o -type f -print0 > "$t/all"
  gawk -v RS='\0' -v mode=ask "$PICK" "$t/all" | sort -u > "$t/ask"; : > "$t/used"
  [ -s "$t/ask" ] && LC_ALL=C grep -aoFf "$t/ask" "$t/refs" | sort -u > "$t/used"
  gawk -v RS='\0' -v mode=pick -v used="$t/used" "$PICK" "$t/all"
  rm -rf "$t"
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
  done | xargs -0 -r stat --printf='%s\t%n\0' -- | gawk -v RS='\0' -v m="$LIMIT_MB" '{ i = index($0, "\t"); p = substr($0, i + 1)
    if ($0 + 0 > m * 1048576) print "   [skip, over " m " MB] " p > "/dev/stderr"; else printf "%s%c", p, 0 }' | sort -zu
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

new_files() {   # of the list $1: files the kit does not have yet or that changed -> size<TAB>name
  { k ls-files -z | sort -z > "$T/have"; k diff --name-only -z --diff-filter=MT | sort -z > "$T/changed"
    comm -z -23 "$1" "$T/have"; comm -z -12 "$1" "$T/changed"; } | xargs -0 -r stat --printf='%s\t%n\0' -- 2>/dev/null
}
commit_list() {   # $1 = file list, $2 = message
  k --literal-pathspecs add -f --pathspec-from-file="$1" --pathspec-file-nul || stop "git add failed"
  k diff --cached --quiet || k commit -q -m "$2" || stop "commit failed"
}
push_kit() {
  local s
  for s in ${WAITS:-5 15 30} end; do
    k push -q -u origin HEAD:main && return
    [ "$s" = end ] || { echo "   upload failed, trying again in $s seconds"; sleep "$s"; }
  done
  stop "push to lumivani-kit failed. What was already sent is safe: run the same command again to continue"
}
start_from_remote() {   # stand on what the private repo has; the files of this PC are not touched
  local base old
  k fetch -q origin || stop "could not open $KIT_URL. First time: make an empty PRIVATE repository named lumivani-kit at https://github.com/new (no README), then run this again"
  k rev-parse -q --verify origin/main >/dev/null || { k rev-parse -q --verify HEAD >/dev/null && { k update-ref "refs/old/$(date +%Y%m%d_%H%M%S)" HEAD; k update-ref -d HEAD; k read-tree --empty; }; return 0; }
  k rev-parse -q --verify HEAD >/dev/null || stop "the kit already has files from another PC. Run first: bash kit.sh down"
  base="$(k merge-base HEAD origin/main)" || stop "the history of this PC and the private repo do not match"
  if [ "$(k rev-parse HEAD)" != "$base" ]; then   # commits that never arrived: take them back and send them in parts
    old="refs/old/$(date +%Y%m%d_%H%M%S)"; k update-ref "$old" HEAD
    echo "   $(k rev-list --count "$base..HEAD") commits had not been uploaded. Sending them again in parts (old ones kept on this PC as $old)"
    k reset -q --soft "$base" || stop "could not take back the old commits"
  fi
  k read-tree "$base" || stop "could not read the file list"; k update-index -q --refresh >/dev/null
  [ "$(k rev-parse origin/main)" = "$base" ] && return
  # the other PC uploaded something: commit our side of those same files first, then join
  k diff --name-only -z "$base" origin/main | sort -z > "$T/theirs"
  new_files "$T/list" | cut -z -f2- | sort -z | comm -z -12 - "$T/theirs" > "$T/both"
  [ -s "$T/both" ] && commit_list "$T/both" "$MSG"
  merge_remote
}
upload_parts() {
  local mb have n i
  new_files "$T/list" > "$T/raw"
  # the same content is stored only once, so copies count as 0
  { k rev-parse -q --verify HEAD >/dev/null && k ls-tree -r HEAD | cut -d' ' -f3 | cut -f1; } > "$T/seen"
  cut -z -f2- "$T/raw" | tr '\0' '\n' | k hash-object --stdin-paths > "$T/hash" || stop "could not read the files"
  gawk -v h="$T/hash" -v seen="$T/seen" 'BEGIN { while ((getline x < seen) > 0) S[x] = 1; while ((getline x < h) > 0) H[++m] = x; RS = "\\0" }
    { x = H[NR]; z = (x in S) ? 0 : $0 + 0; S[x] = 1; printf "%d%s%c", z, substr($0, index($0, "\t")), 0 }' "$T/raw" > "$T/new"
  mb="$(gawk -v RS='\0' '{ s += $0 + 0 } END { printf "%d", s / 1048576 }' "$T/new")"
  have=0; k rev-parse -q --verify HEAD >/dev/null && have=$(( $(k rev-list --objects --disk-usage HEAD) / 1048576 ))
  echo "   new or changed: $(tr -cd '\0' < "$T/new" | wc -c) files, $mb MB"
  if [ "$mb" -gt "$ASK_MB" ] || [ $((mb + have)) -gt "$MAX_MB" ]; then
    echo "   That is a lot. Biggest folders:"
    gawk -v RS='\0' '{ i = index($0, "\t"); p = substr($0, i + 1); n = split(p, a, "/"); q = a[1]; for (j = 2; j < n && j <= 5; j++) q = q "/" a[j]; s[q] += $0 + 0; c[q]++ }
      END { for (q in s) printf "%7.0f MB %5d files  %s\n", s[q] / 1048576, c[q], q }' "$T/new" | sort -rn | head -12
    [ $((mb + have)) -le "$MAX_MB" ] || stop "the kit would grow to $((mb + have)) MB (limit $MAX_MB MB). Nothing was sent to lumivani-kit"
    if [ -t 0 ]; then read -r -p "   Upload all this? Enter = yes, n = stop: " i; [[ "$i" == [nN]* ]] && { echo "[STOP] nothing was sent to lumivani-kit"; exit 1; }; fi
  fi
  n="$(gawk -v RS='\0' -v m="$PART_MB" -v o="$T/part" 'BEGIN { n = 1 } { z = $0 + 0; if (s && s + z > m * 1048576) { n++; s = 0 } s += z; printf "%s%c", substr($0, index($0, "\t") + 1), 0 > (o n) } END { print (NR ? n : 0) }' "$T/new")"
  for ((i = 1; i <= n; i++)); do
    [ "$n" = 1 ] || echo "   part $i of $n"
    if [ "$n" = 1 ]; then commit_list "$T/part$i" "$MSG"; else commit_list "$T/part$i" "$MSG ($i/$n)"; fi
    push_kit
  done
  if k rev-parse -q --verify HEAD >/dev/null && [ "$(k rev-parse HEAD)" != "$(k rev-parse -q --verify origin/main)" ]; then push_kit; fi   # only a join with the other PC
}

case "$MODE" in
  list) selected | tr '\0' '\n' ;;
  up)
    [ -n "$(git config user.name)" ] && [ -n "$(git config user.email)" ] || stop "git does not know your name and e-mail yet (git config --global user.name / user.email, same e-mail as GitHub)"
    prepare; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; L="$T/list"; echo "[0/3] choosing files"; selected > "$L"
    no_keys < "$L" || exit 1
    if [ "$PUBLIC" = 1 ]; then
      echo "[1/3] code -> public repo (lumivani-pipeline)"
      pub add -A && git diff --cached --name-only -z --diff-filter=d | no_keys || { git reset -q; exit 1; }
      { git diff --cached --quiet || pub commit -q -m "$MSG"; } && pub pull --no-rebase --no-edit -q && git push -q || stop "public push failed"
    fi
    echo "[2/3] code + materials -> private repo (lumivani-kit)"
    start_from_remote; upload_parts
    echo "[3/3] check"
    echo "   files: $(tr -cd '\0' < "$L" | wc -c), size: $(xargs -0 stat -c %s < "$L" | awk '{s+=$1} END {printf "%.0f MB", s/1048576}'), history: $(( $(k rev-list --objects --disk-usage HEAD) / 1048576 )) MB (keep under $MAX_MB MB)"
    echo "   videos inside: $(k ls-files | grep -ciE '\.(mp4|mov|webm|mkv|avi|m4v)$')"
    [ "$(k rev-parse HEAD)" = "$(k ls-remote origin refs/heads/main | cut -f1)" ] || stop "the private repo does not have the last upload"
    echo "[DONE] uploaded" ;;
  down)
    prepare; merge_remote; echo "[DONE] latest code and materials are here"
    [ "$PUBLIC" = 1 ] || bash "$ROOT/kit/setup.sh" ;;
  *) echo 'usage: bash kit.sh up "what I did" | bash kit.sh down | bash kit.sh list' ;;
esac; exit   # same line: this file may be replaced while it runs
