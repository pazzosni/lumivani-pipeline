#!/bin/bash
# LUMIVANI PC <-> laptop sync (code: GitHub, media: Google Drive)
#   start of work : bash sync.sh start
#   end of work   : bash sync.sh end "what I did"
#   stop mid-work : bash sync.sh end "where I stopped" full   (also uploads _work, preview, delete)
# Google Drive keeps only the latest KEEP episode folders (+ shared files/folders).
KEEP=5
ROOT="$(cd "$(dirname "$0")" && pwd)"
MODE="$1"; MSG="${2:-work $(date +%m%d)}"; FULL="$3"

GD=""
for d in "/g/내 드라이브" "/g/My Drive"; do [ -d "$d" ] && GD="$d" && break; done
if [ -z "$GD" ]; then echo "[ERROR] Google Drive (G:) not found. Start the Google Drive app and try again."; exit 1; fi

LOCAL="$ROOT/영상작업"
CLOUD="$GD/LUMIVANI_sync/영상작업"
mkdir -p "$CLOUD"

# episode folders look like "12. title" -> print the newest KEEP of them in DIR
recent_eps() { ( cd "$1" && ls -d [0-9]*.\ * 2>/dev/null | sort -n | tail -n "$KEEP" ); }

# top-level items to sync from DIR: loose files, shared folders, newest episodes
targets() {
  ( cd "$1" && for x in * ; do
      [ -e "$x" ] || continue
      if [ -f "$x" ]; then echo "$x"
      elif [[ "$x" =~ ^[0-9]+\.\  ]]; then :          # episodes handled below
      elif [ "$x" != kokoro ]; then echo "$x"; fi
    done )
  recent_eps "$1"
}

# copy files that are new or newer from $1 to $2
#   normal : skip _work / preview / delete folders
#   full   : include them too (everything in progress)
#   code outside those folders is skipped (GitHub handles it); code inside them is copied (GitHub ignores it)
copy_newer() {
  local src="$1" dst="$2" full="$3" skip=""
  [ "$full" = full ] || skip="-o -name _work -o -name preview -o -name delete"
  targets "$src" | while IFS= read -r t; do
    ( cd "$src" && find "./$t" \( -name __pycache__ $skip \) -prune -o -type f ! -name '*.onnx' \
        \( ! \( -name '*.py' -o -name '*.bat' -o -name '*.sh' \) -o -path '*/_work/*' -o -path '*/preview/*' -o -path '*/delete/*' \) -print0 ) \
    | ( cd "$src" && xargs -0 -r cp -up --parents -t "$dst" )
  done
}

# remove episode folders from Google Drive that are older than the newest KEEP (PC copy stays)
prune_cloud() {
  local keep; keep="$(recent_eps "$LOCAL")"
  ( cd "$CLOUD" && ls -d [0-9]*.\ * 2>/dev/null ) | while IFS= read -r e; do
    grep -qxF "$e" <<< "$keep" || { echo "   drive cleanup: $e"; rm -rf "$CLOUD/$e"; }
  done
}

cd "$ROOT" || exit 1
case "$MODE" in
  start)
    echo "[1/2] code: GitHub -> here"; git pull || { echo "[ERROR] git pull failed - show this screen to Claude"; exit 1; }
    echo "[2/2] media: Google Drive -> here (newer files only)"; copy_newer "$CLOUD" "$LOCAL" full
    echo "[DONE] ready to work" ;;
  end)
    echo "[1/3] code: here -> GitHub"
    git add -A && { git diff --cached --quiet || git commit -q -m "$MSG"; } && git pull --no-rebase --no-edit -q && git push || { echo "[ERROR] git push failed - show this screen to Claude"; exit 1; }
    if [ "$FULL" = full ]; then echo "[2/3] media: here -> Google Drive (newest $KEEP episodes, FULL incl. _work/preview/delete)"; else echo "[2/3] media: here -> Google Drive (newest $KEEP episodes, newer files only)"; fi; copy_newer "$LOCAL" "$CLOUD" "$FULL"
    echo "[3/3] Google Drive cleanup (older episodes stay on this computer)"; prune_cloud
    echo "[DONE] wait until the Google Drive icon says upload finished before shutting down" ;;
  *) echo "usage: bash sync.sh start | bash sync.sh end \"what I did\" [full]" ;;
esac
