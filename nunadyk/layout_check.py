#!/usr/bin/env python3
"""Layout check for a Nuna Gaming Did you know? plan: every scene at three moments, drawn small, with the phone/desktop safe area
outlined in red. Usage: python3 nunadyk/layout_check.py PLAN.json OUT.jpg
Look at the sheet: nothing may cross the red box, overlap, or be too small to read."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util
_s = importlib.util.spec_from_file_location("nuna_make", Path(__file__).resolve().parent / "make.py")
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
N, validate = _m.N, _m.validate


def main():
    plan = json.loads(Path(sys.argv[1]).read_text())
    fmt, title, scenes = validate(plan)
    W, H = (360, 640) if fmt == "short" else (640, 360)
    tiles = []
    for s in scenes:
        R = N.Renderer(W, H); dur = 10.0; fn = N.SCENES[s["type"]]
        R.auto_fit(fn, dur, s["params"]); R.qc = set()
        for t in (1.5, 5.0, 8.5):
            fn(R, t, dur, s["params"])
            if s["type"] not in ("title", "outro"):
                R.screen_logo("onlynerds/onlynerds-wordmark-white.png", 0.5, 0.045 if W >= H else 0.06, 0.035, 0.85)
            buf = np.frombuffer(R.frame(), np.uint8).reshape(H, -1)[:, :W * 4].reshape(H, W, 4)
            im = Image.fromarray(buf[..., [2, 1, 0]].copy()); d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = R.safe
            d.rectangle([x0 * W, y0 * H, x1 * W, y1 * H], outline=(255, 0, 0))
            note = f"{s['type']} t={t} fit={R.fit_s:.2f}" + (" QC:" + ";".join(sorted(R.qc)) if R.qc else "")
            d.text((4, H - 14), note[:90], fill=(255, 255, 0)); tiles.append(im)
    cols = 9 if fmt == "short" else 6
    S = Image.new("RGB", (cols * W, ((len(tiles) + cols - 1) // cols) * H))
    for i, im in enumerate(tiles):
        S.paste(im, ((i % cols) * W, (i // cols) * H))
    S.save(sys.argv[2], quality=80)
    print(sys.argv[2])


if __name__ == "__main__":
    main()
