#!/usr/bin/env python3
"""Render a day's Quantum plans in 4K, run every gate, and stage them on hold: python3 quantum/stage.py MEDIA_CHECKOUT --date YYYY-MM-DD [--role video]

The file, sound, pacing, SEO and listen-back gates are Only Nerds' own (onlynerds/stage.py, imported, never copied or loosened). On top come this
channel's checks. Passing items go to the release quantum-<DATE> and to media:quantum/<DATE>/<role>/manifest.json, always "status": "hold".
There is no upload code, secret or schedule here.
"""
import argparse, datetime as dt, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan_check                                       # noqa: E402  this channel's own, before onlynerds' module of the same name
OURS = sys.modules.pop("plan_check")
sys.path.insert(0, str(HERE.parent / "onlynerds"))
import stage as shared                                   # noqa: E402  the same gate Only Nerds passes
sys.path.remove(str(HERE.parent / "onlynerds"))

REPO = "ramatladi/videosyndication"
SAST = dt.timezone(dt.timedelta(hours=2))
CHANNEL = json.loads((HERE / "channel.json").read_text())


def own_checks(work, meta):
    out = []
    srt = (work / "captions.srt").read_text() if (work / "captions.srt").exists() else ""
    said = " ".join(" ".join(meta["transcript"]).split())
    read = " ".join(x for b in srt.strip().split("\n\n") for x in b.split("\n")[2:])
    if " ".join(read.split()) != said:
        out.append("captions are not the narration word for word")
    for s in meta["scenes"]:
        if s["type"] not in ("outro",) and not (s.get("status") and s.get("source")):
            out.append(f"{s['type']} has no badge or source on screen")
    if any(s["status"] == "whatif" for s in meta["scenes"]) and "WHAT IF" not in meta["description"]:
        out.append("the description does not explain WHAT IF scenes")
    return out


def sums(work, names):
    return {n: shared.sha(work / n) for n in names}


def release(tag, files):
    view = subprocess.run(["gh", "release", "view", tag, "-R", REPO], capture_output=True)
    if view.returncode:
        subprocess.run(["gh", "release", "create", tag, "-R", REPO, "--prerelease", "--title", tag, "--target", os.environ.get("GITHUB_SHA", "main"),
                        "--notes", "Quantum Cybersecurity media, staged on hold. Not published."], capture_output=True)
    subprocess.run(["gh", "release", "upload", tag, "-R", REPO, "--clobber", *map(str, files)], check=True)
    return f"https://github.com/{REPO}/releases/download/{tag}/"


def one(media, day, role):
    path = HERE / "plans" / day / f"{role}.json"; plan = json.loads(path.read_text())
    slug = f"qc-{day}-{role}-r{int(plan.get('rev', 1))}"
    ddir = Path(media) / "quantum" / day / role; ddir.mkdir(parents=True, exist_ok=True); mpath = ddir / "manifest.json"
    if mpath.exists() and json.loads(mpath.read_text()).get("slug") == slug:
        print(slug, "already staged"); return []
    wrong = OURS.problems(plan, OURS.rivals(path))
    if wrong:
        return [f"{slug}: plan check: {x}" for x in wrong]
    work = Path(tempfile.mkdtemp())
    subprocess.run([sys.executable, str(HERE / "make.py"), str(path), str(work)], check=True)
    fmt = plan["format"]; secs, bad = shared.probe(work / "video.mp4", fmt)
    meta = json.loads((work / "meta.json").read_text()); meta["day"] = day
    mp4 = work / f"{slug}.mp4"; (work / "video.mp4").rename(mp4)
    bad += shared.quality(mp4, meta, fmt, secs, work) + own_checks(work, meta)
    for a, b in (("thumbnail.jpg", ".jpg"), ("captions.srt", ".srt")):
        (work / a).rename(work / f"{slug}{b}")
    shared.review_sheet(mp4, fmt, secs, work / f"{slug}-review.jpg"); shared.scene_sheet(mp4, meta, fmt, work / f"{slug}-scenes.jpg")
    (work / f"{slug}-meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    names = [f"{slug}{x}" for x in (".mp4", ".jpg", ".srt", "-review.jpg", "-scenes.jpg", "-meta.json")]
    digest = sums(work, names)
    (work / f"{slug}-SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in digest.items()))
    base = release(f"quantum-{day}", [work / n for n in names + [f"{slug}-SHA256SUMS"]])
    item = {"slug": slug, "channel": CHANNEL["name"], "handle": CHANNEL["handle"], "channel_id": CHANNEL["channel_id"], "day": day, "role": role,
            "format": "short" if fmt == "short" else "video", "incident": plan["incident"], "title": meta["title"], "description": meta["description"],
            "tags": meta["tags"], "category_id": "28", "default_language": "en", "audio_language": "en", "made_for_kids": False, "paid_promotion": False,
            "seconds": round(secs, 2), "bytes": mp4.stat().st_size, "media_url": base + mp4.name, "sha256": digest[mp4.name],
            "thumbnail_url": f"{base}{slug}.jpg", "thumbnail_sha256": digest[f"{slug}.jpg"], "captions_url": f"{base}{slug}.srt",
            "captions_sha256": digest[f"{slug}.srt"], "files": digest, "speech_error_rate": meta.get("speech_error_rate"),
            "source_links": plan["source_links"], "plan_sha256": shared.sha(path), "commit": os.environ.get("GITHUB_SHA"), "run_id": os.environ.get("GITHUB_RUN_ID"),
            "technical_gate": "failed" if bad else "passed", "technical_problems": bad, "review": "pending", "status": "hold",
            "hold_reason": "needs the visual review and a Google grant for this exact channel", "staged_at": dt.datetime.now(SAST).isoformat(timespec="seconds")}
    mpath.write_text(json.dumps(item, indent=1, ensure_ascii=False)); print(json.dumps({k: item[k] for k in ("slug", "seconds", "sha256", "technical_gate")}))
    return [f"{slug}: {x}" for x in bad]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("media"); ap.add_argument("--date", required=True); ap.add_argument("--role", choices=["video", "short-1"])
    a = ap.parse_args(); failed = []
    for role in ([a.role] if a.role else ["video", "short-1"]):
        if (HERE / "plans" / a.date / f"{role}.json").exists():
            failed += one(a.media, a.date, role)
    if failed:
        print("GATE FAILED:\n  " + "\n  ".join(failed)); sys.exit(1)


if __name__ == "__main__":
    main()
