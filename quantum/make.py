#!/usr/bin/env python3
"""Make one 4K Quantum Cybersecurity video from a plan: 3D scenes drawn in code (scenes.py) + narration + captions.

    python3 quantum/make.py PLAN.json OUT_DIR          (PREVIEW=1 for one-third size)

Same method as onlynerds/make.py, with what this channel adds: a CONFIRMED / WHAT IF / WHAT TO DO badge and the source on screen in every scene,
captions in a strip that no picture may enter, and cues measured from the narration (each sentence is voiced on its own, so its start is exact).
Output: video.mp4, thumbnail.jpg, captions.srt, meta.json.
"""
import hashlib, json, os, re, subprocess, sys, wave
from functools import lru_cache
from pathlib import Path
import numpy as np
import engine as E
import scenes as S
import qthumb

KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
VOICE, SR, FPS = "af_bella", 24000, 30
LIMIT = {"short": 179.0, "long": 300.0}
SIZE = {"short": (2160, 3840), "long": (3840, 2160)}
FADE, PAD, BREATH = 0.4, 0.5, 0.26
HANDLE = "https://www.youtube.com/@QuantumCybersecurityHQ"
AUDIO = "highpass=f=70,loudnorm=I=-13:TP=-1.5:LRA=7,volume=1.6dB,alimiter=limit=0.76:level=false"   # lands at about -14 LUFS, YouTube's level, true peak under -1.5
BADGE = {"confirmed": ("CONFIRMED", "cyan"), "whatif": ("WHAT IF", "amber"), "guidance": ("WHAT TO DO", "green")}


def validate(plan):
    if plan.get("format") not in LIMIT:
        raise SystemExit("format must be short or long")
    out = []
    for n, s in enumerate(plan.get("scenes", []), 1):
        if s.get("type") not in S.SCENES or s["type"] in ("title", "outro"):
            raise SystemExit(f"scene {n}: unknown type {s.get('type')}")
        if s.get("status") not in BADGE or not s.get("source"):
            raise SystemExit(f"scene {n}: needs a status ({', '.join(BADGE)}) and a source")
        out.append({k: s.get(k) for k in ("type", "status", "source", "chapter", "cues", "reading_from")} | {"params": s.get("params") or {}, "say": " ".join(s["say"].split())})
    title = " ".join(plan["title"].split())
    end = {"type": "outro", "params": {}, "say": plan["outro_say"], "chapter": "Next incident", "cues": []}
    if plan.get("cold_open"):
        return plan["format"], title, out + [end]
    first = {"type": "title", "params": {"title": title}, "say": plan["hook"], "chapter": "Intro", "cues": plan.get("hook_cues") or [],
             "status": "confirmed", "source": plan["hook_source"]}
    return plan["format"], title, [first] + out + [end]


# ---------------------------------------------------------------- narration
_kokoro = None


def _speak(text):
    global _kokoro
    cache = Path(os.environ.get("TTS_CACHE", "/tmp/quantum-tts")) / (hashlib.sha256(f"{VOICE}|{text}".encode()).hexdigest()[:24] + ".npy")
    if cache.exists():
        return np.load(cache)
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(KOKORO_DIR / "kokoro.onnx"), str(KOKORO_DIR / "voices.bin"))
    a, sr = _kokoro.create(text, voice=VOICE, speed=1.0, lang="en-us")
    assert sr == SR
    a = np.asarray(a, np.float32)
    loud = np.flatnonzero(np.abs(a) > 0.012)              # trim the silence round the sentence: its start is then exact
    a = a[max(0, loud[0] - 480): loud[-1] + 1200]
    cache.parent.mkdir(parents=True, exist_ok=True); np.save(cache, a)
    return a


def sentences(say):
    return re.split(r"(?<=[.?!])\s+(?=[A-Z])", say)


def spoken(text):
    """Length of a stretch of text as heard, for places inside a sentence: letters, plus the pause at a comma or colon."""
    return sum(1 for c in text if c.isalnum()) + 0.35 * text.count(" ") + 5 * sum(text.count(c) for c in ",:;")


def narrate(scene):
    """scene["audio"], and scene["spans"] = (first char, last char, start s, end s) of each sentence, from the scene's start."""
    parts, spans, t, i = [], [], PAD, 0
    for x in sentences(scene["say"]):
        a = _speak(x); i = scene["say"].index(x, i)
        spans.append((i, i + len(x), t, t + len(a) / SR))
        parts += [a, np.zeros(int(BREATH * SR), np.float32)]; t += len(a) / SR + BREATH; i += len(x)
    scene["audio"] = np.concatenate(parts[:-1]); scene["spans"] = spans
    scene["dur"] = max(3.6, PAD * 2 + len(scene["audio"]) / SR)


def when(scene, char):
    """Second (from the scene's start) at which this character of the line is spoken."""
    for a, b, t0, t1 in scene["spans"]:
        if char < b:
            x = scene["say"][a:b]
            return t0 + (t1 - t0) * spoken(x[: max(0, char - a)]) / max(1, spoken(x))
    return scene["dur"]


def cue_times(scene):
    out, i = [], 0
    for c in scene.get("cues") or []:
        j = scene["say"].find(c, i)
        if j < 0:
            raise SystemExit(f"{scene['type']}: cue {c!r} is not in the line, or out of order")
        out.append(when(scene, j)); i = j
    return out


# ---------------------------------------------------------------- captions
def caption_chunks(scene, width):
    """The narrator's own words, a line at a time: (text, start, end)."""
    out = []
    for a, b, t0, t1 in scene["spans"]:
        x = scene["say"][a:b]; words = [(m.start(), m.group()) for m in re.finditer(r"(?:N H S|I T|X P)\b\S*|\S+", x)]      # spelled-out initials stay together
        lines, cur = [], [words[0]]
        for w in words[1:]:
            if w[0] + len(w[1]) - cur[0][0] > width or (cur[-1][1][-1] in ",:;" and w[0] - cur[0][0] > width * 0.55):
                lines.append(cur); cur = [w]
            else:
                cur.append(w)
        if lines and len(cur) == 1 and len(lines[-1]) > 2:      # no single word left alone on the last line
            cur.insert(0, lines[-1].pop())
        lines.append(cur)
        for n, l in enumerate(lines):
            s = when(scene, a + l[0][0]); e = when(scene, a + lines[n + 1][0][0]) if n + 1 < len(lines) else t1 + 0.12
            out.append((x[l[0][0]: l[-1][0] + len(l[-1][1])], s, e))
    return out


def on_screen(text):
    return text.replace("N H S", "NHS").replace("I T ", "IT ").replace("X P ", "XP ")


@lru_cache(8)
def _strip(text, W, H, fmt):
    size = int(min(W, H) * (0.050 if fmt == "long" else 0.052))
    s = E.text_surface(text, size, E.col("white"), "Bold", True, 0)
    room = W * (0.90 if fmt == "long" else 0.775)
    return s if s.get_width() <= room else E.text_surface(text, int(size * room / s.get_width()), E.col("white"), "Bold", True, 0)


def overlay(R, scene, t, fmt):
    """Logo, badge, source and caption: always in the same places, outside the box the pictures may use."""
    wide = fmt == "long"
    if scene["type"] not in ("title", "outro"):
        R.screen_logo("quantum-wordmark.png", 0.5, 0.045 if wide else 0.075, 0.036 if wide else 0.040, 0.9)
    if scene.get("status"):
        word, colour = BADGE[scene["status"]]; source = scene["source"]
        a = E.grow(t, 0.1, 0.4)
        k = scene.get("reading_from")                    # number of the cue from which the line is this channel's own view
        if k is not None and t >= scene["cue_t"][k] - 0.35:
            word, colour, source, a = "OUR READING", "amber", "Quantum Cybersecurity", E.grow(t, scene["cue_t"][k] - 0.35, 0.3)
        y = 0.128 if wide else 0.135
        R.badges = [(word, colour, a, source, y)]
    else:
        R.badges = []
    R.caption = next((x for x, s, e in scene["lines"] if s <= t < e), None)


def paint_overlay(R, fmt):
    """Drawn after the frame's 3D items, before the fade, so the words stay crisp."""
    c, W, H, u = R.ctx, R.W, R.H, min(R.W, R.H)
    x0, x1 = R.safe[0] * W, R.safe[2] * W
    for word, colour, a, source, y in R.badges:
        s = E.text_surface(word, int(u * 0.034), E.col(colour), "Black", True)
        q = E.text_surface(("" if word == "OUR READING" else "Source: ") + source, int(u * 0.027), (0.80, 0.88, 0.92), "SemiBold", False)
        if fmt == "long":
            c.set_source_surface(s, x0, H * y - s.get_height() / 2); c.paint_with_alpha(a)
            c.set_source_surface(q, x1 - q.get_width(), H * y - q.get_height() / 2); c.paint_with_alpha(a)
        else:
            c.set_source_surface(s, x0, H * y - s.get_height() / 2); c.paint_with_alpha(a)
            c.set_source_surface(q, x0, H * (y + 0.026) - q.get_height() / 2); c.paint_with_alpha(a)
    if R.caption:
        s = _strip(on_screen(R.caption), W, H, fmt)
        c.set_source_surface(s, R.cx - s.get_width() / 2, H * (0.838 if fmt == "long" else 0.715) - s.get_height() / 2); c.paint()
        if s.get_width() > x1 - x0:
            R.qc.add(f"caption too wide: {R.caption}")


BOX = {"long": (0.05, 0.175, 0.95, 0.785), "short": (0.06, 0.185, 0.84, 0.675)}      # where pictures and their labels may be


def new_renderer(W, H, fmt):
    R = E.Renderer(W, H); R.frame_safe = R.safe; R.safe = BOX[fmt]; R.badges, R.caption = [], None
    R.cx = W * (R.safe[0] + R.safe[2]) / 2; R.cy = H * (R.safe[1] + R.safe[3]) / 2; R.bg = R._background()
    return R


def draw(R, scene, t, fmt, fade=1.0):
    p = dict(scene["params"], cues=scene["cue_t"], format=fmt)
    S.SCENES[scene["type"]](R, t, scene["dur"], p)
    overlay(R, scene, t, fmt)
    R.frame(1.0); paint_overlay(R, fmt)
    if fade < 1:
        R.ctx.set_source_surface(R.bg, 0, 0); R.ctx.paint_with_alpha(1 - max(0.0, fade))
    R.surface.flush()
    return R.surface.get_data()


def fit(R, scene, fmt):
    R.auto_fit(S.SCENES[scene["type"]], scene["dur"], dict(scene["params"], cues=scene["cue_t"], format=fmt), samples=24)


def prepare(plan):
    fmt, title, sc = validate(plan)
    start = 0.0
    for s in sc:
        narrate(s); s["cue_t"] = cue_times(s); s["lines"] = caption_chunks(s, 44 if fmt == "long" else 24)
        s["dur"] = round(s["dur"] * FPS) / FPS; s["start"] = start; start += s["dur"]
    if start > LIMIT[fmt]:
        raise SystemExit(f"too long: {start:.0f} s (limit {LIMIT[fmt]:.0f})")
    return fmt, title, sc, start


# ---------------------------------------------------------------- text for YouTube
def stamp(sec):
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


def srt(sc):
    f = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
    rows = [(s["start"] + a, s["start"] + b, on_screen(x)) for s in sc for x, a, b in s["lines"]]
    return "\n".join(f"{n}\n{f(a)} --> {f(b - .02)}\n{x}\n" for n, (a, b, x) in enumerate(rows, 1))


def describe(plan, fmt, sc, total):
    kw = plan["keywords"]
    parts = [plan["summary"]]
    if fmt == "long":
        parts.append("Chapters\n" + "\n".join(f"{stamp(s['start'])} {s['chapter']}" for s in sc if s["type"] != "outro"))
    parts.append("WHAT IF scenes are our own simulation, not history.")
    parts.append("Sources\n" + "\n".join(plan["source_links"]))
    parts.append("Full narration\n" + "\n".join(on_screen(s["say"]) for s in sc))
    if fmt == "short":
        parts.append(f"Subscribe: {HANDLE}")
    tags_h = ["#WannaCry", "#Cybersecurity", "#Ransomware", "#QuantumCybersecurity"] + (["#Shorts"] if fmt == "short" else [])
    parts.append(" ".join(plan.get("hashtags") or tags_h))
    d = "\n\n".join(parts).replace("<", "").replace(">", "")
    if len(d.encode()) > 4990:
        raise SystemExit(f"description too long: {len(d.encode())} bytes")
    return {"title": plan["seo_title"] + (" #shorts" if fmt == "short" else ""), "description": d,
            "tags": list(dict.fromkeys(kw + ["cybersecurity", "cyber attack", "information security", "Quantum Cybersecurity"])),
            "format": fmt, "seconds": round(total, 1), "transcript": [on_screen(s["say"]) for s in sc]}


def main():
    plan = json.loads(Path(sys.argv[1]).read_text()); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    fmt, title, sc, total = prepare(plan)
    W, H = SIZE[fmt]
    if os.environ.get("PREVIEW"):
        W, H = W // 3, H // 3
    meta = describe(plan, fmt, sc, total)
    print(f"{fmt} {W}x{H} {len(sc)} scenes, {total:.1f}s", flush=True)
    pcm = np.zeros(int(total * SR) + 1, np.float32)
    for s in sc:
        k = int((s["start"] + PAD) * SR); pcm[k: k + len(s["audio"])] = s["audio"]
    pcm = (pcm / np.abs(pcm).max() * 0.89 * 32767).astype(np.int16)
    with wave.open(str(OUT / "raw.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "raw.wav"), "-af",
                    AUDIO, "-ar", "48000", str(OUT / "voice.wav")], check=True)
    R = new_renderer(W, H, fmt)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{R.surface.get_stride() // 4}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "voice.wav"), "-vf", f"crop={W}:{H}:0:0,format=yuv420p", "-c:v", "libx264",
                           "-preset", os.environ.get("X264_PRESET", "veryfast"), "-crf", "19", "-maxrate", "30M", "-bufsize", "60M", "-profile:v", "high",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(OUT / "video.mp4")], stdin=subprocess.PIPE)
    qc = []
    for s in sc:
        fit(R, s, fmt); R.qc = set(); n = int(round(s["dur"] * FPS))
        if R.fit_s < 0.5:
            qc.append(f"{s['type']} scene had to shrink to {R.fit_s:.0%}")
        for i in range(n):
            t = i / FPS
            ff.stdin.write(draw(R, s, t, fmt, min(1.0, 1.0 if s is sc[0] else t / FADE, (s["dur"] - t) / FADE)))
        qc += [f"{s['type']}: {x}" for x in sorted(R.qc)]
        print(f"  {s['type']:<12}{s['dur']:5.1f}s  fit {R.fit_s:.2f}", flush=True)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    qthumb.draw(plan, fmt).save(OUT / "thumbnail.jpg", quality=92)
    (OUT / "captions.srt").write_text(srt(sc))
    meta["qc"] = qc
    meta["scenes"] = [{k: s.get(k) for k in ("type", "status", "source", "say", "params")} | {"start": round(s["start"], 2), "dur": round(s["dur"], 2),
                      "cues": dict(zip(s.get("cues") or [], [round(x, 2) for x in s["cue_t"]]))} for s in sc]
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print("done")


if __name__ == "__main__":
    main()
