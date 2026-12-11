#!/usr/bin/env python3
"""Make a 4K Only Nerds explainer video from a scene plan: code-rendered 3D scenes (nerd3d.py) + Kokoro narration.

Sello, 12 Dec 2026: 3D and other-dimension explainers for the dedicated YouTube
channel Only Nerds (@OnlyNerdsHQ), 2 Shorts (vertical, max 2:59) and 1 regular video (16:9, max 5:00) a day. Channel standard (11 Dec 2026):
4K, narrator only with no caption/dictation text on screen, official logo, fits every screen.

Usage: python3 onlynerds/make.py PLAN.json OUT_DIR
Input: PLAN.json  {"format": "short"|"long", "title", "field", "hook", "summary", "tags", "scenes": [{"type", "params", "say"}]}
Output: OUT_DIR/video.mp4, OUT_DIR/thumbnail.jpg, OUT_DIR/meta.json (see GUIDE.md)
"""
import json, os, subprocess, sys, wave
from pathlib import Path
import numpy as np
import nerd3d as N

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
VOICE = os.environ.get("KOKORO_VOICE", "af_heart")
SR = 24000
FPS = int(os.environ.get("FPS", "30"))
LIMIT = {"short": 179.0, "long": 300.0}
SIZE = {"short": (2160, 3840), "long": (3840, 2160)}  # 4K
FADE = 0.45
PAD = 0.55


def validate(plan):
    fmt = plan.get("format") if plan.get("format") in LIMIT else "short"
    scenes = []
    for s in plan.get("scenes", []):
        if not isinstance(s, dict) or s.get("type") not in N.SCENES or s.get("type") in ("title", "outro"):
            continue
        say = " ".join(str(s.get("say", "")).split())[:600]
        if not say:
            continue
        params = s.get("params") if isinstance(s.get("params"), dict) else {}
        scenes.append({"type": s["type"], "params": params, "say": say})
    if not scenes:
        raise SystemExit("plan has no usable scenes")
    title = " ".join(str(plan.get("title", "")).split())[:110]
    intro = {"type": "title", "params": {"title": title, "field": str(plan.get("field", ""))[:40]},
             "say": " ".join(str(plan.get("hook") or title).split())[:300]}
    outro = {"type": "outro", "params": {}, "say": str(plan.get("outro_say") or "Follow Only Nerds for a new discovery explained every day.")[:200]}
    return fmt, title, [intro] + scenes + [outro]


_kokoro = None


def tts(text):
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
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
    while sum(s["dur"] for s in scenes) > LIMIT[fmt] and len(scenes) > 3:
        scenes.pop(-2)  # drop the last explanatory scene, keep the outro
    total = sum(s["dur"] for s in scenes)
    print(f"{fmt} {W}x{H} {len(scenes)} scenes, {total:.1f}s")
    audio = np.concatenate([np.concatenate([np.zeros(int(PAD * SR), np.float32), s["audio"],
                                            np.zeros(int(round(s["dur"] * SR)) - len(s["audio"]) - int(PAD * SR), np.float32)]) for s in scenes])
    peak = float(np.abs(audio).max()) or 1.0
    pcm = (np.clip(audio / peak * 0.89, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(OUT / "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

    R = N.Renderer(W, H)
    stride = R.surface.get_stride()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{stride // 4}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "voice.wav"), "-vf", f"crop={W}:{H}:0:0,format=yuv420p",
                           "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "veryfast"), "-crf", "20", "-maxrate", "24M", "-bufsize", "48M", "-profile:v", "high",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(OUT / "video.mp4")],
                          stdin=subprocess.PIPE)
    frames = 0
    for s in scenes:
        n = int(round(s["dur"] * FPS))
        fn = N.SCENES[s["type"]]
        for i in range(n):
            t = i / FPS
            fade = min(1.0, t / FADE, (s["dur"] - t) / FADE)
            fn(R, t, s["dur"], s["params"])
            if s["type"] not in ("title", "outro"):
                R.screen_logo("onlynerds/onlynerds-wordmark-white.png", 0.5, 0.045 if W >= H else 0.06, 0.035, 0.85)
            ff.stdin.write(R.frame(fade))
            frames += 1
        print(f"  {s['type']:<11} {s['dur']:5.1f}s", flush=True)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")

    # thumbnail: the opening card at full brightness, 1280 px on the long side (YouTube's 2 MB limit)
    tw, th = (1280, 720) if W >= H else (720, 1280)
    T = N.Renderer(tw, th)
    N.SCENES["title"](T, 3.0, 6, scenes[0]["params"])
    buf = np.frombuffer(T.frame(), np.uint8).reshape(th, -1)[:, : tw * 4].reshape(th, tw, 4)
    from PIL import Image
    Image.fromarray(buf[..., [2, 1, 0]]).save(OUT / "thumbnail.jpg", quality=90)

    field = plan.get("field", "Science")
    desc = (f"{plan.get('summary') or title}\n\n"
            f"Only Nerds explains new discoveries and inventions in {field.lower()} and every other field, drawn in 3D.\n"
            f"Subscribe: https://www.youtube.com/@OnlyNerdsHQ\n\n"
            f"#{''.join(field.split())} #science #OnlyNerds" + (" #shorts" if fmt == "short" else ""))
    meta = {"title": (title[:90] + (" #shorts" if fmt == "short" else ""))[:100], "description": desc[:4900],
            "tags": ["Only Nerds", field, "science explained", "3D explainer"] + [str(x) for x in plan.get("tags", [])][:8],
            "format": fmt, "feature_id": plan.get("feature_id"), "seconds": round(total, 1)}
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print("done", frames, "frames")


if __name__ == "__main__":
    main()
