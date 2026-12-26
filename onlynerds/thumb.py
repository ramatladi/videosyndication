"""Bright, readable Only Nerds thumbnail: one real scene drawn large on a vivid background, with 2-5 big words.

Sello, 25 Dec 2026: the old thumbnail was the dark title card. The plan may choose the picture and the words:
    "thumb": {"scene": 3, "text": "SEES INSIDE SNOW", "at": 0.7}   ("zoom": 1.5 enlarges a scene whose subject is small in its frame;
    "ground": 0 violet, 1 red, 2 blue, 3 green chooses the background when the usual one is too close to the subject's colour)
scene = 1-based number in the plan's "scenes"; text = 2-5 words (max 26 characters); at = how far into the scene (0-1).
Left out, the most picture-like scene and the first words of the on-screen title are used.

    python3 onlynerds/thumb.py PLAN.json OUT.jpg      (preview, about a second)
"""
import json, math, sys
from pathlib import Path
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw
import nerd3d as N

# scenes that make a picture on their own, best first; text-only scenes (stat, versus) come last
PICTURES = ["threebody", "robot", "vortex", "globe", "lattice", "surface", "orbits", "helix", "lorenz", "star", "race", "cone", "shells", "network",
            "molecule", "cells", "wave", "signals", "dimensions", "chip", "particles", "trace", "tally", "loop", "curve", "bars", "versus", "stat"]
# (glow, middle, edge): saturated but dark enough at the edges for white text and light-coloured objects
GROUNDS = [((0.55, 0.42, 1.0), (0.30, 0.13, 0.86), (0.13, 0.03, 0.48)), ((0.98, 0.42, 0.55), (0.80, 0.09, 0.36), (0.38, 0.02, 0.24)),
           ((0.20, 0.62, 1.0), (0.05, 0.28, 0.88), (0.02, 0.09, 0.45)), ((0.10, 0.80, 0.66), (0.00, 0.48, 0.48), (0.00, 0.19, 0.27))]
SMALL = {"a", "an", "and", "for", "from", "how", "in", "is", "of", "on", "the", "this", "to", "what", "why", "with"}


def words(plan):
    text = " ".join(str((plan.get("thumb") or {}).get("text") or "").split())
    if not text:
        kept = [w.strip(",.:;?!") for w in str(plan.get("title") or "").split() if w.lower().strip(",.:;?!") not in SMALL]
        while kept and (len(kept) > 4 or len(" ".join(kept)) > 26):
            kept.pop()
        text = " ".join(kept) or "NEW DISCOVERY"
    return text.upper()


def problems(plan):
    t = plan.get("thumb") or {}
    out = []
    if t.get("text") and not (2 <= len(str(t["text"]).split()) <= 5 and len(str(t["text"])) <= 26):
        out.append("thumb text must be 2-5 words, at most 26 characters")
    if t.get("scene") is not None and not (isinstance(t["scene"], int) and 1 <= t["scene"] <= len(plan.get("scenes", []))):
        out.append("thumb scene must be the number of one of the plan's scenes")
    return out


def pick(plan):
    sc = [s for s in plan["scenes"] if s.get("type") in N.SCENES]
    n = (plan.get("thumb") or {}).get("scene")
    if isinstance(n, int) and 1 <= n <= len(plan["scenes"]) and plan["scenes"][n - 1].get("type") in N.SCENES:
        return plan["scenes"][n - 1]
    return min(sc, key=lambda s: PICTURES.index(s["type"]) if s["type"] in PICTURES else 99)


def ground(W, H, cx, cy, key, n=None):
    glow, mid, edge = GROUNDS[(sum(map(ord, key)) if n is None else int(n)) % len(GROUNDS)]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, max(W, H) * 0.85)
    for at, colour in ((0, glow), (0.38, mid), (1, edge)):
        g.add_color_stop_rgb(at, *colour)
    c.set_source(g); c.paint()
    for i in range(0, 24, 2):  # soft rays from behind the object
        a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
        c.move_to(cx, cy)
        for x in (a, b):
            c.line_to(cx + 2 * W * math.cos(x) + 2 * H * math.cos(x), cy + 2 * (W + H) * math.sin(x))
        c.close_path(); c.set_source_rgba(1, 1, 1, 0.05); c.fill()
    return s


def draw(plan, W, H):
    wide = W >= H
    box = (0.47, 0.05, 0.98, 0.95) if wide else (0.05, 0.36, 0.95, 0.93)
    R = N.Renderer(W, H)
    R.cx, R.cy = W * (box[0] + box[2]) / 2, H * (box[1] + box[3]) / 2
    R.bg = ground(W, H, R.cx, R.cy, str(plan.get("title")), (plan.get("thumb") or {}).get("ground"))
    R.safe = box
    R.label = lambda *a, **k: None                       # labels are unreadable at thumbnail size
    s = pick(plan)
    text_scene = s["type"] in ("stat", "versus", "bars", "curve", "tally")
    if text_scene:
        R.label = N.Renderer.label.__get__(R)
    fn, params = N.SCENES[s["type"]], s.get("params") or {}
    dur = 10.0
    t = dur * min(0.95, max(0.1, float((plan.get("thumb") or {}).get("at") or 0.7)))
    if not text_scene:
        R.screen_text = lambda *a, **k: None
    fn(R, t, dur, params)
    b = R.measure()
    if b:  # as large as the picture's half of the frame allows
        x0, y0, x1, y1 = b[:4]
        k = min((box[2] - box[0]) * W / max(1, x1 - x0), (box[3] - box[1]) * H / max(1, y1 - y0), 3.0) * float((plan.get("thumb") or {}).get("zoom") or 1)
        R.fit_s = k
        R.fit_dx, R.fit_dy = -((x0 + x1) / 2 - R.cx) * k, -((y0 + y1) / 2 - R.cy) * k
    fn(R, t, dur, params)
    if not text_scene:
        R.overlays = []
    buf = np.frombuffer(R.frame(), np.uint8).reshape(H, -1)[:, : W * 4].reshape(H, W, 4)
    im = Image.fromarray(buf[..., [2, 1, 0]].copy())
    # big words: left half (video) or top third (Short), white with the last line in yellow
    d = ImageDraw.Draw(im)
    tx0, ty0, tx1, ty1 = (0.04, 0.10, 0.50, 0.86) if wide else (0.06, 0.07, 0.94, 0.35)
    tw, th = (tx1 - tx0) * W, (ty1 - ty0) * H
    ws = words(plan).split()
    best = None
    for cut in range(1, 2 ** (len(ws) - 1) + 1):         # every way to break the words into lines
        lines, cur = [], [ws[0]]
        for i, w in enumerate(ws[1:]):
            if (cut - 1) >> i & 1:
                lines.append(" ".join(cur)); cur = [w]
            else:
                cur.append(w)
        lines.append(" ".join(cur))
        size = int(min(th / (len(lines) * 1.06), 0.24 * min(W, H)))
        widest = max(N._font(size, "Black").getlength(l) for l in lines)
        size = int(size * min(1.0, tw / widest))
        if best is None or size > best[0]:
            best = (size, lines)
    size, lines = best
    ft = N._font(size, "Black"); lh = size * 1.06
    y = ty0 * H + (th - lh * len(lines)) / 2
    for i, l in enumerate(lines):
        x = tx0 * W if wide else (W - ft.getlength(l)) / 2
        d.text((x, y + i * lh), l, font=ft, fill=(255, 224, 40) if i == len(lines) - 1 else (255, 255, 255),
               stroke_width=max(3, int(size * 0.07)), stroke_fill=(8, 8, 24))
    logo = Image.open(N.BRAND_DIR / "onlynerds/onlynerds-wordmark-white.png").convert("RGBA")
    h = int(0.055 * min(W, H)); logo = logo.resize((int(logo.width * h / logo.height), h), Image.LANCZOS)
    im.paste(logo, (int(0.04 * W), int(0.90 * H)) if wide else ((W - logo.width) // 2, int(0.945 * H)), logo)
    return im


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text())
    draw(plan, *((720, 1280) if plan.get("format") == "short" else (1280, 720))).save(sys.argv[2], quality=90)
    print("; ".join(problems(plan)) or "ok")
