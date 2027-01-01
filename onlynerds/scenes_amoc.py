"""Only Nerds scenes (1 Jan 2027): amoc. Registered at the end of nerd3d.py.

Atlantic overturning (AMOC) and four ways to measure its resilience, compared across four models (preprint, 17 Dec 2026).
Everything is a schematic or an illustration, and says so on screen:
- the overturning loop is drawn on a textured Earth (sims.earth_tex: real land outlines) as a path through the Atlantic: the warm upper
  branch on the surface, the cold deep branch drawn inside the globe (depth not to scale);
- the ball in a valley is a real damped-ball run on a drawn double-well landscape (an illustration of the four ideas, not study data);
- the study's results are words only (no per-model results are drawn, because the source gives none).
"""
import math
from functools import lru_cache
import numpy as np
import nerd3d as N
import sims as S

SCENES = {}
ease, grow = N.ease, N.grow
WARM, COLD = (1.0, 0.55, 0.18), (0.30, 0.62, 1.0)


def _at(p, k, default):
    a = p.get("at") if isinstance(p.get("at"), list) else []
    return float(a[k]) if len(a) > k else default


def _note(R, text, y, size=0.034, colour="white", alpha=1.0, weight="SemiBold", pill=True):
    if alpha > 0.01:
        R.screen_text(text, 0.5, y, size, colour, alpha, pill=pill, weight=weight)


def _tag(R, anchor, at, text, colour, size=0.03, alpha=1.0, dot=0.02):
    """A label beside a thing, joined to it by a thin leader line."""
    if alpha <= 0.01:
        return
    R.line(anchor, at, colour, 0.006, 0.8 * alpha)
    R.sphere(anchor, dot, colour, alpha)
    R.label(at, text, colour, size, alpha)


# ------------------------------------------------------------------ the Atlantic on a globe
RAD = 1.6
TILT = 0.52                       # lean the North Atlantic toward the camera
YAW = math.radians(38)            # Atlantic in front

# (lon, lat): the upper branch from the South Atlantic to the far North Atlantic (schematic path), the deep branch back south
UPPER = [(5, -38), (-8, -25), (-25, -12), (-40, -2), (-55, 9), (-70, 20), (-76, 29), (-70, 37), (-55, 42), (-40, 47), (-28, 53), (-22, 59), (-28, 63), (-38, 62)]
DEEP = [(-42, 60), (-48, 52), (-54, 41), (-58, 30), (-55, 18), (-44, 5), (-34, -8), (-24, -22), (-12, -34)]
DEPTH = 0.90                      # the deep branch is drawn at 90% of the radius: depth not to scale


def _sm(pts, n=8):
    P = np.array(pts, float)
    out = []
    for i in range(len(P) - 1):
        p0, p1 = P[max(0, i - 1)], P[i]
        p2, p3 = P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            u = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-1])
    return np.array(out)


def _world(ll, r, C, yaw, tilt):
    ll = np.atleast_2d(ll)
    return S.ll(ll[:, 0], ll[:, 1], np.full(len(ll), r)) @ S.body(yaw, tilt).T + C


class Globe:
    def __init__(self, R, C=(0, 0, 0), r=RAD, yaw=YAW, tilt=TILT):
        self.R, self.C, self.r, self.yaw, self.tilt = R, np.asarray(C, float), r, yaw, tilt

    def p(self, lon, lat, k=1.0):
        return _world([(lon, lat)], self.r * k, self.C, self.yaw, self.tilt)[0]

    def draw(self, amb=0.5):
        S.planet(self.R, self.C, self.r, S.earth_tex("day"), self.yaw, self.tilt, light=(-0.3, 0.5, 0.8), amb=amb, rimk=0.7)

    def flow(self, t, warm=1.0, cold=1.0, speed=0.35, w=0.03):
        """The loop: moving dashes along the two branches (and the sinking and rising links), arrow heads on the way."""
        R = self.R
        up = _world(_sm(UPPER), self.r * 1.012, self.C, self.yaw, self.tilt)
        dn = _world(_sm(DEEP), self.r * DEPTH, self.C, self.yaw, self.tilt)
        sink = [self.p(-38, 62, 1.012), self.p(-40, 61, 0.95), self.p(-42, 60, DEPTH)]
        rise = [self.p(-12, -34, DEPTH), self.p(-2, -37, 0.95), self.p(5, -38, 1.012)]
        vis = S.front(R, up, self.C, self.r)
        for path, c, a, ok, ww in ((up, WARM, warm, vis, w), (dn, COLD, cold, None, w * 0.8)):
            if a <= 0.01:
                continue
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
            for i in range(len(path) - 1):
                if ok is not None and not (ok[i] and ok[i + 1]):
                    continue
                ph = (L[i] / 0.22 - t * speed * 4) % 1.0
                R.line(path[i], path[i + 1], c, ww, a * (0.35 + 0.65 * (ph < 0.6)))
            for f in (0.3, 0.62, 0.93):
                j = int(f * (len(path) - 2))
                if ok is None or (ok[j] and ok[j + 1]):
                    R.arrow(path[j], path[j] + (path[j + 1] - path[j]) / max(1e-6, np.linalg.norm(path[j + 1] - path[j])) * 0.16, c, ww, a, head=0.13)
        if warm > 0.01 and cold > 0.01:
            R.polyline(sink, (0.75, 0.6, 0.9), w * 0.8, min(warm, cold) * 0.9)
            R.polyline(rise, (0.75, 0.6, 0.9), w * 0.6, min(warm, cold) * 0.6)
        return up, dn


def _globe_cam(R, t, dur, dist=6.6, ty=0.0):
    R.set_camera(yaw=0.05 * math.sin(0.2 * t), pitch=0.03, dist=dist * (1 - 0.04 * ease(t / max(dur, 0.1))), target=(0, ty, 0))


def s_amoc_globe(R, t, dur, p):
    """Cold open: the Atlantic on a textured Earth (real land outlines) with the overturning loop drawn as a schematic: warm, salty
    surface water (orange dashes) flows north, sinks in the far North Atlantic and cold, deep water (blue, drawn inside the globe: depth not
    to scale) flows back south. Notes: from the start "warning signs disagree" and "in 4 climate models"; at "at"[0] "4 ways to measure
    resilience, tested"; at "at"[1] the notes give way to "AMOC", at "at"[2] "Atlantic Meridional Overturning Circulation"; at "at"[3] the
    warm branch is tagged "warm, salty surface water north", at "at"[4] the deep branch "cold, deep water back south", at "at"[5] "Western
    Europe" is tagged and the note reads "helps keep its climate relatively mild". Footer "schematic, not to scale"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.22, 0.42, 0.47, 0.62, 0.74, 0.86))]
    _globe_cam(R, t, dur)
    G = Globe(R)
    G.draw()
    hw, hc = grow(t, a[3], 0.5), grow(t, a[4], 0.5)
    G.flow(t, 0.55 + 0.45 * hw, 0.5 + 0.5 * hc)
    wq = G.p(-50, 43, 1.012)
    _tag(R, wq, np.array([-0.1, 1.85, wq[2]]), "warm, salty surface water north", "amber", 0.03, hw)
    cq = G.p(-55, 18, DEPTH)           # on the blue path where it runs well apart from the orange one
    _tag(R, cq, np.array([0.1, -1.74, cq[2]]), "cold, deep water back south", "cyan", 0.03, hc)
    eu = G.p(2, 47, 1.0)
    ea = grow(t, a[5], 0.5)
    _tag(R, eu, eu + np.array([0.35, -0.45, 0.2]), "Western Europe", "white", 0.03, ea)
    _note(R, "helps keep its climate relatively mild", 0.255, 0.028, "white", ea)
    na = 1 - grow(t, a[1] - 0.3, 0.3)          # the opening notes are gone before the title comes in
    _note(R, "warning signs disagree", 0.145, 0.05, "amber", na, "Bold")
    _note(R, "in 4 climate models", 0.2, 0.036, "white", na)
    _note(R, "4 ways to measure resilience, tested", 0.245, 0.03, "cyan", na * grow(t, a[0], 0.25))
    ta = grow(t, a[1], 0.35)
    _note(R, "AMOC", 0.15, 0.06, "white", ta, "Bold")
    _note(R, "Atlantic Meridional Overturning Circulation", 0.21, 0.028, "cyan", grow(t, a[2], 0.5))
    _note(R, "schematic, not to scale", 0.748, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.285, 0.84, 0.715)


def s_amoc_pressures(R, t, dur, p):
    """The same Atlantic loop (schematic) with the pressures the source names pressing on it, each arrow and tag on its word: at "at"[0]
    "warmer ocean" (a warm glow over the North Atlantic and an arrow), at "at"[1] "more rain" (falling streaks), at "at"[2] "Greenland
    meltwater" (arrows off Greenland); at "at"[3] the note "could push it toward a major change"; at "at"[4] "past climate records: rapid
    shifts", at "at"[5] the two states "strong" and "weak or collapsed" joined by a two-way arrow, "believed" in the note. Footer "schematic".
    No future is drawn: the loop keeps flowing as it is."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.1, 0.2, 0.3, 0.48, 0.62, 0.8))]
    _globe_cam(R, t, dur, 6.4, 0.1)
    G = Globe(R)
    G.draw()
    G.flow(t)
    w = grow(t, a[0], 0.6)
    if w > 0:
        for lon in range(-52, -17, 7):
            for lat in range(36, 60, 6):
                R.sphere(G.p(lon, lat, 1.02), 0.045, "orange", 0.3 * w, glow=True)
        q = G.p(-28, 44, 1.03)
        R.arrow(q + np.array([1.05, -0.35, 0.5]), q + np.array([0.15, -0.03, 0.08]), "orange", 0.035, w)
        R.label(q + np.array([0.8, -0.55, 0.5]), "warmer ocean", "orange", 0.032, w)
    rn = grow(t, a[1], 0.6)
    if rn > 0:
        for k in range(18):
            lon, lat = -48 + 34 * ((k * 0.754) % 1), 46 + 14 * ((k * 0.437) % 1)
            base = G.p(lon, lat, 1.02)
            out = (base - G.C) / np.linalg.norm(base - G.C)
            ph = (t * 0.9 + k * 0.37) % 1.0
            top = base + out * (0.6 - 0.5 * ph)
            R.line(top, top - out * 0.18, (0.6, 0.85, 1.0), 0.016, rn)
        rq = G.p(-24, 56, 1.15)
        _tag(R, rq, np.array([0.85, 1.95, rq[2]]), "more rain", (0.6, 0.85, 1.0), 0.032, rn)
    gm = grow(t, a[2], 0.6)
    if gm > 0:
        for lon, lat, lon2, lat2 in ((-48, 62, -46, 57), (-40, 66, -34, 63), (-53, 67, -58, 63)):
            R.arrow(G.p(lon, lat, 1.02), G.p(lon2, lat2, 1.02), "white", 0.028, gm, head=0.1)
        gq = G.p(-42, 72, 1.0)
        _tag(R, gq, np.array([-0.75, 1.95, gq[2]]), "Greenland meltwater", "white", 0.032, gm)
    _note(R, "could push it toward a major change", 0.15, 0.034, "amber", grow(t, a[3], 0.5) * (1 - grow(t, a[4], 0.5)))
    pa = grow(t, a[4], 0.5)
    _note(R, "past climate records: rapid shifts", 0.15, 0.034, "white", pa)
    sa = grow(t, a[5], 0.6)
    _note(R, "strong  \u21c4  weak or collapsed", 0.2, 0.04, "cyan", sa, "Bold")
    _note(R, "believed to be switches between these", 0.248, 0.03, "white", sa)
    _note(R, "schematic, not to scale", 0.735, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.29, 0.84, 0.715)


# ------------------------------------------------------------------ a ball in a valley (illustration, not study data)
XS, HS, ZK = 0.95, 1.25, 0.22        # world x per model x, world height per potential unit, bowl across


def V(x):
    return x ** 4 / 4 - x ** 2 / 2 + 0.15 * x


def dV(x):
    return x ** 3 - x + 0.15


X_MIN = -1.0673                     # the valley floor (dV = 0)
X_RIM = 0.1514                      # the rim (hill top)
GAM = 0.9                           # damping


def _run(x, v, T, kicks=(), dt=1 / 240):
    """Damped ball on the landscape; kicks = [(time, velocity change)]. Returns positions every dt."""
    out, k, ks = [], 0, sorted(kicks)
    for i in range(int(T / dt) + 1):
        tt = i * dt
        while k < len(ks) and ks[k][0] <= tt:
            v += ks[k][1]; k += 1
        out.append(x)
        acc = -dV(x) - GAM * v
        v += acc * dt; x += v * dt
    return np.array(out)


@lru_cache(maxsize=8)
def _ball_path(dur, a2, a3, a4):
    """The ball's run for the scene: small nudges from "at"[2], one big push at "at"[3] (below what would carry it over the rim)."""
    kicks = [(a2 + 0.2 + 0.9 * i, 0.32 * (-1) ** i) for i in range(int(max(0, a3 - a2 - 0.4) / 0.9))]
    kicks.append((a3 + 0.15, 0.82))
    x = _run(X_MIN, 0.0, dur + 0.5, kicks)
    assert x.max() < X_RIM, "the ball would leave the valley"
    return x


@lru_cache(maxsize=1)
def _basin():
    """Starting points on a grid of the drawn landscape (at rest), each run until it settles: True if it ends in the valley."""
    xs = np.linspace(-1.7, 1.5, 17)
    return xs, np.array([abs(_run(x0, 0.0, 30.0)[-1] - X_MIN) < 0.05 for x0 in xs])


def _pt(x, z=0.0, lift=0.0):
    return np.array([x * XS, V(x) * HS + lift, z])


def _landscape(R, alpha=1.0):
    xs = np.linspace(-1.75, 1.55, 34)
    zs = np.linspace(-1.0, 1.0, 9)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            P = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            Q = [np.array([x * XS, (V(x) + ZK * z * z) * HS, z]) for x, z in P]
            h = (V(xs[i]) + 0.45) / 0.9
            c = (0.12 + 0.2 * h, 0.35 + 0.25 * h, 0.55 - 0.1 * h)
            R.poly(Q, c, 0.92 * alpha, edge=(0.6, 0.8, 1.0), shade=True)


def s_amoc_valley(R, t, dur, p):
    """An illustration, not study data: a drawn landscape with a valley, a rim and the ground beyond it; a ball rests in the valley and
    really rolls (damped run, computed). "Illustration only, not study data" on screen throughout. At "at"[0] the ball is tagged "the
    current's state"; at "at"[1] "4 meanings of resilience"; then one by one, each with its line in the list: at "at"[2] small nudges,
    the ball wobbles and settles ("1 local resilience: shrugs off small nudges"); at "at"[3] one big push up the slope, the ball rolls back
    and a "settling time" bar with no values fills until it settles ("2 convergence time: how long to settle"); at "at"[4] starting points across the ground, green where
    a run from rest rolls back into the valley, grey beyond the rim ("3 basin volume: share that rolls back"); at "at"[5] a dashed arrow
    from the ball to the rim ("4 minimal critical shock: smallest shove over the rim"), never applied. The valley never flattens and the
    ball never leaves it."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.12, 0.25, 0.4, 0.55, 0.72, 0.88))]
    R.set_camera(yaw=0.08 + 0.06 * math.sin(0.2 * t), pitch=0.5, dist=5.6, target=(-0.2, -0.1, 0))
    _landscape(R)
    rim = _pt(X_RIM, 0, 0.03)
    R.label(rim + np.array([0.15, 0.32, 0]), "rim", "grey", 0.026, 1)
    xb = float(np.interp(t, np.arange(len(_ball_path(dur, a[2], a[3], a[4]))) / 240, _ball_path(dur, a[2], a[3], a[4])))
    ball = _pt(xb, 0, 0.16)
    R.sphere(ball, 0.16, "amber", 1.0, glow=True)
    _tag(R, ball + np.array([0, 0.17, 0]), ball + np.array([0.4, 0.8, 0.2]), "the current's state", "amber", 0.03,
         grow(t, a[0], 0.5) * (1 - grow(t, a[2], 0.5)))
    # 1: small nudges (drawn as short taps when they happen)
    for i in range(12):
        tk = a[2] + 0.2 + 0.9 * i
        if tk > a[3] - 0.2:
            break
        u = (t - tk) / 0.35
        if 0 <= u <= 1:
            sgn = (-1) ** i
            R.arrow(ball + np.array([-0.55 * sgn, 0.05, 0]), ball + np.array([-0.2 * sgn, 0.02, 0]), "white", 0.025, 1 - u, head=0.1)
    # 2: the big push and the settling timer
    pu = (t - a[3] - 0.15) / 0.5
    if -0.6 <= pu <= 1:
        R.arrow(ball + np.array([-0.9, 0.05, 0]), ball + np.array([-0.22, 0.02, 0]), "pink", 0.04, 1 - abs(pu) if pu > 0 else 1 + pu / 0.6, head=0.16)
    if a[3] < t < a[4] + 0.6:
        xp = _ball_path(dur, a[2], a[3], a[4])
        i0 = int((a[3] + 0.15) * 240)
        settled = next((i for i in range(i0 + 240, len(xp)) if np.abs(xp[i:i + 240] - X_MIN).max() < 0.02), len(xp) - 1)
        el = min(t, settled / 240) - (a[3] + 0.15)
        if el > 0:     # a bar with no values: it fills while the ball settles and stops when it has
            fa = 1 - grow(t, a[4], 0.6)
            u = min(1.0, el / max(0.1, settled / 240 - (a[3] + 0.15)))
            x0, x1, yb = -0.75, 0.35, 0.95
            R.label((-0.2, yb + 0.2, 0), "settling time", "pink", 0.03, fa)
            R.polyline([(x0, yb - 0.05, 0), (x1, yb - 0.05, 0), (x1, yb + 0.05, 0), (x0, yb + 0.05, 0)], "pink", 0.008, 0.8 * fa, closed=True)
            R.poly([(x0, yb - 0.04, 0.001), (x0 + (x1 - x0) * u, yb - 0.04, 0.001), (x0 + (x1 - x0) * u, yb + 0.04, 0.001), (x0, yb + 0.04, 0.001)],
                   "pink", fa, shade=False)
    # 3: basin of starting points
    ba = grow(t, a[4], 0.8)
    if ba > 0:
        xs, back = _basin()
        for x0, ok in zip(xs, back):
            for z in (-0.6, 0.0, 0.6):
                R.sphere(np.array([x0 * XS, (V(x0) + ZK * z * z) * HS + 0.06, z]), 0.045, "green" if ok else "grey", ba)
    # 4: the smallest shove over the rim (shown, never applied)
    sa = grow(t, a[5], 0.6)
    if sa > 0:
        xs = np.linspace(xb, X_RIM, 14)
        for i in range(0, 13, 2):
            R.line(_pt(xs[i], 0, 0.3), _pt(xs[i + 1], 0, 0.3), "violet", 0.035, sa)
        R.arrow(_pt(xs[-2], 0, 0.3), _pt(X_RIM, 0, 0.32), "violet", 0.04, sa, head=0.16)
    items = [("1  local resilience: shrugs off small nudges", a[2], "white"), ("2  convergence time: how long to settle", a[3], "pink"),
             ("3  basin volume: share that rolls back", a[4], "green"), ("4  minimal critical shock: smallest shove", a[5], "violet")]
    for k, (txt, tk, c) in enumerate(items):
        g = grow(t, tk, 0.5)
        now = k == 3 or t < items[k + 1][1]
        _note(R, txt, 0.585 + 0.042 * k, 0.027, c if now else "grey", g * (1.0 if now else 0.75))
    _note(R, "How close to a tipping point?", 0.145, 0.036, "white", 1 - grow(t, a[1], 0.5), "Bold")
    _note(R, "4 meanings of resilience", 0.145, 0.04, "white", grow(t, a[1], 0.5), "Bold")
    _note(R, "Illustration only, not study data", 0.195, 0.028, "amber", 0.95)
    R.fit_box = (0.06, 0.24, 0.84, 0.555)


# ------------------------------------------------------------------ the model ladder
RUNGS = [("three-box salinity model", "cyan"), ("latitude-depth model", "green"), ("CLIMBER-X", "amber"), ("PlaSim-LSG", "pink")]


def _icon(R, k, c, a, tt):
    """A small picture of each model kind: three boxes, a latitude-depth grid, a globe (two)."""
    if k == 0:
        for i in range(3):
            q = c + np.array([-0.32 + 0.32 * i, 0.15, 0])
            s = 0.12
            R.poly([q + np.array(v) for v in ((-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s))], "cyan", a, edge="white")
        R.line(c + np.array([-0.2, 0.15, 0.13]), c + np.array([-0.12, 0.15, 0.13]), "white", 0.012, a)
        R.line(c + np.array([0.12, 0.15, 0.13]), c + np.array([0.2, 0.15, 0.13]), "white", 0.012, a)
    elif k == 1:
        for i in range(5):
            R.line(c + np.array([-0.4 + 0.2 * i, 0.03, 0.1]), c + np.array([-0.4 + 0.2 * i, 0.33, 0.1]), "green", 0.01, a)
        for j in range(4):
            R.line(c + np.array([-0.4, 0.03 + 0.1 * j, 0.1]), c + np.array([0.4, 0.03 + 0.1 * j, 0.1]), "green", 0.01, a)
    else:
        R.sphere(c + np.array([0, 0.2, 0]), 0.19, (0.2, 0.45, 0.8), a)
        for j in range(3):
            ang = tt * 0.6 + j * 2.1
            R.line(c + np.array([0.19 * math.cos(ang), 0.05, 0.19 * math.sin(ang)]),
                   c + np.array([0.19 * math.cos(ang), 0.35, 0.19 * math.sin(ang)]), "white", 0.008, 0.5 * a)


def s_amoc_ladder(R, t, dur, p):
    """A ladder of the four models in the study, simplest at the bottom, each rung on its word with a small picture of its kind: at
    "at"[0] "three-box salinity model", at "at"[1] "latitude-depth model", at "at"[2] the top rung and its bracket "intermediate
    complexity"; the two Earth system models share that rung side by side (no order between them): at "at"[3] "CLIMBER-X", at "at"[4]
    "PlaSim-LSG"; at "at"[5] an arrow "forcing changed to mimic rising CO2"
    reaches every rung. Side arrow "simpler" to "more complex" (order only, no scale)."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.15, 0.3, 0.45, 0.55, 0.65, 0.82))]
    R.set_camera(yaw=0.05 + 0.03 * math.sin(0.2 * t), pitch=0.32, dist=7.2, target=(0, 0.1, 0))
    ys = [-1.3, 0.0, 1.3]
    for x in (-1.25, 1.25):
        R.line((x, -1.8, 0), (x, 1.85, 0), (0.55, 0.62, 0.75), 0.05, 0.9)
    for k, y in enumerate(ys):
        tk = (a[0], a[1], min(a[2], a[3]))[k]
        g = grow(t, tk, 0.6)
        c = RUNGS[k][1] if k < 2 else "amber"
        R.poly([(-1.25, y, -0.2), (1.25, y, -0.2), (1.25, y, 0.2), (-1.25, y, 0.2)], (0.5, 0.56, 0.7) if g < 0.5 else c, 0.5 + 0.45 * g, edge="white")
        if k < 2 and g > 0:
            _icon(R, k, np.array([-0.62, y, 0.05]), g, t)
            R.label((0.35, y + 0.45, 0.1), RUNGS[k][0], c, 0.034, g)
    for j, (x, tk) in enumerate(((-0.72, a[3]), (0.72, a[4]))):     # the two Earth system models share the top rung: no order between them
        g = grow(t, tk, 0.6)
        if g > 0:
            _icon(R, 2, np.array([x, ys[2], 0.05]), g, t + j)
            R.label((x, ys[2] + 0.62, 0.1), RUNGS[2 + j][0], RUNGS[2 + j][1], 0.031, g)
    ia = grow(t, a[2], 0.6)
    if ia > 0:
        R.line((1.55, 1.1, 0), (1.55, 1.95, 0), "amber", 0.02, ia)
        for y in (1.1, 1.95):
            R.line((1.55, y, 0), (1.4, y, 0), "amber", 0.02, ia)
        R.label((0.5, 2.3, 0), "intermediate complexity", "amber", 0.03, ia)
    R.arrow((-1.75, -1.5, 0), (-1.75, 1.7, 0), "grey", 0.025, 0.8, head=0.2)
    R.label((-1.75, -1.95, 0), "simpler", "grey", 0.026, 0.9)
    R.label((-1.75, 2.3, 0), "more complex", "grey", 0.026, 0.9)
    fa = grow(t, a[5], 0.7)
    if fa > 0:
        for y in ys:
            R.arrow((1.95, y + 0.15, 0), (1.35, y + 0.06, 0), "red", 0.03, fa, head=0.15)
    _note(R, "4 models compared", 0.15, 0.04, "white", 1, "Bold")
    _note(R, "forcing changed to mimic rising CO2", 0.205, 0.03, "red", fa)
    _note(R, "order of complexity only, not to scale", 0.735, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.25, 0.84, 0.71)


# ------------------------------------------------------------------ the four measures, in words only
MEASURES = ["local resilience", "convergence time", "basin volume", "minimal critical shock"]


def s_amoc_measures(R, t, dur, p):
    """The study's result in words, with no per-model grid (the source gives no per-model results): four tilted cards, one per measure.
    At "at"[0] the three cards convergence time, basin volume, minimal critical shock get "no same direction across all 4 models"; at "at"[1]
    local resilience gets "= critical slowing down: slower recovery from small nudges"; at "at"[2] "fell in 2 of 4 models (which two not
    stated)"; at "at"[3] the note "measures often disagreed within one model". Footer "per-model results not shown"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.05, 0.35, 0.55, 0.78))]
    R.set_camera(yaw=0.22 + 0.05 * math.sin(0.2 * t), pitch=0.12, dist=7.0, target=(0, 0, 0))
    ys = [1.65, 0.55, -0.55, -1.65]
    for k, (name, y) in enumerate(zip(MEASURES, ys)):
        hi = k == 0 and t > a[1]
        c = "amber" if k == 0 else "white"
        R.poly([(-1.95, y - 0.42, 0), (1.95, y - 0.42, 0), (1.95, y + 0.42, 0), (-1.95, y + 0.42, 0)], (0.16, 0.22, 0.36) if not hi else (0.3, 0.26, 0.14), 0.95,
               edge="amber" if hi else "white")
        R.label((0, y + 0.17, 0.02), name, c, 0.036, 1)
        if k:
            R.label((0, y - 0.18, 0.02), "no same direction across all 4 models", "cyan", 0.026, grow(t, a[0], 0.5))
    if t < a[2]:     # one label at a time in the same place (the second would be pushed aside)
        R.label((0, 1.65 - 0.18, 0.02), "= critical slowing down", "grey", 0.026, grow(t, a[1], 0.5) * (1 - grow(t, a[2] - 0.35, 0.35)))
    else:
        R.label((0, 1.65 - 0.18, 0.02), "fell in 2 of 4 models (which two not stated)", "amber", 0.026, grow(t, a[2], 0.5))
    _note(R, "4 measures, 4 models", 0.15, 0.04, "white", 1, "Bold")
    _note(R, "no measure moved the same way in all 4", 0.2, 0.03, "cyan", grow(t, a[0], 0.5) * (1 - grow(t, a[1], 0.5)))
    _note(R, "critical slowing down: slower recovery", 0.2, 0.03, "amber", grow(t, a[1], 0.5) * (1 - grow(t, a[3], 0.5)))
    _note(R, "measures often disagreed within one model", 0.2, 0.03, "pink", grow(t, a[3], 0.5))
    _note(R, "per-model results not shown", 0.735, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.25, 0.84, 0.71)


# ------------------------------------------------------------------ why they may disagree, and the real ocean
def s_amoc_reasons(R, t, dur, p):
    """Why the measures may disagree (the authors' two possibilities, both tagged "may"), and why the real ocean is hard to test: the
    Atlantic loop on the globe (schematic). At "at"[0] "models may be hard to compare", at "at"[1] "or physics may push each measure
    differently"; at "at"[2] a dashed shove arrow at the North Atlantic, crossed out: "controlled shoves: rarely possible"; at "at"[3] "beyond
    small changes: resilience hard to measure"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.1, 0.3, 0.55, 0.78))]
    _globe_cam(R, t, dur, 6.6, 0.0)
    G = Globe(R)
    G.draw()
    G.flow(t)
    sa = grow(t, a[2], 0.6)
    if sa > 0:
        q = G.p(-35, 50, 1.03)
        s0 = q + np.array([1.5, 0.75, 0.6])
        for i in range(0, 10, 2):
            u0, u1 = i / 10, (i + 1) / 10
            R.line(s0 + (q - s0) * u0 * 0.85, s0 + (q - s0) * u1 * 0.85, "pink", 0.04, sa)
        m = s0 + (q - s0) * 0.45
        R.line(m + np.array([-0.2, -0.2, 0]), m + np.array([0.2, 0.2, 0]), "red", 0.05, sa)
        R.line(m + np.array([-0.2, 0.2, 0]), m + np.array([0.2, -0.2, 0]), "red", 0.05, sa)
        R.label(s0 + np.array([-0.3, 0.35, 0]), "controlled shoves: rarely possible", "pink", 0.03, sa)
    _note(R, "why do the measures disagree?", 0.145, 0.036, "white", 1, "Bold")
    _note(R, "models may be hard to compare", 0.195, 0.03, "cyan", grow(t, a[0], 0.5))
    _note(R, "or physics may push each measure differently", 0.24, 0.028, "amber", grow(t, a[1], 0.5))
    _note(R, "beyond small changes: hard to measure", 0.695, 0.03, "pink", grow(t, a[3], 0.5))
    _note(R, "schematic, not to scale", 0.74, 0.024, "grey", 0.9)
    R.fit_box = (0.06, 0.29, 0.84, 0.66)


def s_amoc_chain(R, t, dur, p):
    """Carrying conclusions up the chain: a simple model (three boxes) -> a complex model (a gridded globe) -> the real Atlantic (textured
    Earth), top to bottom, joined by arrows. At "at"[0] the arrows fade to dashes and the note reads "harder to carry conclusions"; at "at"[1]
    the tag "4 models, no real-ocean data"; at "at"[2] "preprint"; at "at"[3] "does not say whether a collapse is coming"; at "at"[4] "spotting one
    early: maybe harder than hoped"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.08, 0.5, 0.62, 0.72, 0.86))]
    R.set_camera(yaw=0.1 * math.sin(0.15 * t), pitch=0.1, dist=7.4, target=(0, 0, 0))
    y1, y2, y3 = 1.9, 0.1, -1.75
    for i in range(3):
        s = 0.22
        q = np.array([-0.5 + 0.5 * i, y1, 0])
        R.poly([q + np.array(v) for v in ((-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0))], "cyan", 1, edge="white")
    R.label((0, y1 + 0.55, 0), "simple model", "cyan", 0.034, 1)
    R.sphere((0, y2, 0), 0.55, (0.2, 0.42, 0.75), 1)
    for j in range(6):
        ang = 0.3 * t + j * math.pi / 6
        R.polyline([(0.56 * math.cos(u) * math.cos(ang), y2 + 0.56 * math.sin(u), 0.56 * math.cos(u) * math.sin(ang)) for u in np.linspace(-1.5, 1.5, 12)], "white", 0.008, 0.35)
    R.label((0, y2 + 0.8, 0), "complex model", (0.5, 0.7, 1.0), 0.034, 1)
    S.planet(R, np.array([0, y3, 0]), 0.75, S.earth_tex("day"), YAW, TILT, light=(-0.3, 0.5, 0.8), amb=0.5, rimk=0.7)
    R.label((0, y3 - 1.05, 0), "the real Atlantic", "white", 0.034, 1)
    fd = grow(t, a[0], 1.5)
    for (ya, yb), k in (((y1 - 0.35, y2 + 0.7), 0), ((y2 - 0.7, y3 + 0.9), 1)):
        al = 1 - fd * (0.45 + 0.3 * k)
        n = 10
        for i in range(n):
            if fd > 0.05 and i % 2:
                continue
            R.line((0, ya + (yb - ya) * i / n, 0), (0, ya + (yb - ya) * (i + 1) / n, 0), "amber", 0.035, al)
        R.arrow((0, ya + (yb - ya) * 0.85, 0), (0, yb, 0), "amber", 0.035, al, head=0.16)
    _note(R, "harder to carry conclusions", 0.15, 0.036, "amber", grow(t, a[0], 0.5), "Bold")
    _note(R, "4 models, no real-ocean data", 0.2, 0.034, "white", grow(t, a[1], 0.5))
    _note(R, "preprint", 0.248, 0.032, "white", grow(t, a[2], 0.5))
    _note(R, "does not say whether a collapse is coming", 0.69, 0.028, "white", grow(t, a[3], 0.5))
    _note(R, "spotting one early: maybe harder than hoped", 0.735, 0.028, "amber", grow(t, a[4], 0.5))
    R.fit_box = (0.06, 0.275, 0.84, 0.665)


SCENES.update({"amoc_globe": s_amoc_globe, "amoc_pressures": s_amoc_pressures, "amoc_valley": s_amoc_valley, "amoc_ladder": s_amoc_ladder,
               "amoc_measures": s_amoc_measures, "amoc_reasons": s_amoc_reasons, "amoc_chain": s_amoc_chain})
