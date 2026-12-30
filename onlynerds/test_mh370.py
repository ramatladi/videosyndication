"""The MH370 film: its numbers come from the committed runs, and every scene draws."""
import json, re, sys
from pathlib import Path
import numpy as np, pytest
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import nerd3d as N, mh370 as M
PLAN = json.loads((HERE / "plans/2026-12-30/mh370.json").read_text()); D, H = M._d(), M._hit()


def test_last_ring_matches_the_published_arc():      # official reports put the 7th arc near 93 E at 35 S
    r = D["rings"][6]; r = r[r[:, 0] > 80]; assert abs(r[np.argmin(np.abs(r[:, 1] + 35)), 0] - 93) < .4


def test_spoken_numbers_come_from_the_runs():
    s, l = H["steep_brk"][-1], H["shallow_brk"][-1]; assert .5 < s < .6 and .035 < l < .045 and s / l > 8 and len(H["rest"]) == 7551 and H["shallow_big"][-1] > .9
    e = D["routes"][:, -1, 1]; assert len(e) == 526 and 'five hundred twenty-six' in json.dumps(PLAN) and abs(np.median(e[e < 0]) + 38) < .6 and (e > 0).sum() > 50


def test_kept_routes_are_near_every_later_ring_on_time():      # 30 Dec 2026: the last ring was left out and the count was too high
    end = D["routes"][:, -1].astype(float); r = D["rings"][6].astype(float); r = r[::1]; c = np.cos(np.radians(end[:, 1]))[:, None]
    d = 111.2 * np.hypot((end[:, None, 0] - r[None, :, 0] + 180) % 360 - 180, 0) * c; km = np.hypot(d, 111.2 * (end[:, None, 1] - r[None, :, 1])).min(1); assert km.max() < 75      # 25 km of range is about 30 on the ground, and the ring is drawn in one-degree steps


def test_script_blames_nobody_and_keeps_its_limits():
    say = " ".join(s["say"] for s in PLAN["scenes"]).lower(); assert not re.search(r"\b(pilot|captain|suicide|hijack\w*|murder\w*|crashed on purpose|solved)\b", say)
    for w in ("unknown", "disputed", "families"): assert w in say


@pytest.mark.parametrize("i", range(len(PLAN["scenes"])))
def test_scenes_draw(i):
    s = PLAN["scenes"][i]; R = N.Renderer(320, 180); fn = N.SCENES[s["type"]]; R.auto_fit(fn, 20, s["params"])
    for t in (0, 5, 10, 15, 20): fn(R, t, 20, s["params"]); assert np.frombuffer(R.frame(), np.uint8).max() > 150


def test_no_line_wraps_at_4k(monkeypatch):      # 30 Dec 2026: two notes fitted small previews but wrapped over the caption in the 4K film
    bad = set(); W, H = 3840, 2160
    def look(self, text, x, y, size=.05, color="white", alpha=1., pill=False, weight="Bold", max_width=.86):
        if text and N._font(int(H * size), weight).getlength(str(text)) > W * min(max_width, .90): bad.add(str(text))
    monkeypatch.setattr(N.Renderer, "screen_text", look)
    class R4(N.Renderer):
        def _background(self): return None
    for s in PLAN["scenes"]:
        R = R4(W, H); fn = N.SCENES[s["type"]]
        for i in range(41): fn(R, 24 * i / 40, 24, s["params"]); R.items, R.overlays, R.raster = [], [], []
    assert not bad
