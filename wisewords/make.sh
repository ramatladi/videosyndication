#!/usr/bin/env bash
# Usage: ./wisewords/make.sh wisewords/episodes/wwNNN.json
# Builds out/wwNNN.mp4 (1080x1920, TikTok/Instagram) and out/wwNNN_yt.mp4 (1920x1080, regular YouTube video), 2:55 each.
# An episode with "format": "short" (Sello, 25 Dec 2026: 35-50 s) builds only out/wwNNN.mp4.
set -e
EP="$1"; [ -f "$EP" ] || { echo "usage: $0 wisewords/episodes/wwNNN.json"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
NAME="$(basename "$EP" .json)"
export WORK="/tmp/wisewords_$NAME"; rm -rf "$WORK"; mkdir -p "$WORK" "$ROOT/out"

# one-time setup: python libs, voice model (GitHub release); no fonts: nothing is written on screen
command -v ffmpeg >/dev/null || apt-get install -y -q ffmpeg >/dev/null
python3 -c "import kokoro_onnx, cairosvg, soundfile, PIL, cv2" 2>/dev/null || \
  pip install -q --break-system-packages kokoro-onnx cairosvg soundfile pillow opencv-python-headless
M=~/.cache/kokoro; mkdir -p $M
[ -s $M/kokoro.onnx ] || curl -sSL -o $M/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s $M/voices.bin ] || curl -sSL -o $M/voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

CHECK_ONLY=1 python3 "$HERE/render.py" "$EP" /dev/null || exit 4
echo "== voice"; python3 "$HERE/tts.py" "$EP"
SHORT=$(python3 -c "import json,sys;print(int(json.load(open(sys.argv[1])).get('format')=='short'))" "$EP")
echo "== render (tall for TikTok/Instagram, wide for YouTube) in parallel"
# fetch the scene clips once, before the two renders start (reel.py also downloads atomically)
python3 -c "import sys,os; sys.path.insert(0,'$HERE'); import reel,urllib.request
for u in reel.all_urls(reel.config()):
  d=reel.local_path(os.environ['WORK'],u)
  if not os.path.exists(d) or os.path.getsize(d)==0: urllib.request.urlretrieve(u,d+'.part'); os.replace(d+'.part',d)" || true
python3 "$HERE/render.py" "$EP" "$ROOT/out/$NAME.mp4" tall > "$WORK/tall.log" 2>&1 & P1=$!
if [ "$SHORT" = 1 ]; then : > "$WORK/wide.log"; true & P2=$!; else python3 "$HERE/render.py" "$EP" "$ROOT/out/${NAME}_yt.mp4" wide > "$WORK/wide.log" 2>&1 & P2=$!; fi
R1=0; R2=0; wait $P1 || R1=$?; wait $P2 || R2=$?
cat "$WORK/tall.log" "$WORK/wide.log" | grep -v " frame " | sort -u
if [ $R1 -ne 0 ] || [ $R2 -ne 0 ]; then exit 1; fi
FILES=("$ROOT/out/$NAME.mp4"); [ "$SHORT" = 1 ] || FILES+=("$ROOT/out/${NAME}_yt.mp4")
for f in "${FILES[@]}"; do
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$f")
  S=$(du -m "$f" | cut -f1)
  echo "DONE ${f#$ROOT/} ${WH} duration=${D}s size=${S}MB"
done
# The scene reel (default) hides Marco's mouth in every shot, so there is nothing to lip-sync; the old studio
# host (STYLE=studio) still gets the lip-sync check.
if [ "${STYLE:-scenes}" = "studio" ] || [ ! -f "$HERE/host/scenes.json" ]; then
  echo "== lip-sync check"
  python3 "$HERE/qc_lips.py" "$ROOT/out/$NAME.mp4" tall && python3 "$HERE/qc_lips.py" "$ROOT/out/${NAME}_yt.mp4" wide || { echo "LIP SYNC FAILED: do not publish"; exit 3; }
fi
