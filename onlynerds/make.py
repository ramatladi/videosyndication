#!/usr/bin/env python3
"""Make a 4K Only Nerds explainer video from a scene plan: code-rendered 3D scenes (nerd3d.py) + Kokoro narration.

Sello, 12 Dec 2026: 3D and other-dimension explainers for the dedicated YouTube
channel Only Nerds (@OnlyNerdsHQ), 2 Shorts (vertical, max 2:59) and 1 regular video (16:9, max 5:00) a day;
once a week the video is a "deep" one of 8-10 minutes (Sello, 25 Dec 2026). Channel standard (11 Dec 2026):
4K, narrator only with no caption/dictation text on screen, official logo, fits every screen.

Usage: python3 onlynerds/make.py PLAN.json OUT_DIR
Input: PLAN.json  {"format": "short"|"long"|"deep", "title", "field", "hook", "summary", "tags", "scenes": [{"type", "params", "say"}]}
Output: OUT_DIR/video.mp4, OUT_DIR/thumbnail.jpg, OUT_DIR/meta.json (see GUIDE.md)
"""
import hashlib, json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
import nerd3d as N
import thumb

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
VOICE = os.environ.get("KOKORO_VOICE", "af_heart")
SR = 24000
FPS = int(os.environ.get("FPS", "30"))
LIMIT = {"short": 179.0, "long": 300.0, "deep": 599.0}
SIZE = {"short": (2160, 3840), "long": (3840, 2160), "deep": (3840, 2160)}  # 4K
FADE = 0.45
PAD = 0.55


def validate(plan):
    fmt = plan.get("format") if plan.get("format") in LIMIT else "short"
    scenes = []
    for s in plan.get("scenes", []):
        if not isinstance(s, dict) or s.get("type") not in N.SCENES or s.get("type") in ("title", "outro", "sponsor"):
            continue
        say = " ".join(str(s.get("say", "")).split())[:600]
        if not say:
            continue
        params = s.get("params") if isinstance(s.get("params"), dict) else {}
        scenes.append({"type": s["type"], "params": params, "say": say,
                       "chapter": " ".join(str(s.get("chapter", "")).split())[:60]})
    if not scenes:
        raise SystemExit("plan has no usable scenes")
    title = " ".join(str(plan.get("title", "")).split())[:110]
    intro = {"type": "title", "params": {"title": title, "field": str(plan.get("field", ""))[:40]},
             "say": " ".join(str(plan.get("hook") or title).split())[:300], "chapter": "Intro"}
    if plan.get("sponsor"):  # {"name": "Contifield", "logo": "contifield/wordmark-white.png", "site": "contifield.com", "say": "..."}
        sp = plan["sponsor"]
        scenes.append({"type": "sponsor", "params": {k: sp.get(k, "") for k in ("name", "logo", "site")}, "say": sp["say"], "chapter": "Sponsor"})
    outro = {"type": "outro", "params": {}, "say": str(plan.get("outro_say") or "Follow Only Nerds for a new discovery explained every day.")[:200],
             "chapter": "Follow Only Nerds"}
    if plan.get("opening"):  # the video's own pictures behind the title instead of the wireframe (sims.s_opening), there from the first frame
        intro["params"]["opening"] = plan["opening"]
    if plan.get("cold_open"):  # no title card: the hook is the first words of the first scene, and its picture is there in the first frame
        return fmt, title, scenes + [outro]
    return fmt, title, [intro] + scenes + [outro]


def first_sentence(say):
    return re.split(r"(?<=[.?!])\s+(?=[A-Z])", say.strip())[0]


def stamp(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def describe(plan, fmt, title, scenes, total):
    """SEO title, description (summary, chapters, full narration, hashtags) and tags (Sello, 12 Dec 2026)."""
    field = str(plan.get("field") or "Science")
    keywords = [str(k).strip() for k in plan.get("keywords") or plan.get("tags") or [] if str(k).strip()]
    seo_title = " ".join(str(plan.get("seo_title") or title).split())
    yt_title = (seo_title[:90] + (" #shorts" if fmt == "short" else ""))[:100]
    summary = " ".join(str(plan.get("summary") or title).split())
    parts = [summary]
    if plan.get("sponsor"):  # a sponsor is always declared in the text as well as on screen
        parts.append(f"Sponsored by {plan['sponsor']['name']}: https://{plan['sponsor']['site']}")
    if keywords:
        parts.append("In this " + ("Short" if fmt == "short" else "video") + ": " + ", ".join(keywords[:8]) + ".")
    if fmt != "short":  # YouTube chapters: first at 0:00, at least three, each 10 s or longer
        ch, last = [], -99
        for s in scenes:
            if s["start"] - last >= 10 or not ch:
                name = s.get("chapter") or " ".join(s["say"].split()[:6]).rstrip(",.;:") + "…"
                ch.append(f"{stamp(s['start'])} {name}"); last = s["start"]
        if len(ch) >= 3:
            parts.append("Chapters\n" + "\n".join(ch))
    if fmt == "deep":  # 8-10 minutes of narration is about 7,000 characters; YouTube allows 5,000, so the main line of each scene
        parts.append("What the video says\n" + "\n".join(first_sentence(s["say"]) for s in scenes[:-1]))
    else:
        parts.append("Full narration\n" + "\n\n".join(s["say"] for s in scenes))
    parts.append(f"Only Nerds explains new discoveries and inventions in {field.lower()}, science and technology, drawn in 3D. "
                 "Subscribe for a new discovery explained every day: https://www.youtube.com/@OnlyNerdsHQ")
    tags_h = ["#" + "".join(x.title().split()) for x in [field] + keywords[:2] if x] + ["#Science", "#OnlyNerds"]
    if fmt == "short":
        tags_h.append("#Shorts")
    seen, uniq = set(), []
    for h in tags_h:
        h = "".join(ch for ch in h if ch.isalnum() or ch == "#")
        if h.lower() not in seen and len(h) > 2:
            seen.add(h.lower()); uniq.append(h)
    parts.append(" ".join(uniq[:6]))
    desc = "\n\n".join(parts)
    # The narration is never cut (Sello, 24 Dec 2026): keywords, chapters, then sources give way.
    for start in ("In this ", "Chapters\n", "Sources\n"):
        if len(desc.encode()) > 4900:
            parts = [x for x in parts if not x.startswith(start)]
            desc = "\n\n".join(parts)
    if len(desc.encode()) > 5000:
        raise SystemExit(f"DESCRIPTION TOO LONG ({len(desc.encode())} bytes): shorten the narration")
    desc = desc.replace("<", "").replace(">", "")  # YouTube rejects angle brackets
    tags, seen = [], set()
    for t in keywords + [field, "science explained", "3D explainer", "science news", "new discovery", "Only Nerds"]:
        t = t.replace("<", "").replace(">", "")
        if t.lower() not in seen:
            seen.add(t.lower()); tags.append(t)
    return {"title": yt_title.replace("<", "").replace(">", ""), "description": desc, "tags": tags,
            "format": fmt, "feature_id": plan.get("feature_id"), "seconds": round(total, 1),
            "transcript": [s["say"] for s in scenes]}


_kokoro = None


def said(text):
    """The sounds of a line: a corrected pronunciation makes new audio instead of reusing the old."""
    sys.path.append(str(HERE.parent))
    from speech import lines
    return lines(text) or text


def tts(text):
    """Narration for one line; set TTS_CACHE to a folder to reuse unchanged lines when a plan is rendered again."""
    cache = os.environ.get("TTS_CACHE")
    f = Path(cache) / (hashlib.sha256(f"{VOICE}|{said(text)}".encode()).hexdigest()[:24] + ".npy") if cache else None
    if f and f.exists():
        return np.load(f)
    out = _speak(text)
    if f:
        f.parent.mkdir(parents=True, exist_ok=True); np.save(f, out)
    return out


def _speak(text):
    global _kokoro
    if _kokoro is None:
        sys.path.append(str(HERE.parent))
        from speech import Kokoro   # says years, money, acronyms and names as people do
        _kokoro = Kokoro(str(KOKORO_DIR / "kokoro.onnx"), str(KOKORO_DIR / "voices.bin"))
    samples, sr = _kokoro.create(text, voice=VOICE, speed=1.0, lang="en-us")
    if sr != SR:
        idx = np.linspace(0, len(samples) - 1, int(len(samples) * SR / sr))
        samples = np.interp(idx, np.arange(len(samples)), samples)
    return np.asarray(samples, np.float32)


def main():
    global OUT
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    plan = json.loads(Path(sys.argv[1]).read_text())
    OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    fmt, title, scenes = validate(plan)
    W, H = SIZE[fmt]
    if os.environ.get("PREVIEW"):
        W, H = W // 3, H // 3
    # narration first: each scene lasts as long as its line plus a breath
    for s in scenes:
        s["audio"] = tts(s["say"])
        s["dur"] = max(2.8, len(s["audio"]) / SR + PAD * 2)
    if fmt == "deep" and sum(s["dur"] for s in scenes) < 480:
        raise SystemExit(f"DEEP VIDEO TOO SHORT: {sum(s['dur'] for s in scenes):.0f}s, it must run 8-10 minutes (480-599 s): add scenes")
    if fmt == "deep" and sum(s["dur"] for s in scenes) > LIMIT[fmt]:
        raise SystemExit(f"DEEP VIDEO TOO LONG: {sum(s['dur'] for s in scenes):.0f}s, it must run 8-10 minutes (480-599 s): cut narration")
    while sum(s["dur"] for s in scenes) > LIMIT[fmt] and len(scenes) > 3:
        scenes.pop(-2)  # drop the last explanatory scene, keep the outro
    total = sum(s["dur"] for s in scenes)
    print(f"{fmt} {W}x{H} {len(scenes)} scenes, {total:.1f}s")
    audio = np.concatenate([np.concatenate([np.zeros(int(PAD * SR), np.float32), s["audio"],
                                            np.zeros(int(round(s["dur"] * SR)) - len(s["audio"]) - int(PAD * SR), np.float32)]) for s in scenes])
    peak = float(np.abs(audio).max()) or 1.0
    pcm = (np.clip(audio / peak * 0.89, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(OUT / "raw.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    # YouTube plays everything at about -14 LUFS: master the voice there, true peak under -1.5 dB (no clipping)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "raw.wav"), "-af",
                    "highpass=f=70,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.70:level=false", "-ar", str(SR), str(OUT / "voice.wav")], check=True)

    R = N.Renderer(W, H)
    stride = R.surface.get_stride()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{stride // 4}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "voice.wav"), "-vf", f"crop={W}:{H}:0:0,format=yuv420p",
                           "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "veryfast"), "-crf", "20", "-maxrate", "24M", "-bufsize", "48M", "-profile:v", "high",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(OUT / "video.mp4")],
                          stdin=subprocess.PIPE)
    frames = 0
    qc = []
    start = 0.0
    for s in scenes:
        n = int(round(s["dur"] * FPS))
        fn = N.SCENES[s["type"]]
        R.auto_fit(fn, s["dur"], s["params"])  # keep the whole scene inside the safe area on phones and desktops
        s["start"] = start; start += n / FPS
        if R.fit_s < 0.5:
            qc.append(f"{s['type']} scene had to shrink to {R.fit_s:.0%} to fit the screen (too small on phones)")
        R.qc = set()
        for i in range(n):
            t = i / FPS
            fade = min(1.0, 1.0 if (plan.get("cold_open") or plan.get("opening")) and s is scenes[0] else t / FADE, (s["dur"] - t) / FADE)
            fn(R, t, s["dur"], s["params"])
            if s["type"] not in ("title", "outro"):
                R.screen_logo("onlynerds/onlynerds-wordmark-white.png", 0.5, 0.045 if W >= H else 0.06, 0.035, 0.85)
            ff.stdin.write(R.frame(fade))
            frames += 1
        qc += [f"{s['type']} scene: {x}" for x in sorted(R.qc)]
        print(f"  {s['type']:<11} {s['dur']:5.1f}s  fit {R.fit_s:.2f}", flush=True)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")

    # thumbnail: one real scene, large, on a bright background with a few big words (thumb.py; Sello, 25 Dec 2026)
    thumb.draw(plan, *((1280, 720) if W >= H else (720, 1280))).save(OUT / "thumbnail.jpg", quality=90)

    meta = describe(plan, fmt, title, scenes, total)
    meta["qc"] = qc
    meta["scenes"] = [{"type": s["type"], "start": round(s["start"], 2), "dur": round(s["dur"], 2), "say": s["say"],
                       "params": s["params"]} for s in scenes]
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print("done", frames, "frames")


if __name__ == "__main__":
    main()
