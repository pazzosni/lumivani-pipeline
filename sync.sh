#!/bin/bash
# LUMIVANI PC <-> laptop sync (code: GitHub, other files except videos and images: Google Drive)
#   start of work : bash sync.sh start
#   end of work   : bash sync.sh end "what I did"
# Google Drive gets everything GitHub does not: all folders and loose files in LUMIVANI,
# but only the latest KEEP episode folders of 영상작업 (Drive space is limited).
# Videos (mp4 mov webm mkv avi m4v) and images (jpg jpeg png webp gif heic bmp tif tiff) are NOT synced in either direction, to save Drive space.
# Never copied: LOCAL folder (photos, this PC only), root *.zip backups, kokoro models (*.onnx), __pycache__, .env (API keys).
KEEP=5
ROOT="$(cd "$(dirname "$0")" && pwd)"
MODE="$1"; MSG="${2:-work $(date +%m%d)}"

GD=""
for d in "/g/내 드라이브" "/g/My Drive"; do [ -d "$d" ] && GD="$d" && break; done
if [ -z "$GD" ]; then echo "[ERROR] Google Drive (G:) not found. Start the Google Drive app and try again."; exit 1; fi

LOCAL="$ROOT/영상작업"
CLOUD_ROOT="$GD/LUMIVANI_sync"
CLOUD="$CLOUD_ROOT/영상작업"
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
#   code outside _work/preview/delete/tools is skipped (GitHub handles it); the rest GitHub ignores, so it is copied
copy_tree() {  # $1=src $2=dst, item names on stdin
  local src="$1" dst="$2" t
  while IFS= read -r t; do
    ( cd "$src" && find "./$t" -name __pycache__ -prune -o -type f ! -name '*.onnx' ! -name '.env*' ! -name '~$*' \
        ! -iname '*.mp4' ! -iname '*.mov' ! -iname '*.webm' ! -iname '*.mkv' ! -iname '*.avi' ! -iname '*.m4v' \
        ! -iname '*.jpg' ! -iname '*.jpeg' ! -iname '*.png' ! -iname '*.webp' ! -iname '*.gif' \
        ! -iname '*.heic' ! -iname '*.bmp' ! -iname '*.tif' ! -iname '*.tiff' \
        \( ! \( -name '*.py' -o -name '*.bat' -o -name '*.sh' \) -o -path '*/_work/*' -o -path '*/preview/*' -o -path '*/delete/*' -o -path './tools/*' \) -print0 ) \
    | ( cd "$src" && xargs -0 -r cp -up --parents -t "$dst" ) || echo "$t" >> "$FAILED"
  done
}

# everything in LUMIVANI except 영상작업 (handled above), LOCAL (this PC only), root zip backups and README (GitHub)
extras() {
  ( cd "$1" && for x in * ; do
      [ -e "$x" ] || continue
      case "$x" in 영상작업|LOCAL|README.md|*.zip) ;; *) echo "$x" ;; esac
    done )
}

# copy both parts: $1=LUMIVANI folder to read, $2=LUMIVANI folder to write
copy_all() {
  FAILED="$(mktemp)"
  targets "$1/영상작업" | copy_tree "$1/영상작업" "$2/영상작업"
  extras "$1" | copy_tree "$1" "$2"
  if [ -s "$FAILED" ]; then echo "[ERROR] some files were not copied - show this screen to Claude:"; cat "$FAILED"; rm -f "$FAILED"; return 1; fi
  rm -f "$FAILED"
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
    echo "[1/2] code: GitHub -> here"; old="$(git rev-parse HEAD:sync.sh)"
    git pull || { echo "[ERROR] git pull failed - show this screen to Claude"; exit 1; }
    # sync.sh itself was updated: continue with the new version
    [ "$old" = "$(git rev-parse HEAD:sync.sh)" ] || { echo "sync.sh updated - restarting"; exec bash "$ROOT/sync.sh" start; }
    echo "[2/2] media: Google Drive -> here (newer files only)"; copy_all "$CLOUD_ROOT" "$ROOT" || exit 1
    echo "[DONE] ready to work" ;;
  end)
    echo "[1/3] code: here -> GitHub"
    git add -A && { git diff --cached --quiet || git commit -q -m "$MSG"; } && git pull --no-rebase --no-edit -q && git push || { echo "[ERROR] git push failed - show this screen to Claude"; exit 1; }
    echo "[2/3] media: here -> Google Drive (all folders, newest $KEEP episodes, newer files only)"; copy_all "$ROOT" "$CLOUD_ROOT" || exit 1
    echo "[3/3] Google Drive cleanup (older episodes stay on this computer)"; prune_cloud
    echo "[DONE] wait until the Google Drive icon says upload finished before shutting down" ;;
  *) echo "usage: bash sync.sh start | bash sync.sh end \"what I did\"" ;;
esac
