"""Machines taken apart and put back together (Sello, 30 Dec 2026): any machine described as a list of parts in machines/<name>.json.

A part: {"name","shape","at":[x,y,z],"size":[...],"axis":"x"|"y"|"z","color","out":[x,y,z],"step":n,"spin":turns per machine turn,"note":"what it does"}
Shapes and sizes: cyl [radius,length], ring [outer,inner,length], cone [r1,r2,length], gear [radius,length,teeth], blades [radius,length,count], box [x,y,z],
ball [radius], spring [radius,length,coils], cage [radius,depth,wires],
rows [front radius,back radius,length,rows] (a drum of blade rows: compressor or turbine), shell [front radius,back radius,length] (an open tube: duct or nozzle). "at" = its place when assembled, "out" = how far it moves when taken out, "step" = its turn.
Optional "label_at": [dx,dy,dz], where its name sits beside the part ("label_final": true: beside where it ends up;
"label_wait": true: only once it has arrived; "label_color": its colour); default above or below it, white.
Machine keys: "title", "source", "scale", "camera", optional "note_y" (height of the bottom note, share of frame; default 0.835).
Real order of assembly, real gear ratios (spin) and real proportions, or a note on screen that says otherwise."""
import json, math
from functools import lru_cache
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SHAPES = {"cyl": 2, "ring": 3, "cone": 3, "gear": 3, "blades": 3, "box": 3, "ball": 1, "spring": 3, "cage": 3, "rows": 4, "shell": 3}


def ease(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)


@lru_cache(16)
def load(name): return json.loads((HERE / "machines" / f"{name}.json").read_text())


def problems(m):
    """What is wrong with a machine file (used by the tests and before a plan is drawn)."""
    out = [k for k in ("title", "source", "parts") if not m.get(k)]; out = [f"no {k}" for k in out]; names = [q.get("name") for q in m.get("parts", [])]
    if len(names) != len(set(names)): out.append("two parts share a name")
    if len(names) < 4: out.append("fewer than 4 parts")
    for q in m.get("parts", []):
        n = q.get("name")
        if q.get("shape") not in SHAPES: out.append(f"{n}: unknown shape {q.get('shape')}"); continue
        if len(q.get("size", [])) != SHAPES[q["shape"]]: out.append(f"{n}: {q['shape']} needs {SHAPES[q['shape']]} sizes")
        if len(q.get("at", [])) != 3 or len(q.get("out", [])) != 3: out.append(f"{n}: needs at and out")
        if not q.get("note"): out.append(f"{n}: no note on what it does")
        if not isinstance(q.get("step"), int): out.append(f"{n}: no step")
    return out


def _tube(r0, r1, L, n=36, cap=True):
    a = np.linspace(0, 2 * np.pi, n + 1); A = np.stack([np.cos(a) * r0, np.sin(a) * r0, 0 * a - L / 2], -1); B = np.stack([np.cos(a) * r1, np.sin(a) * r1, 0 * a + L / 2], -1); F = [np.array([A[i], A[i + 1], B[i + 1], B[i]]) for i in range(n)]
    return F + ([A[:-1], B[:-1]] if cap else [])


@lru_cache(64)
def faces(shape, size):
    """Faces along z, centred; (n,3) arrays."""
    s = size
    if shape == "cyl": return _tube(s[0], s[0], s[1])
    if shape == "cone": return _tube(s[0], s[1], s[2])
    if shape == "ring":
        n = 36; a = np.linspace(0, 2 * np.pi, n + 1); F = _tube(s[0], s[0], s[2], n, False) + _tube(s[1], s[1], s[2], n, False); c = np.stack([np.cos(a), np.sin(a)], -1)
        for z in (-s[2] / 2, s[2] / 2): F += [np.column_stack([np.array([c[i] * s[1], c[i] * s[0], c[i + 1] * s[0], c[i + 1] * s[1]]), np.full(4, z)]) for i in range(n)]
        return F
    if shape == "gear":
        n = int(s[2]); a = np.concatenate([(i + np.array([0, .22, .32, .72])) * 2 * np.pi / n for i in range(n)]); r = np.tile([s[0] * (1 - 2 / n), s[0] * (1 - 2 / n), s[0] * (1 + 2 / n), s[0] * (1 + 2 / n)], n); P = np.stack([r * np.cos(a), r * np.sin(a)], -1); m = len(P)
        return [np.column_stack([P, np.full(m, z)]) for z in (-s[1] / 2, s[1] / 2)] + [np.array([[*P[i], -s[1] / 2], [*P[(i + 1) % m], -s[1] / 2], [*P[(i + 1) % m], s[1] / 2], [*P[i], s[1] / 2]]) for i in range(m)]
    if shape == "blades":
        F = _tube(s[0] * .2, s[0] * .2, s[1] * 1.4, 24); u = np.linspace(0, 1, 7); w = .34 * np.sin(np.pi * (.18 + .74 * u)) * s[0]
        for k in range(int(s[2])):
            c, d = math.cos(2 * math.pi * k / s[2]), math.sin(2 * math.pi * k / s[2]); r = s[0] * (.17 + .83 * u); tw = s[1] * (.75 - .35 * u); L = np.stack([r, w, tw], -1); T = np.stack([r, -w, -tw], -1); M = np.array([[c, d, 0], [-d, c, 0], [0, 0, 1]])
            F += [np.array([L[i], L[i + 1], T[i + 1], T[i]]) @ M for i in range(6)]
        return F
    if shape == "shell": return _tube(s[0], s[1], s[2], 36, False)
    if shape == "rows":
        n = max(1, int(s[3])); F = _tube(s[0] * .42, s[1] * .42, s[2], 24); w = .55 * s[2] / n
        for k in range(n):
            u = (k + .5) / n; z = -s[2] / 2 + u * s[2]; r = s[0] + (s[1] - s[0]) * u; rh = r * .42; d = .2 * (1 if k % 2 else -1)
            for a in np.arange(14) * 2 * np.pi / 14:
                F.append(np.array([[rh * math.cos(a), rh * math.sin(a), z - w / 2], [r * math.cos(a), r * math.sin(a), z - w / 2], [r * math.cos(a + d), r * math.sin(a + d), z + w / 2], [rh * math.cos(a + d), rh * math.sin(a + d), z + w / 2]]))
        return F
    if shape == "box":
        x, y, z = (q / 2 for q in s); V = np.array([(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]); return [V[list(i)] for i in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))]
    return []


def _wires(shape, s):
    if shape == "spring": a = np.linspace(0, 2 * np.pi * s[2], int(26 * s[2])); return [np.stack([s[0] * np.cos(a), s[0] * np.sin(a), np.linspace(-s[1] / 2, s[1] / 2, len(a))], -1)]
    a = np.linspace(0, 2 * np.pi, 49); u = np.linspace(0, 1, 7); L = [np.stack([s[0] * f * np.cos(a), s[0] * f * np.sin(a), np.full(49, s[1] * (1 - f ** 3))], -1) for f in (.22, .5, .76, 1.)]
    return L + [np.stack([s[0] * u * math.cos(b), s[0] * u * math.sin(b), s[1] * (1 - u ** 3)], -1) for b in np.arange(int(s[2])) * 2 * np.pi / int(s[2])]


AX = {"z": np.eye(3), "x": np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float), "y": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)}


def part(R, q, move, turn, alpha=1.):
    """Draw one part, moved out by "move" (0 to 1) and turned."""
    a = 2 * math.pi * turn * float(q.get("spin", 0)); T = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); M = T @ AX[q.get("axis", "z")]; o = np.array(q["at"], float) + np.array(q["out"], float) * move; c = q.get("color", "grey"); s = tuple(q["size"])
    if q["shape"] == "ball": R.sphere(o, s[0], c, alpha); return o
    if q["shape"] in ("spring", "cage"):
        for W in _wires(q["shape"], s): R.polyline(W @ M + o, c, .035 if q["shape"] == "spring" else .018, alpha)
        return o
    for F in faces(q["shape"], s): R.poly(F @ M + o, c, alpha, "white" if len(F) == 4 else None)
    return o


def _label_at(R, q, o, show):
    """Opt-in label place: a part's "label_at": [dx,dy,dz] from the part (with "label_final": true, from where the part ends up when taken
    out, so the label waits at its final spot); a thin leader runs from the part's edge on that side to the label."""
    if q.get("label_wait"): show = ease((show - .8) / .2)          # the name shows only once the part is in place
    if show <= .01: return
    f = np.array(q["at"], float) + np.array(q["out"], float) if q.get("label_final") else o; d = np.array(q["label_at"], float); pos = f + d; s = q["size"]
    r = s[1] / 2 if q["shape"] == "box" else s[0]; L = s[{"cyl": 1, "ring": 2, "cone": 2, "shell": 2, "rows": 2}[q["shape"]]] / 2 if q["shape"] in ("cyl", "ring", "cone", "shell", "rows") else 0
    k = int(np.argmax(np.abs(d))); e = np.zeros(3); e[k] = np.sign(d[k]) * (L if k == 2 else r); a = o + e; v = pos - a
    c = q.get("label_color", "white")
    R.line(a, a + v * (1 - .16 / max(.2, float(np.linalg.norm(v)))), c, .012, .7 * show); R.sphere(a, .04, c, show); R.label(pos, q["name"], c, .028, show)


def _scene(R, t, dur, p, how):
    m = load(p["machine"]); Q = sorted(m["parts"], key=lambda q: q["step"]); S = sorted({q["step"] for q in Q}); c = [x * dur for x in p.get("at") or [.08 + .74 * i / len(S) for i in range(len(S))]]; foc = p.get("focus") or []; cam = m.get("camera", {})
    R.set_camera(yaw=cam.get("yaw", .75) + .30 * math.sin(.18 * t), pitch=cam.get("pitch", .28), dist=cam.get("dist", 9.)); turn = float(p.get("speed", .35)) * t if how == "run" else 0.
    for n_, q in enumerate(Q):
        i = S.index(q["step"]); i = i if how != "together" else len(S) - 1 - i; g = ease((t - c[min(i, len(c) - 1)]) / 1.4); move = {"apart": g, "together": 1 - g, "run": 0., "part": 1.}[how]; dim = 1. if not foc or q["name"] in foc else .22
        if how == "run" and q.get("cover") and p.get("open", True): dim = min(dim, .16)
        o = part(R, q, move, turn, dim); last = i >= len(c) - 1; gone = 0 if last else ease((t - c[i + 1] - .2) / .6); show = {"apart": g * (1 - gone), "together": 0, "run": 0, "part": 0}[how] if not foc else (ease((t - .5) / .8) if q["name"] in foc else 0)
        if show > .02 and q.get("label_at"): _label_at(R, q, o, show); continue
        if show > .02 and q["shape"]: r = q["size"][0] if q["shape"] != "box" else q["size"][1] / 2; sg = -1 if n_ % 2 or q["shape"] == "box" else 1; h = sg * (max(r, .3) + .45 + .42 * (n_ // 2 % 2)); R.line(o + [0, sg * r, 0], o + [0, h - sg * .12, 0], "white", .012, .7 * show); R.label(o + [0, h, 0], q["name"], "white", .028, show)
    note = next((q["note"] for q in Q if q["name"] in foc), "") if how == "part" else p.get("note", ""); ny = m.get("note_y"); y0, y1, fb = (ny, ny + .042, ny - .045) if ny else (.835, .882, .79)   # "note_y" (opt-in): move the notes up
    R.screen_text(note, .5, y0, .042, "amber", ease((t - .4) / .8)); R.screen_text(m.get("scale", ""), .5, y1, .028, "grey", 1); R.fit_box = (.05, .11, .95, fb)


def s_apart(R, t, dur, p):
    """A machine comes apart, part by part, in its real order. {"machine":"desk_fan","at":[share for each step],"note":""}"""
    _scene(R, t, dur, p, "apart")


def s_together(R, t, dur, p):
    """The same machine is put back together in reverse order. {"machine":...,"at":[...],"note":""}"""
    _scene(R, t, dur, p, "together")


def s_run(R, t, dur, p):
    """The assembled machine runs, its cover see-through, parts turning at their true ratios. {"machine":...,"focus":["rotor"],"speed":0.35,"note":""}"""
    _scene(R, t, dur, p, "run")


def s_part(R, t, dur, p):
    """One or two parts of the opened machine lit up, with what they do. {"machine":...,"focus":["rotor"]}"""
    _scene(R, t, dur, p, "part")


SCENES = {"m_apart": s_apart, "m_together": s_together, "m_run": s_run, "m_part": s_part}
