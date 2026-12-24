#!/usr/bin/env bash
# Best Earthly Memes: render one spec to Sello's 4K narrator-only standard (11-12 Dec 2026).
#   ./bem/make.sh bem/specs/bemNNN.json      "format": "video"  -> out/bemNNN.mp4     (3840x2160, <= 5:00)
#   ./bem/make.sh bem/specs/bemNNN_s.json    "format": "short"  -> out/bemNNN_s.mp4   (2160x3840, <= 2:59)
#   ./bem/make.sh bem/specs/bemNNN_s2.json   "format": "short"  -> out/bemNNN_s2.mp4
# Narrator only (cast member "kind": "narrator" speaks every line; characters never speak), no text on screen,
# the official coin-planet logo opens and closes, corner mark in the safe area. WORKERS=2 renders in parallel.
# The spec's "music_file" must exist first: render the Mirage hand-written song spec with
#   python3 mirage/loopkit/song.py render mirage/songs/mtrNNN.json --out out/mtrNNN.master.wav
# (needs the studio pack: git clone --depth 1 -b samples https://github.com/ramatladi/videosyndication /home/claude/studio_pack,
#  and FluidSynth: apt-get install -y fluidsynth libfluidsynth3 fluid-soundfont-gm; pip install pyfluidsynth)
set -e
SPEC="$1"; NAME=$(basename "$SPEC" .json); WD="work/$NAME"; mkdir -p "$WD" out
python3 bem/lint.py "$SPEC"
python3 post_text.py "$SPEC" > "out/${NAME}_youtube.txt"   # the YouTube post text, full story included
python3 engine/audio.py "$SPEC" "$WD"
python3 bem/render4k.py "$SPEC" "$WD" video "out/$NAME.mp4" "${WORKERS:-2}"
# GitHub (the media branch) refuses files over 100 MiB: squeeze the picture a little when a busy video is bigger (17 Dec 2026)
if [ "$(stat -c %s "out/$NAME.mp4")" -gt 103000000 ]; then
  ffmpeg -y -v error -i "out/$NAME.mp4" -c:v libx264 -preset veryfast -crf 20 -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart "out/$NAME.small.mp4"
  mv "out/$NAME.small.mp4" "out/$NAME.mp4"
fi
ffprobe -v error -show_entries stream=codec_type,width,height -show_entries format=duration -of compact "out/$NAME.mp4"
