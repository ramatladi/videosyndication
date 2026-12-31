"""The ear-reflex film (31 Dec 2026): every scene draws, nothing wraps at 4K, and the schematic pictures stay honest."""
import json, sys
from pathlib import Path
import numpy as np, pytest
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import nerd3d as N
PLAN = json.loads((HERE / "plans/2026-12-31/video.json").read_text())


@pytest.mark.parametrize("i", range(len(PLAN["scenes"])))
def test_scenes_draw(i):
    s = PLAN["scenes"][i]; R = N.Renderer(320, 180); fn = N.SCENES[s["type"]]; R.auto_fit(fn, 15, s["params"])
    assert R.fit_s >= 0.5
    for t in (0, 4, 8, 12, 15): fn(R, t, 15, s["params"]); assert np.frombuffer(R.frame(), np.uint8).max() > 150


def test_no_line_wraps_at_4k(monkeypatch):
    bad = set(); W, H = 3840, 2160
    def look(self, text, x, y, size=.05, color="white", alpha=1., pill=False, weight="Bold", max_width=.86):
        if text and N._font(int(H * size), weight).getlength(str(text)) > W * min(max_width, .90): bad.add(str(text))
    monkeypatch.setattr(N.Renderer, "screen_text", look)
    class R4(N.Renderer):
        def _background(self): return None
    for s in PLAN["scenes"]:
        R = R4(W, H); fn = N.SCENES[s["type"]]
        for i in range(41): fn(R, 16 * i / 40, 16, s["params"]); R.items, R.overlays, R.raster = [], [], []
    assert not bad


def test_every_scene_is_new_and_types_alternate():
    types = [s["type"] for s in PLAN["scenes"]]
    assert all(t in N.SCENES for t in types) and all(a != b for a, b in zip(types, types[1:])) and len(set(types)) >= 9


def test_schematic_pictures_say_so_and_show_no_numbers(monkeypatch):
    """The source gives no numbers: no digit may appear on screen, and every scene carries an honest note."""
    seen = {}
    def grab(self, text, *a, **k):
        seen.setdefault(self._scene, []).append(str(text))
    monkeypatch.setattr(N.Renderer, "screen_text", lambda self, text, *a, **k: grab(self, text))
    monkeypatch.setattr(N.Renderer, "label", lambda self, p, text, *a, **k: grab(self, text))
    for s in PLAN["scenes"]:
        R = N.Renderer(320, 180); R._scene = s["type"]; fn = N.SCENES[s["type"]]
        for t in np.linspace(0, 15, 16): fn(R, t, 15, s["params"]); R.items, R.overlays = [], []
        texts = seen.get(s["type"], [])
        assert not any(ch.isdigit() for x in texts for ch in x), s["type"]
        assert any(w in x for x in texts for w in ("schematic", "illustration", "not to scale")), s["type"]
