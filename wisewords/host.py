"""The 3D Marco Reyes host (Sello, 1 Dec 2026): replaces the drawn SVG Marco when wisewords/host/host.json exists.

host.json lists, per format ("wide" 16:9, "tall" 9:16), the studio keyframe and three seamless 8-second loops made
once with Creative Claw from the saved "Marco Reyes" Character:
  talk     - he tells the story, small nods, hands on the desk
  gesture  - an open-palm explaining gesture
  emphasis - leans in and raises a finger (used while he says each chapter's quote)
Every loop starts and ends on the keyframe, so any order joins without a jump. build_bg() strings them along the
episode's timeline into one silent background clip at OVERSIZE x the output size, so the render's camera can push in
without going soft. The loops are downloaded at render time (never committed); with no loops yet, the keyframe still
is used.
"""
import json, os, subprocess, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "host", "host.json")
OVERSIZE = 1.2


def config():
    if not os.path.exists(CFG_PATH): return None
    return json.load(open(CFG_PATH))


def _get(url, work):
    dst = os.path.join(work, "host_" + url.rstrip("/").split("/")[-1])
    if not os.path.exists(dst) or os.path.getsize(dst) == 0:
        urllib.request.urlretrieve(url, dst)
    return dst


def _dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def plan(total, clip_len, quote_windows):
    """Which loop plays when: the emphasis loop while a quote is spoken, otherwise talk, talk, gesture."""
    out, t, n = [], 0.0, 0
    while t < total:
        q = any(a < t + clip_len and b > t for a, b in quote_windows)
        kind = "emphasis" if q else ("gesture" if n % 3 == 2 else "talk")
        if not q: n += 1
        out.append(kind); t += clip_len
    return out


def build_bg(fmt, W, H, fps, total, quote_windows, work):
    cfg = config()
    BW, BH = int(round(W * OVERSIZE / 2) * 2), int(round(H * OVERSIZE / 2) * 2)
    out = os.path.join(work, f"host_bg_{fmt}.mp4")
    vf = (f"scale={BW}:{BH}:force_original_aspect_ratio=increase:flags=lanczos,crop={BW}:{BH},"
          f"unsharp=5:5:0.6:5:5:0,fps={fps},format=yuv420p")
    clips = (cfg.get("clips") or {}).get(fmt) or {}
    if all(clips.get(k) for k in ("talk", "gesture", "emphasis")):
        files = {k: _get(clips[k], work) for k in ("talk", "gesture", "emphasis")}
        clip_len = min(_dur(f) for f in files.values())
        lst = os.path.join(work, f"host_list_{fmt}.txt")
        with open(lst, "w") as fh:
            for kind in plan(total, clip_len, quote_windows):
                fh.write(f"file '{files[kind]}'\noutpoint {clip_len - 0.02:.3f}\n")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-an", "-vf", vf,
               "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out]
    else:
        still = _get(cfg["keyframe"][fmt], work)
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(fps), "-t", f"{total:.3f}", "-i", still,
               "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out]
    subprocess.run(cmd, check=True)
    return out, BW, BH, cfg["face"][fmt]
