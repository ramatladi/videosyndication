"""Upload-time guard for Sello's video standard (VIDEO_STANDARD.md, 11 Dec 2026).

Every publisher calls check() on the file it is about to upload. Anything that is not 4K in the right
orientation, runs over its limit or has no audio is refused and must be marked WITHDRAWN_OLD_FORMAT;
it is never uploaded.
"""

import json
import subprocess

SIZES = {"short": (2160, 3840), "video": (3840, 2160), "deep": (3840, 2160)}
LIMITS = {"short": 179.0, "video": 300.0, "deep": 600.0}   # deep: Only Nerds' weekly 8-10 minute video (Sello, 25 Dec 2026)


def check(path, kind):
    """Return None if the file meets the standard, else a one-line reason."""
    kind = "short" if str(kind).lower().startswith("short") else "deep" if kind == "deep" else "video"
    try:
        probe = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
             "-of", "json", path], timeout=120))
    except Exception as e:  # noqa: BLE001 - any probe failure means "do not upload"
        return f"could not probe the file ({type(e).__name__})"
    video = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    if not video:
        return "no video stream"
    if not any(s.get("codec_type") == "audio" for s in probe["streams"]):
        return "no narration/audio stream"
    size = (video[0].get("width"), video[0].get("height"))
    if size != SIZES[kind]:
        return f"{kind} is {size[0]}x{size[1]}, not 4K {SIZES[kind][0]}x{SIZES[kind][1]} (old format)"
    seconds = float(probe.get("format", {}).get("duration") or 0)
    if seconds > LIMITS[kind]:
        return f"{kind} runs {seconds:.0f} s, over the {LIMITS[kind]:.0f} s limit"
    return None
