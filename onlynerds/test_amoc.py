"""The AMOC Short (1 Jan 2027): every scene draws, nothing wraps at 4K, the ball stays in its valley, no per-model results are drawn."""
import json, sys
from pathlib import Path
import numpy as np, pytest
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import nerd3d as N, scenes_amoc as A
PLAN = json.loads((HERE / "plans/2027-01-01/short-1.json").read_text())


@pytest.mark.parametrize("i", range(len(PLAN["scenes"])))
def test_scenes_draw(i):
    s = PLAN["scenes"][i]; R = N.Renderer(180, 320); fn = N.SCENES[s["type"]]; R.auto_fit(fn, 20, s["params"])
    for t in (0, 5, 10, 15, 20): fn(R, t, 20, s["params"]); assert np.frombuffer(R.frame(), np.uint8).max() > 150


def test_no_line_wraps_at_4k(monkeypatch):      # the upright 4K frame: text wider than the safe area would wrap
    bad = set(); W, H = 2160, 3840
    def look(self, text, x, y, size=.05, color="white", alpha=1., pill=False, weight="Bold", max_width=.86):
        if text and N._font(int(W * size), weight).getlength(str(text)) > W * min(max_width, .78) * .96: bad.add(str(text))
    monkeypatch.setattr(N.Renderer, "screen_text", look)
    class R4(N.Renderer):
        def _background(self): return None
    for s in PLAN["scenes"]:
        R = R4(W, H); fn = N.SCENES[s["type"]]
        for i in range(41): fn(R, 24 * i / 40, 24, s["params"]); R.items, R.overlays, R.raster = [], [], []
    assert not bad


def test_labels_are_never_cut():                 # R.label keeps 60 characters
    for s in PLAN["scenes"]:
        R = N.Renderer(180, 320); fn = N.SCENES[s["type"]]
        for t in np.linspace(0, 24, 25):
            fn(R, t, 24, s["params"]); assert all(len(it[2]) < 60 for it in R.items if it[0] == "label"); R.items, R.overlays, R.raster = [], [], []


def test_ball_never_leaves_the_valley():
    for s in PLAN["scenes"]:
        if s["type"] == "amoc_valley":
            for dur in (15, 20, 25):
                a = [dur * x for x in s["params"]["at"]]
                x = A._ball_path(dur, a[2], a[3], a[4]); assert x.max() < A.X_RIM - 0.2 and abs(x[-1] - A.X_MIN) < 0.05


def test_basin_is_computed_not_drawn():
    xs, back = A._basin(); assert back[xs < A.X_RIM - 0.05].all() and not back[xs > A.X_RIM + 0.05].any()


def test_no_per_model_results_and_honest_tags():
    say = json.dumps(PLAN)
    for w in ("Illustration only, not study data", "per-model results not shown", "which two not stated", "4 models, no real-ocean data"):
        assert w in open(HERE / "scenes_amoc.py").read()
    assert "url" in PLAN and PLAN["url"] not in PLAN["summary"] + PLAN["title"] + " ".join(s["say"] for s in PLAN["scenes"])
    assert "AI " not in say
