#!/usr/bin/env python3
"""Lip-sync check (Sello, 1 Dec 2026: "there is no sync between the character and speech, poor quality checks").

Compares the mouth track render.py used (WORK/lips_<fmt>.json) with the FINISHED video's own soundtrack, so an
audio offset, a wrong voice file or a broken mouth track fails the episode instead of being published.
  speech frames (voice clearly audible): the mouth must be open in at least 75% of them
  silent frames (pauses between lines):  the mouth must be closed in at least 90% of them
  offset: the best match between mouth openness and loudness must be within 2 frames
Usage: qc_lips.py out/wwNNN.mp4 tall|wide   (WORK set as in make.sh). Exit 1 = do not publish.
"""
import json, os, subprocess, sys
import numpy as np

mp4, fmt = sys.argv[1], sys.argv[2]
work = os.environ.get("WORK", "/tmp/wisewords_work")
track = json.load(open(os.path.join(work, f"lips_{fmt}.json")))
fps, sr = 30, 24000                     # 24 kHz: exactly 800 samples a frame, so no drift
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
hop = sr / fps; n = min(len(track), int(len(a) / hop))
rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2)) for i in range(n)])
opn = np.array([0.0 if k == "closed" else 1.0 for k in track[:n]])
ref = np.percentile(rms, 90)
speech, silent = rms > 0.25 * ref, rms < 0.03 * ref
p_open = opn[speech].mean() if speech.any() else 0
p_closed = 1 - opn[silent].mean() if silent.any() else 1
lv = (rms - rms.mean()) / (rms.std() + 1e-9); ov = (opn - opn.mean()) / (opn.std() + 1e-9)
lags = range(-6, 7)
corr = [float(np.mean(np.roll(ov, k) * lv)) for k in lags]
best = list(lags)[int(np.argmax(corr))]
ok = p_open >= 0.75 and p_closed >= 0.90 and abs(best) <= 2
print(json.dumps({"file": os.path.basename(mp4), "mouth_open_while_speaking": round(p_open, 3),
                  "mouth_closed_in_pauses": round(p_closed, 3), "best_offset_frames": best,
                  "correlation": round(max(corr), 3), "lip_sync": "pass" if ok else "FAIL"}))
sys.exit(0 if ok else 1)
