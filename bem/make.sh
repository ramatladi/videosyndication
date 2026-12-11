#!/usr/bin/env bash
# Best Earthly Memes: render one spec.  ./bem/make.sh bem/specs/bemNNN.json
#   "format": "video" -> out/bemNNN.mp4   (1920x1080, 60 s)
#   "format": "short" -> out/bemNNN_s.mp4 (1080x1920, 30 s)
# The spec's "music_file" must exist first: render the Mirage song with
#   python3 mirage/loopkit/song.py render mirage/songs/mtrNNN.json --out out/mtrNNN.master.wav
# (needs the studio pack: git clone --depth 1 -b samples https://github.com/ramatladi/videosyndication /home/claude/studio_pack,
#  and FluidSynth: apt-get install -y fluidsynth libfluidsynth3 fluid-soundfont-gm; pip install pyfluidsynth)
set -e
SPEC="$1"; NAME=$(basename "$SPEC" .json); WD="work/$NAME"; mkdir -p "$WD" out
FMT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['format'])" "$SPEC")
python3 engine/audio.py "$SPEC" "$WD"
if [ "$FMT" = "video" ]; then
  ASPECT=landscape python3 engine/video.py "$SPEC" "$WD" video "$WD/master.mp4" | tail -1
  ffmpeg -v error -y -i "$WD/master.mp4" -c:v libx264 -preset slow -b:v 6000k -maxrate 8000k -bufsize 12000k -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -movflags +faststart "out/$NAME.mp4"
  ls -la "out/$NAME.mp4"
else
  python3 engine/video.py "$SPEC" "$WD" video "$WD/master.mp4" | tail -1
  ffmpeg -v error -y -i "$WD/master.mp4" -c:v libx264 -preset slow -b:v 5000k -maxrate 7000k -bufsize 10000k -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -movflags +faststart "out/${NAME}_s.mp4"
  ls -la "out/${NAME}_s.mp4"
fi
