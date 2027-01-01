"""Every machine file is complete, draws in both shapes of frame, and really comes back together."""
import json, sys
from pathlib import Path
import numpy as np, pytest
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import machine, nerd3d as N
ALL = sorted(p.stem for p in (HERE / "machines").glob("*.json"))


@pytest.mark.parametrize("name", ALL)
def test_file_is_complete(name): assert machine.problems(json.loads((HERE / "machines" / f"{name}.json").read_text())) == []


def test_bad_files_are_refused():
    q = {"name": "a", "shape": "gear", "size": [1], "at": [0, 0, 0], "out": [0, 0, 1], "step": 1}; bad = machine.problems({"title": "x", "parts": [q, dict(q, shape="blob")]})
    for w in ("no source", "share a name", "fewer than 4", "gear needs 3", "unknown shape blob", "no note"): assert any(w in x for x in bad), w


@pytest.mark.parametrize("kind", list(machine.SCENES))
@pytest.mark.parametrize("size", [(320, 180), (180, 320)])
def test_scenes_draw(kind, size):
    R = N.Renderer(*size); p = {"machine": ALL[0], "focus": ["rotor"] if kind == "m_part" else []}; R.auto_fit(N.SCENES[kind], 12, p)
    for t in (0, 6, 12): N.SCENES[kind](R, t, 12, p); assert np.frombuffer(R.frame(), np.uint8).max() > 200


def test_together_ends_where_apart_began():
    def spots(kind, t):
        seen = []; keep = machine.part; machine.part = lambda R, q, move, turn, alpha=1.: seen.append((q["name"], round(move, 6))) or np.array(q["at"], float)
        try: N.SCENES[kind](N.Renderer(320, 180), t, 12, {"machine": ALL[0]})
        finally: machine.part = keep
        return dict(seen)
    assert set(spots("m_apart", 0).values()) == {0.} == set(spots("m_together", 12).values()); assert set(spots("m_apart", 12).values()) == {1.} == set(spots("m_together", 0).values())


def test_label_at_is_opt_in():      # 1 Jan 2027: "label_at" places a part's name; parts without it keep the default place
    m = machine.load("turbofan"); q = next(x for x in m["parts"] if x.get("label_at") and not x.get("label_final"))
    seen = []
    class R(N.Renderer):
        def label(self, p, text, *a, **k): seen.append((text, np.round(p, 6)))
    r = R(320, 180); o = np.array([1., 2., 3.]); machine._label_at(r, q, o, 1.)
    assert seen and seen[0][0] == q["name"] and np.allclose(seen[0][1], o + q["label_at"])
    assert not any("label_at" in x for x in machine.load("desk_fan")["parts"])
