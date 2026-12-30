#!/usr/bin/env python3
"""Stills before any render: python3 quantum/sheet.py PLAN.json OUT.jpg [--scene TYPE] [--full]
Each scene just after every cue and near its end, with captions and badge as in the video; red = the box pictures must stay in.
--scene shows one scene; --full writes 1920-wide stills OUT-<n>.jpg instead of a sheet."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import make as M


def still(R, s, t, fmt):
    b = np.frombuffer(M.draw(R, s, t, fmt), np.uint8).reshape(R.H, -1)[:, : R.W * 4].reshape(R.H, R.W, 4)
    return Image.fromarray(b[..., [2, 1, 0]].copy())


def main():
    a = sys.argv[1:]; full = "--full" in a; only = a[a.index("--scene") + 1] if "--scene" in a else None
    fmt, _, sc, total = M.prepare(json.loads(Path(a[0]).read_text()))
    print(f"{total:.1f} s"); tiles = []
    W, H = ((1920, 1080) if full else (640, 360)) if fmt == "long" else ((1080, 1920) if full else (300, 534))
    for s in sc:
        if only and s["type"] != only:
            continue
        R = M.new_renderer(W, H, fmt); M.fit(R, s, fmt); R.qc = set()
        ts = [min(c + 0.9, s["dur"] - 0.5) for c in s["cue_t"]] or [s["dur"] * 0.5]
        for t in ts + [s["dur"] - 0.45]:
            im = still(R, s, t, fmt); d = ImageDraw.Draw(im); x0, y0, x1, y1 = R.safe
            if not full:
                d.rectangle([x0 * W, y0 * H, x1 * W, y1 * H], outline=(200, 0, 0))
                d.text((4, H - 12), f"{s['type']} t={t:.1f}/{s['dur']:.1f} fit={R.fit_s:.2f}", fill=(255, 255, 0))
            tiles.append((s["type"], im))
        print(f"{s['type']:<12} {s['dur']:5.1f}s fit {R.fit_s:.2f} cues {[round(c, 1) for c in s['cue_t']]} {sorted(R.qc) or ''}")
    if full:
        for n, (_, im) in enumerate(tiles):
            im.save(f"{a[1][:-4]}-{n}.jpg", quality=88)
        return
    rows = [[im for k, im in tiles if k == t] for t in dict.fromkeys(k for k, _ in tiles)]; cols = max(map(len, rows))
    sheet = Image.new("RGB", (cols * W, len(rows) * H), (40, 40, 40))
    for y, r in enumerate(rows):
        for x, im in enumerate(r):
            sheet.paste(im, (x * W, y * H))
    sheet.save(a[1], quality=82)


if __name__ == "__main__":
    main()
