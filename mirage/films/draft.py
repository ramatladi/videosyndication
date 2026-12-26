"""Prepare a music film on GitHub, where the licensed footage can be downloaded. Nothing here can publish.

mirage/films/draft-request.json asks for one of two jobs:
  footage  {"action":"footage","day":"YYYY-MM-DD","id":"mtrNNN","clips":[<Pexels address or direct file address>, ...]}
           downloads each clip and the song, and writes facts.json (sha256, duration, size, beats, loud and quiet parts) with one
           contact sheet per clip.
  preview  {"action":"preview","day":"YYYY-MM-DD","id":"mtrNNN"}
           renders queue/<day>.json (approved or not), runs verify.py and writes one frame per shot of both edits, plus the thumbnail.
Usage: python3 draft.py validate | python3 draft.py run <empty output folder>
The workflow puts the output on the media branch under eyw-drafts/<day>/, to be looked at before the plan is approved.
"""
import datetime as dt
import json
from pathlib import Path
import re
import subprocess as sp
import sys

import verify
from pick import SAST

ROOT = Path(__file__).resolve().parent
REQUEST = ROOT / "draft-request.json"
DIRECT = r"https://videos\.pexels\.com/video-files/([0-9]+)/\1-(?:[a-z]+_)?[0-9]+_[0-9]+_[0-9]+fps\.mp4"
PAGE = r"https://www\.pexels\.com/(?:download/)?video/(?:[a-z0-9-]+-)?([0-9]+)/?"


def clip_id(address):
    match = re.fullmatch(DIRECT, address) or re.fullmatch(PAGE, address)
    verify.ensure(match, f"Not a Pexels video address: {address}")
    return match[1]


def validate(request, root=ROOT, today=None):
    today = today or dt.datetime.now(SAST).date()
    action, day, rid = request["action"], request["day"], request["id"]
    verify.ensure(action in ("footage", "preview"), "Unknown draft action")
    verify.ensure(re.fullmatch(r"mtr[0-9]{3,5}", rid), "Invalid release")
    date = dt.date.fromisoformat(day)
    verify.ensure(day == date.isoformat() and today <= date <= today + dt.timedelta(days=7), "The draft day has passed or is too far ahead")
    rows = [r for r in json.loads((root.parent / "ledger.json").read_text())["releases"] if r["release"] == rid]
    verify.ensure(len(rows) == 1 and rows[0]["generated"]["audio_url"], "Song not in the catalogue")
    if action == "footage":
        ids = [clip_id(address) for address in request["clips"]]
        verify.ensure(6 <= len(ids) <= 24 and len(set(ids)) == len(ids), "Ask for 6 to 24 different clips")
        used = {key for path in (root / "queue").glob("*.json") if path.stem != day for key in json.loads(path.read_text())["assets"]}
        verify.ensure(not used & set(ids), f"Footage already used in an earlier film: {sorted(used & set(ids))}")
    else:
        plan = json.loads((root / "queue" / f"{day}.json").read_text())
        verify.ensure(plan["date"] == day and plan["meta"]["id"] == rid, "The plan is for another day or song")
    return rows[0]


def fetch(address, target):
    sp.run(["curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "4", "--retry", "3",
            "--max-time", "300", "--max-filesize", "500000000", "--output", str(target), "--write-out", "%{url_effective}", address],
           check=True, stdout=sp.PIPE, text=True)


def resolve(address):
    """The direct file behind a Pexels page, as render.py requires it."""
    if re.fullmatch(DIRECT, address):
        return address
    out = sp.run(["curl", "--silent", "--location", "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "4", "--range", "0-0", "--output", "/dev/null",
                  "--write-out", "%{url_effective}", f"https://www.pexels.com/download/video/{clip_id(address)}/"], stdout=sp.PIPE, text=True).stdout
    final = out.split("?")[0]
    verify.ensure(re.fullmatch(DIRECT, final), f"Pexels gave no direct file for {address}; put the videos.pexels.com address in the request")
    return final


def song_facts(track, seconds):
    """Loudness per second and evenly spaced beats, enough to place cuts on the music."""
    import numpy as np
    rate = 11025
    raw = sp.run(["ffmpeg", "-v", "error", "-i", str(track), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], check=True, stdout=sp.PIPE).stdout
    sound = np.frombuffer(raw, np.float32)
    hop = 256
    frames = np.lib.stride_tricks.sliding_window_view(sound, 1024)[::hop]
    power = np.log1p(40 * np.abs(np.fft.rfft(frames * np.hanning(1024), axis=1)))
    onset = np.maximum(0, np.diff(power, axis=0)).sum(1)
    onset -= np.convolve(onset, np.ones(43) / 43, "same")
    step = hop / rate
    lags = np.arange(int(60 / 160 / step), int(60 / 65 / step) + 1)
    lag = float(lags[np.argmax([np.dot(onset[:-l], onset[l:]) for l in lags])])
    best = max(((onset[np.round(np.arange(p, len(onset) - 1, b)).astype(int)].mean(), b, p)
                for b in np.linspace(lag - 1, lag + 1, 41) for p in np.linspace(0, b, 24, endpoint=False)))
    beats = np.arange(best[2], len(onset) - 1, best[1]) * step
    loud = [round(float(np.sqrt(np.mean(sound[i * rate:(i + 1) * rate] ** 2))), 3) for i in range(int(seconds))]
    return {"bpm": round(60 / (best[1] * step), 2), "beats": [round(float(b), 2) for b in beats], "loudness_per_second": loud}


def sheet(video, times, target, columns, height=300):
    """Frames at the given seconds, in reading order."""
    from PIL import Image
    frames = []
    for number, second in enumerate(times):
        frame = target.with_name(f".{target.stem}-{number}.jpg")
        sp.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{second:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale=-2:{height}", "-q:v", "4", str(frame)], check=True)
        frames.append(Image.open(frame).convert("RGB")); frame.unlink()
    width = frames[0].width
    page = Image.new("RGB", (columns * (width + 6), -(-len(frames) // columns) * (height + 6)), "black")
    for number, frame in enumerate(frames):
        page.paste(frame, (number % columns * (width + 6), number // columns * (height + 6)))
    page.save(target, quality=82)


def footage(request, song, out):
    from render import geometry
    facts = {"id": request["id"], "day": request["day"], "artist": song["artist"], "title": song["title"], "assets": {}, "refused": {}}
    work = out.parent / ".draft"; work.mkdir(exist_ok=True)
    track = work / "song.mp3"
    fetch(song["generated"]["audio_url"], track)
    seconds = float(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(track)]))
    facts["track"] = {"url": song["generated"]["audio_url"], "sha256": verify.digest(track), "duration": seconds}
    facts["song"] = song_facts(track, seconds)
    for address in request["clips"]:
        key, clip = clip_id(address), work / "clip.mp4"
        try:
            direct = resolve(address)
            fetch(direct, clip)
            width, height, length = geometry(clip)
            sheet(clip, [length * (i + .5) / 8 for i in range(8)], out / f"clip-{key}.jpg", 8 if height > width else 4)
        except (ValueError, sp.CalledProcessError) as error:
            facts["refused"][key] = str(error)[:300]
            continue
        facts["assets"][key] = {"id": key, "url": direct, "sha256": verify.digest(clip), "duration": round(length, 3), "size": [width, height],
                                "frames_at": [round(length * (i + .5) / 8, 2) for i in range(8)]}
        clip.unlink()
    (out / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    print(f"{len(facts['assets'])} clips ready, {len(facts['refused'])} refused")
    verify.ensure(facts["assets"], "No clip could be downloaded")


def preview(request, out):
    plan_path = ROOT / "queue" / f"{request['day']}.json"
    plan, work = json.loads(plan_path.read_text()), out.parent / "draft-export"
    log = {"plan_sha256": verify.digest(plan_path), "approved": plan.get("approved") is True}
    sp.run([sys.executable, str(ROOT / "render.py"), str(plan_path), str(work)], check=True)
    # verify.py wants an approved plan, so an unapproved one is checked as a copy; the plan itself is never changed here
    copy = out.parent / f"{request['day']}.json"
    copy.write_text(json.dumps(plan | {"approved": True}))
    check = sp.run([sys.executable, str(ROOT / "verify.py"), str(copy), str(work)], stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    log |= {"verify_passed": check.returncode == 0, "verify": check.stdout[-3000:]}
    for kind in ("full", "short"):
        shots, length = plan[kind]["shots"], float(plan[kind]["duration"])
        starts = [float(shot["at"]) for shot in shots] + [length]
        times = [(starts[i] + starts[i + 1]) / 2 for i in range(len(shots))]
        log[kind] = [{"shot": i + 1, "frame_at": round(t, 2), "clip": shot["clip"]} for i, (t, shot) in enumerate(zip(times, shots))]
        sheet(work / f"{kind}.mp4", times, out / f"{kind}-shots.jpg", 5 if kind == "full" else 8)
    (out / "thumb.jpg").write_bytes((work / "thumb.jpg").read_bytes())
    (out / "preview.json").write_text(json.dumps(log, indent=1) + "\n")
    print(check.stdout[-3000:])


if __name__ == "__main__":
    asked = json.loads(REQUEST.read_text())
    row = validate(asked)
    if sys.argv[1] == "validate":
        print("day=" + asked["day"]); print("action=" + asked["action"])
    else:
        folder = Path(sys.argv[2]).resolve(); folder.mkdir(parents=True, exist_ok=True)
        footage(asked, row, folder) if asked["action"] == "footage" else preview(asked, folder)
