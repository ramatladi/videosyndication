"""Check Mirage film masters. Usage: python3 verify.py queue/YYYY-MM-DD.json export
Standard library, FFmpeg, ffprobe and Pillow. No network calls.
Technical QA checks visible motion and distinct edits. A human/agent still needs
to review dance, story continuity, licensing and framing before approving a plan.
"""
import array
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

KINDS = {"full": (1920, 1080), "short": (1080, 1920)}
FPS, SAMPLE_FPS, RATE = 30, 10, 8000
FFMPEG = ["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-xerror", "-threads", "2",
          "-filter_threads", "1"]
PCM = ["-ac", "2", "-ar", str(RATE), "-f", "s16le", "-c:a", "pcm_s16le"]


class QualityError(ValueError):
    pass


def ensure(ok, message):
    if not ok:
        raise QualityError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def shots_for(plan, kind):
    cut = plan[kind]
    duration, start = float(cut["duration"]), float(cut["start"])
    length = float(plan["track"]["duration"])
    ensure(0 < length <= 300.1 and 0 <= start and 1 < duration and start + duration <= length + 0.09,
           f"{kind} does not fit the master")
    if kind == "full":
        ensure(start == 0 and abs(duration - length) < 0.09, "Full video must cover the whole track")
    else:
        ensure(duration <= 179.0 and duration < length, "The Short must be a shorter, continuous excerpt")
    shots = cut["shots"]
    ensure(shots and float(shots[0]["at"]) == 0, f"{kind} must start at zero")
    intervals = defaultdict(list)
    dance, story = set(), set()
    for i, s in enumerate(shots):
        at = float(s["at"])
        end = float(shots[i+1]["at"]) if i+1 < len(shots) else duration
        src, rate = float(s["src"]), float(s["rate"])
        ensure(math.isfinite(src) and src >= 0 and math.isfinite(rate) and rate > 0 and end - at >= 0.2,
               f"{kind} shot {i+1} has invalid timing")
        asset = plan["assets"][str(s["clip"])]
        key = asset["sha256"]
        ensure(re.fullmatch("[0-9a-f]{64}", key) and asset["credit"] and asset["url"].startswith("https://"),
               f"{kind} shot {i+1} lacks verifiable source details")
        (dance if s["kind"] == "dance" else story).add(key)
        interval = (src, src + rate * (end - at))
        for low, high in intervals[key]:
            overlap = min(high, interval[1]) - max(low, interval[0])
            ensure(overlap <= 2/FPS + 0.0001,
                   f"{kind} shot {i+1} repeats {overlap:.2f}s of source {s['clip']}")
        intervals[key].append(interval)
    minimum = 6 if kind == "full" else 4
    ensure(len(intervals) >= minimum and len(dance) >= 2 and len(story) >= 2,
           f"{kind} needs varied scene and dance footage")
    return shots


def thumbnail(path):
    from PIL import Image, ImageStat
    ensure(0 < path.stat().st_size <= 2_000_000, "Missing or oversized thumbnail")
    with Image.open(path) as im:
        ensure(im.format == "JPEG" and im.size in ((1280, 720), (1920, 1080))
               and im.mode == "RGB" and im.getexif().get(274, 1) == 1,
               "Expected an upright RGB JPEG thumbnail at 1280x720 or 1920x1080")
        im.load()
        ensure(ImageStat.Stat(im.convert("L")).stddev[0] >= 8, "Blank or flat thumbnail")


def inspect_streams(path, kind, seconds):
    detail = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        timeout=60))
    streams = detail["streams"]
    ensure(len(streams) == 2 and {s["codec_type"] for s in streams} == {"video", "audio"},
           f"{kind} needs one picture and one audio stream")
    v, a = sorted(streams, key=lambda s: s["codec_type"], reverse=True)
    ensure((v["width"], v["height"]) == KINDS[kind] and v["codec_name"] == "h264"
           and v["pix_fmt"] == "yuv420p" and v.get("sample_aspect_ratio", "1:1") in ("1:1", "N/A")
           and all(float(r.get("rotation", 0)) == 0 for r in v.get("side_data_list", [])),
           f"{kind} wrong orientation, dimensions or pixel format")
    ensure(abs(float(Fraction(v["avg_frame_rate"]))-FPS) < 0.0001 and Fraction(v["r_frame_rate"]) == FPS,
           f"{kind} must be 30 fps")
    ensure(a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == 48000,
           f"{kind} must be stereo AAC at 48 kHz")
    ensure(max(abs(float(s["start_time"])) for s in streams) <= 0.035, f"{kind} nonzero stream offset")
    lengths = [float(s["duration"]) for s in streams + [detail["format"]]]
    ensure(max(abs(x - seconds) for x in lengths) <= 0.09 and max(lengths)-min(lengths) < 0.085,
           f"{kind} duration mismatch, expected {seconds:g}s but measured {lengths}")
    ensure(max(lengths) <= (179.01 if kind == "short" else 300.01), f"{kind} exceeds its runtime limit")
    ensure(abs(int(v["nb_frames"]) - FPS * seconds) <= 2.1, f"{kind} inconsistent frame count")


def pcm(raw):
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def master_audio(path):
    return pcm(subprocess.check_output(FFMPEG + ["-v", "error", "-i", str(path), "-map", "0:a:0",
                          "-vn"] + PCM + ["pipe:1"], timeout=120))


def waveform(source, audio, start, duration):
    """Compare signed stereo PCM at 8 kHz. Recover at most one video frame of offset.
    Check each channel for local splices and dropout, excluding only the two end fades.
    """
    ensure(abs(len(audio)/(RATE*2) - duration) < 0.105, "Decoded audio duration mismatch")
    base = round(start * RATE) * 2
    margin = int(0.22*RATE) * 2
    end = min(len(audio), len(source)-base, round(duration*RATE)*2) - margin
    ensure(end > margin, "Empty waveform")
    # Dispersed samples across the whole cut give a fast phase-alignment estimate.
    ix = range(margin, end, max(1, (end-margin)//1500))
    refs = [(i, source[base+i]) for i in ix]
    def score(shift):
        return sum(x*audio[i+shift] for i,x in refs)
    radius = round(RATE / FPS)
    offset = max(range(-2*radius, 2*radius + 1, 2), key=score)
    corr, lowest = [], 1.0
    for ch in (0, 1):
        xx = yy = xy = 0
        for anchor in range(margin, end, 2*RATE*2):
            a = b = ab = 0
            stop = min(end, anchor+2*RATE*2)
            # Compare both channels across each 2 s window with a 3-sample stride.
            for i in range(anchor+ch, stop, 6):
                x, y = source[base+i], audio[i+offset]
                a += x*x
                b += y*y
                ab += x*y
            xx += a
            yy += b
            xy += ab
            if max(a,b) > (stop-anchor)/6 * 150**2 and stop-anchor >= RATE:
                ratio = ab / math.sqrt(max(a*b, 1))
                ensure(ratio >= 0.84, f"Audio mismatch at {anchor/(RATE*2):.1f}s, correlation {ratio:.3f}")
                lowest = min(lowest, ratio)
        ensure(xx and yy, "Silent or missing channel")
        corr.append(xy/math.sqrt(xx*yy))
        ensure(corr[-1] >= 0.94 and 0.5 <= math.sqrt(yy/xx) <= 2, "Wrong song, sync or gain")
    return min(corr), lowest, offset/(RATE*2)


def review_frames(path, cut, kind, size):
    from PIL import Image, ImageChops, ImageStat
    # Each sampled image is grayscale, with the output aspect ratio preserved.
    stride = size[0]*size[1]
    count = path.stat().st_size//stride
    ensure(abs(count/SAMPLE_FPS - float(cut["duration"])) < 0.16, f"Incomplete {kind} picture decode")
    with path.open("rb") as src:
        def frame(t):
            src.seek(max(0, min(count-1, int(t*SAMPLE_FPS)))*stride)
            return Image.frombytes("L", size, src.read(stride))
        def difference(a,b):
            return ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
        shots = cut["shots"]
        changes, dance = 0, set()
        distinct = []
        for i, s in enumerate(shots):
            t = float(s["at"])
            end = float(shots[i+1]["at"]) if i+1 < len(shots) else float(cut["duration"])
            mid = (t+end)/2
            center = frame(mid).resize((20, 12))
            if all(difference(center, prior) > 7 for prior in distinct):
                distinct.append(center)
            if i and difference(frame(t-0.16), frame(t+0.16)) > 5:
                changes += 1
            if s["kind"] == "dance":
                step = min(0.35, (end-t)*0.28)
                if difference(frame(mid-step), frame(mid+step)) > 2:
                    dance.add(str(s["clip"]))
    ensure(changes >= 0.60*(len(shots)-1), f"{kind} lacks visible changes at the planned cuts")
    ensure(len(distinct) >= (5 if kind == "full" else 3), f"{kind} has too little visual variety")
    ensure(len(dance) >= 2, f"{kind} needs two moving dance sources")
    return changes, len(distinct), len(dance)


def verify_cut(plan, export, kind, source, work):
    cut = plan[kind]
    path = export / (kind + ".mp4")
    shots_for(plan, kind)
    seconds = float(cut["duration"])
    inspect_streams(path, kind, seconds)
    size = (160,90) if kind == "full" else (90,160)
    frames = work / "samples.gray"
    # Decode the entire picture and sound together once. Downsample only after
    # decoding. Store low-resolution luma in scratch, keeping memory bounded.
    filters = (f"fps={SAMPLE_FPS},scale={size[0]}:{size[1]}:flags=bilinear,"
               "format=gray,blackdetect=d=0.8:pix_th=0.060:pic_th=0.99,freezedetect=n=-60dB:d=1.6")
    result = subprocess.run(FFMPEG + ["-y", "-v", "info", "-i", str(path), "-map", "0:v:0",
            "-vf", filters, "-c:v", "rawvideo", "-threads", "1", "-f", "rawvideo", str(frames),
            "-map", "0:a:0"] + PCM + ["pipe:1"], capture_output=True, timeout=900)
    log = result.stderr.decode("utf-8", "replace")
    ensure(result.returncode == 0, f"{kind} failed full decode. " + log[-600:])
    problem = re.search(r"(?:black_start:|freeze_start:\s*)[0-9.]+", log)
    ensure(not problem, f"{kind} contains a long black or frozen section " +
           (problem.group(0) if problem else ""))
    meter = subprocess.run(FFMPEG + ["-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=300, check=True)
    summary = meter.stderr.split('Summary:')[-1]
    peak = float(re.search(r'Peak:\s*(-?[0-9.]+) dBFS',summary)[1])
    loudness = float(re.search(r'I:\s*(-?[0-9.]+) LUFS',summary)[1])
    print(f"{kind} level {loudness} LUFS, {peak} dBTP", flush=True)
    ensure(peak <= -1.0 and -22 < loudness < -8, f"{kind} needs level review")
    changes, scenes, dancers = review_frames(frames, cut, kind, size)
    corr, minimum, delay = waveform(source, pcm(result.stdout), float(cut["start"]), seconds)
    print(f"{kind} passed  {seconds:.2f}s  {changes} visible cuts  {scenes} distinct sampled views  "
          f"{dancers} moving dance clips  stereo r={corr:.4f}  minimum window r={minimum:.4f}  "
          f"offset={delay*1000:.2f}ms", flush=True)


def verify(plan_path, export):
    for f in ("SHA256SUMS", "plan.sha256"):
        (export/f).unlink(missing_ok=True)
    raw = plan_path.read_bytes()
    plan = json.loads(raw)
    meta = plan["meta"]
    if plan.get("approved") is not True:
        print("Draft QA only. The publishing queue requires a reviewed plan.")
    ensure(re.fullmatch("mtr[0-9]{3,6}", meta["id"]), "Invalid release ID")
    ensure(json.loads((export/"meta.json").read_bytes()) == meta, "Export metadata diverges from plan")
    thumbnail(export / "thumb.jpg")
    mp3 = export.parent / ".rushes" / (meta["id"] + ".mp3")
    ensure(digest(mp3) == plan["track"]["sha256"], "Source master hash mismatch")
    source = master_audio(mp3)
    ensure(abs(len(source)/(RATE*2)-float(plan["track"]["duration"])) <= 0.095,
           "MP3 runtime disagrees with the approved plan")
    with tempfile.TemporaryDirectory() as work:
        for kind in KINDS:
            verify_cut(plan, export, kind, source, Path(work))
    ensure(plan_path.read_bytes() == raw, "Plan changed during QA")
    (export/"plan.sha256").write_text(hashlib.sha256(raw).hexdigest()+"\n", encoding="ascii")
    names = ("full.mp4", "short.mp4", "thumb.jpg", "meta.json", "plan.sha256")
    sums = "".join(digest(export/name) + "  " + name + "\n" for name in names)
    (export/"SHA256SUMS").write_text(sums, encoding="ascii")
    print("Verified audio, picture, thumbnail, edit plan and file integrity for", meta["id"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 verify.py queue/YYYY-MM-DD.json export")
    try:
        verify(Path(sys.argv[1]), Path(sys.argv[2]))
    except QualityError as error:
        sys.exit("QA failed: " + str(error))
