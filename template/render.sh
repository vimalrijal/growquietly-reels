#!/bin/sh
# Make a reel from its folder.
#
#   sh template/render.sh reels/01-buffett-bet              → finished/01-buffett-bet.mp4
#   sh template/render.sh reels/01-buffett-bet --stills      → review stills (no video)
#   sh template/render.sh reels/01-buffett-bet --stills "0.5 20 44"   → stills at those seconds
#
# Options: --out <file.mp4>   where the film goes (default finished/<id>.mp4)
#          --workers <n>      parallel render workers (default 4)
#          --safe             draw the safe-zone and 3:4 grid guides on the stills
# Everything it needs is built into renders/<id>/ first (scene file, captions, mix, page).
set -e
die() { echo "render.sh: $*" >&2; exit 1; }

REEL=""; STILLS=""; TIMES=""; OUT=""; WORKERS=4; QS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --stills) STILLS=1; case "$2" in ''|--*) ;; *) TIMES="$2"; shift;; esac ;;
    --out) OUT="$2"; shift ;;
    --workers) WORKERS="$2"; shift ;;
    --safe) QS="debug=safe" ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    --*) die "unknown option $1" ;;
    *) [ -z "$REEL" ] || die "only one reel folder at a time"; REEL="$1" ;;
  esac
  shift
done
[ -n "$REEL" ] || die "which reel? e.g. sh template/render.sh reels/01-buffett-bet"
REEL=${REEL%/}
[ -f "$REEL/reel.yaml" ] || die "no reel.yaml in $REEL"

TEMPLATE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$TEMPLATE")

# The Lemo-Opuscar toolkit: LEMO_LIB, then the places setup.sh keeps it.
if [ -z "$LEMO_LIB" ]; then
  for c in "$LEMO_OPUSCAR_HOME" "$HOME/lemo-opuscar" "$HOME/.claude/plugins/marketplaces"/*/; do
    [ -n "$c" ] && [ -f "${c%/}/AGENTS.md" ] && [ -d "${c%/}/core/render" ] && { LEMO_LIB=${c%/}; break; }
  done
fi
[ -n "$LEMO_LIB" ] || die "the Lemo-Opuscar toolkit isn't installed (see SETUP.md step 3), or set LEMO_LIB"
PY="$LEMO_LIB/.venv/bin/python"
[ -x "$PY" ] || die "the toolkit's packages aren't installed: run
  sh $LEMO_LIB/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice"
export LEMO_LIB

ID=$("$PY" -c "import sys; sys.path.insert(0,'$TEMPLATE'); import yaml_lite; print(yaml_lite.load('$REEL/reel.yaml')['id'])")
BUILD="$ROOT/renders/$ID"
[ -n "$OUT" ] || OUT="$ROOT/finished/$ID.mp4"

echo "— building $ID"
"$PY" "$TEMPLATE/build.py" "$REEL" --out "$BUILD"

if [ -n "$STILLS" ]; then
  [ -n "$TIMES" ] || TIMES=$("$PY" -c "
import json; s=json.load(open('$BUILD/scene.json'))
ts=[0.5]+[round((x['start']+x['end'])/2,2) for x in s['scenes']]+[round(s['dur']-0.6,2)]
print(' '.join(str(t) for t in sorted(set(ts))))")
  rm -rf "$BUILD/stills"
  echo "— stills at $TIMES"
  # shellcheck disable=SC2086
  node "$LEMO_LIB/core/render/still.mjs" "$BUILD" $TIMES --size 1080x1920 --out "$BUILD/stills" ${QS:+--q "$QS"}
  echo "stills: $BUILD/stills"
  exit 0
fi

echo "— rendering the picture (1080x1920, 30 fps)"
node "$LEMO_LIB/core/render/video.mjs" "$BUILD" --fps 30 --workers "$WORKERS" --size 1080x1920 --out "$BUILD/video.mp4" ${QS:+--q "$QS"}

echo "— reading check"
node "$LEMO_LIB/core/render/readcheck.mjs" "$BUILD" --size 1080x1920 || echo "! some on-screen text is short-lived; check the stills" >&2

echo "— sound and master"
mkdir -p "$(dirname "$OUT")"
sh "$LEMO_LIB/core/render/mux.sh" "$BUILD/video.mp4" "$BUILD/mix.wav" "$OUT" 30 0

LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
echo "$OUT  ${LEN}s"
"$PY" -c "
l=float('$LEN')
print('! the reel is over 50 seconds' if l > 50 else 'length ok (under 50 s)')"
