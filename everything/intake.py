"""Validate approved YouTube requests and preflight media without Google credentials."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from channel import CHANNEL, Blocked, require

REPO = "ramatladi/videosyndication"
SAST = timezone(timedelta(hours=2))
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILMS = ROOT / "mirage/films"
SUBMISSION = "everything/request.json"
REQUEST = ROOT / SUBMISSION
JOURNAL = "everything/bookings.json"
KINDS = ("full", "short")
SERIES_OPEN = ("music",)   # Sello, 25 Dec 2026: this channel is music videos only
MAX_SIZE = 2_147_483_647


def sha(path):
    with path.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def gh(*args, payload=None):
    command = ["gh", *args]
    if payload is not None:
        command.extend(["--method", "PUT", "--input", "-"])
    # gh receives only its own credentials. It never inherits a YouTube grant.
    env = {k: os.environ[k] for k in ("PATH", "HOME", "GH_TOKEN") if k in os.environ}
    p = subprocess.run(command, input=payload, env=env, capture_output=True, timeout=600)
    require(p.returncode == 0, "GitHub operation failed. Check main and the booking journal before resuming.")
    return p.stdout


def api(path, payload=None):
    return json.loads(gh("api", f"repos/{REPO}/{path}", payload=payload))


def gitfile(path, ref="main"):
    item = api(f"contents/{path}?ref={ref}")
    require(item["encoding"] == "base64", "Unexpected queue or journal format")
    return item["sha"], base64.b64decode(item["content"])


def check_current():
    require(gitfile(SUBMISSION)[1] == REQUEST.read_bytes(), "A later request superseded this job")


def guard_runner():
    require(os.getenv("GITHUB_REPOSITORY") == REPO and os.getenv("GITHUB_REF") == "refs/heads/main"
            and os.getenv("GITHUB_ACTIONS") == "true" and os.getenv("EYW_RUNNER") == "github-hosted",
            "Requires a GitHub-hosted runner on the production branch")


def clock(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(t.tzinfo is not None, "Missing time zone")
    return t.astimezone(SAST)


def check_time(t, now):
    require(now + timedelta(minutes=10) <= t <= now + timedelta(days=3),
            "Expired, too close to release or too far in the future")


def verify_hash(value):
    require(isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value), "Missing SHA-256 digest")
    return value


def music_plan(r):
    rid, day, tag = r["id"], r["day"], r["tag"]
    require(re.fullmatch(r"mtr[0-9]{3,5}", rid) and rid not in
            {"mtr009","mtr010","mtr067","mtr071","mtr073"}, "Music release previously handled")
    require(re.fullmatch("mirage-" + rid + "-[0-9a-f]{16}", tag), "Unrecognised music release tag")
    plan = FILMS / "queue" / (day + ".json")
    from metricool_stage import validate
    validate(FILMS, dict(action="stage", day=day, id=rid, tag=tag))
    source = json.loads(plan.read_bytes())
    require(source["meta"]["original_video_id"] and sha(plan) == verify_hash(r["plan_sha256"]),
            "Approved music plan changed")
    return source


def metadata(series, value, kind, disclosure):
    title = value["title"].strip()
    description = value["description"].strip()
    tags = value.get("tags", [])
    if series == "music":
        require(disclosure is True, "Generated music disclosure required")
        description += "\n\nMusic generated with Mureka. The live-action performers appear in a visual interpretation of the song."
    require(1 <= len(title) <= 100 and 1 <= len(description.encode()) <= 5000
            and not set("<>").intersection(title + description) and "\n" not in title,
            "Invalid YouTube title or description")
    require(isinstance(tags, list) and all(isinstance(t, str) and t.strip() for t in tags)
            and sum(len(t.encode()) + 3 for t in tags) < 420, "Invalid tags")
    return dict(title=title, description=description, tags=tags,
                categoryId="10" if series == "music" else "24")


def jobs(r, now=None):
    require(r["action"] in ("schedule",) and r["channel"] == CHANNEL, "Wrong operation or channel")
    series, rid, day, formats = r["series"], r["id"], r["day"], r["formats"]
    require(series in ("music", "viral") and re.fullmatch(r"\d{4}-\d\d-\d\d", day),
            "Unknown series or invalid date")
    require(isinstance(formats, list) and 1 <= len(formats) <= 2 and len(set(formats)) == len(formats)
            and all(k in KINDS for k in formats), "Invalid formats")
    require(r.get("approved") is True and r.get("rights_checked") is True and r.get("qa_passed") is True,
            "Authorisation, rights and QA must all be confirmed")
    if series == "music":
        plan = music_plan(r)
    else:
        require(re.fullmatch(r"viral-[a-z0-9-]{3,48}", rid), "Invalid viral project")
        if "tag" in r:
            require(re.fullmatch("eyw-" + rid + "-[0-9a-f]{16}", r["tag"]), "Invalid viral tag")
    result = []
    for kind in formats:
        if series == "music":
            t = clock(day + ("T12:00:00+02:00" if kind == "full" else "T18:00:00+02:00"))
            data = plan["meta"][kind]
            ai = True
            duration = plan[kind]["duration"]
        else:
            data = r[kind]
            t = clock(data["at"])
            require(t.isoformat() == data["at"] and t.date().isoformat() == day
                    and (t.hour, t.minute) not in [(12,0),(18,0)], "Viral slot must avoid music bookings and use SAST")
            ai, duration = data["synthetic"], data["duration"]
            require(type(ai) is bool, "Explicit viral disclosure decision required")
            verify_hash(data["sha256"])
            if "tag" not in r:
                require(re.fullmatch(r"https://static\.metricool\.com/planner/[0-9]{6}/7321327-file-[A-Za-z0-9_.-]+\.mp4",
                                     data["url"]), "Unapproved Metricool source")
        if r["action"] == "schedule":
            check_time(t, now or datetime.now(SAST))
        result.append(dict(series=series, day=day, id=rid, kind=kind, duration=duration,
                           key=f"{day}/{series}/{kind}", at=t.isoformat(), synthetic=ai,
                           snippet=metadata(series,data,kind,ai)))
    require(len({x["at"] for x in result}) == len(result)
            and len({x["snippet"]["title"].casefold() for x in result}) == len(result),
            "The two formats need different slots and titles")
    return result


def validate_release(r):
    tag = r["tag"]
    rel = api("releases/tags/" + tag)
    require(rel["tag_name"] == tag and rel["prerelease"] and not rel["draft"]
            and rel["author"]["login"] == "github-actions[bot]", "Unverified transfer author or tag")
    if r["series"] == "music":
        require("Temporary Metricool delivery for " + tag in rel["body"], "Unexpected transfer")
        plan = "mirage/films/queue/" + r["day"] + ".json"
        require(gitfile(plan, tag)[1] == (ROOT / plan).read_bytes(), "The release has a different plan")
        stage = json.loads(gitfile("mirage/films/metricool-request.json", tag)[1])
        require(stage["action"] == "stage" and all(stage[k] == r[k] for k in ("day","id","tag")),
                "Transfer was created for a different release")
    return {a["name"]:a for a in rel["assets"]}


def fetch(r, assets, name, out):
    expected = None
    if "tag" in r:
        asset = assets[name]
        require(asset["state"] == "uploaded" and 0 < asset["size"] <= MAX_SIZE
                and asset["digest"].startswith("sha256:"), "Missing asset or GitHub digest")
        expected = verify_hash(asset["digest"][7:])
        gh("release", "download", r["tag"], "-R", REPO, "--pattern", name, "--dir", str(out))
    else:
        source = r[Path(name).stem]
        expected = verify_hash(source["sha256"])
        subprocess.run(["curl","-q","--fail","--silent","--proto","=https","--max-time","600",
                        "--max-filesize",str(MAX_SIZE),"--output",str(out/name),source["url"]],
                       env={"PATH":os.environ["PATH"]},check=True,timeout=620)
    p = out / name
    require(0 < p.stat().st_size <= MAX_SIZE and sha(p) == expected, "Media integrity failure")
    if r["series"] == "viral":
        require(expected == r[Path(name).stem]["sha256"], "Viral file differs from approved copy")
    return expected


def probe(p, job):
    b = subprocess.check_output(["ffprobe","-v","error","-protocol_whitelist","file","-f","mov",
         "-show_entries","stream=codec_type,codec_name,width,height:format=duration","-of","json",str(p)],
         env={"PATH":os.environ["PATH"]},stderr=subprocess.DEVNULL,timeout=40)
    meta = json.loads(b)
    streams = {s["codec_type"]:s for s in meta["streams"]}
    v = streams["video"]
    full = job["kind"] == "full"
    require(len(meta["streams"]) == 2 and v["codec_name"] == "h264" and streams["audio"]["codec_name"] == "aac",
            "Expected H.264 video with one AAC audio track")
    w,h = v["width"], v["height"]
    require((w >= 1920 and w * 9 == h * 16) if full else (h >= 1920 and w * 16 == h * 9),
            "Wrong dimensions or orientation for this format")
    duration = float(meta["format"]["duration"])
    limits = ((60,180) if full else (15,60)) if job["series"] == "viral" else ((30,1800) if full else (30,59.99))
    require(abs(duration-job["duration"]) < 0.25 and limits[0]-0.05 <= duration <= limits[1]+0.05,
            "Wrong video duration")


def check_open(series):
    require(series in SERIES_OPEN, f"The {series} series has ended: Everything You Want carries music videos only")


def prepare(r, out):
    check_open(r["series"])
    work = jobs(r)
    out.mkdir(mode=0o700)
    assets = validate_release(r) if "tag" in r else {}
    hashes = {}
    for job in work:
        name = job["kind"] + ".mp4"
        hashes[name] = fetch(r, assets, name, out)
        probe(out / name, job)
        print("Media verified", job["key"], hashes[name])
        if name == "full.mp4" and r["series"] == "music":
            hashes["thumb.jpg"] = fetch(r, assets, "thumb.jpg", out)
            require((out/"thumb.jpg").stat().st_size <= 2_000_000, "Thumbnail too large")
    require(len(set(hashes.values())) == len(hashes), "Identical media supplied twice")
    (out/"hashes.json").write_text(json.dumps(hashes))


sys.path.append(str(FILMS))
if __name__ == "__main__":
    try:
        guard_runner()
        check_current()
        prepare(json.loads(REQUEST.read_bytes()), Path(os.environ["RUNNER_TEMP"]) / "edits")
    except Blocked as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("Preflight failed. Inspect approval, release and file integrity before proceeding.")
