"""Only Nerds scenes (31 Dec 2026): slam. Registered at the end of nerd3d.py.

A small room is drawn in code (floor tiles, three walls with a door, a picture and a window, two boxes). Everything below is computed
from it, and every scene is labelled an illustration:
- a camera path through the room, and for every surface point the moment the camera first sees it (inside its view cone and range,
  facing it; occlusion is ignored);
- 3D Gaussians FITTED to the room: the surface points are grouped by surface, 0.2-unit cell and colour, and each group becomes one
  Gaussian with that group's mean, covariance (its shape: flat on a wall, long on a stripe) and colour;
- sparse landmark points: the corners a feature tracker would pick (box, door, picture, window and tile corners).
"""
import math
from functools import lru_cache
import numpy as np
import nerd3d as N

SCENES = {}
ease, grow = N.ease, N.grow

RW, RD, RH = 1.2, 2.4, 0.75            # room half-width (x), half-depth (z), wall height
BOXES = [((0.4, 0.95), (-1.3, -0.7), 0.4, (0.72, 0.5, 0.3)),     # x-range, z-range, height, colour
         ((-1.0, -0.55), (0.2, 0.75), 0.55, (0.35, 0.62, 0.42))]
CAM_Y, FOV, RANGE = 0.32, math.radians(42), 2.3   # camera height, half view angle, range


def _at(p, k, default):
    a = p.get("at") if isinstance(p.get("at"), list) else []
    return float(a[k]) if len(a) > k else default


def _mix(a, b, u):
    a, b = N.col(a), N.col(b)
    return tuple(x + (y - x) * u for x, y in zip(a, b))


# ------------------------------------------------------------------ the drawn room
def _surfaces():
    """(origin, u edge, v edge, outward normal, colour(u, v) -> (rgb, id)) for every surface of the room."""
    def floor(u, v):
        k = (int((u * 2 * RW + 0.1) / 0.4) + int((v * 2 * RD + 0.1) / 0.4)) % 2
        return ((0.42, 0.47, 0.55) if k else (0.27, 0.31, 0.38)), k
    def left(u, v):    # u along z (back to front), v up: a door
        z, y = -RD + u * 2 * RD, v * RH
        if 0.55 < z < 1.25 and y < 0.62:
            return (0.55, 0.36, 0.24), 2
        return (0.3, 0.42, 0.62), 3
    def right(u, v):   # a picture
        z, y = -RD + u * 2 * RD, v * RH
        if -0.25 < z < 0.5 and 0.28 < y < 0.6:
            return (0.95, 0.7, 0.25), 4
        return (0.36, 0.38, 0.6), 5
    def back(u, v):    # a window
        x, y = -RW + u * 2 * RW, v * RH
        if -0.55 < x < 0.35 and 0.3 < y < 0.62:
            return (0.45, 0.85, 0.95), 6
        return (0.48, 0.4, 0.62), 7
    S = [((-RW, 0, -RD), (2 * RW, 0, 0), (0, 0, 2 * RD), (0, 1, 0), floor),
         ((-RW, 0, -RD), (0, 0, 2 * RD), (0, RH, 0), (1, 0, 0), left),
         ((RW, 0, -RD), (0, 0, 2 * RD), (0, RH, 0), (-1, 0, 0), right),
         ((-RW, 0, -RD), (2 * RW, 0, 0), (0, RH, 0), (0, 0, 1), back)]
    for (x0, x1), (z0, z1), h, c in BOXES:
        one = lambda u, v, c=c: (c, 8)
        side = lambda u, v, c=c: (tuple(0.8 * q for q in c), 9)
        S += [((x0, h, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), (0, 1, 0), one),
              ((x0, 0, z1), (x1 - x0, 0, 0), (0, h, 0), (0, 0, 1), side),
              ((x0, 0, z0), (x1 - x0, 0, 0), (0, h, 0), (0, 0, -1), side),
              ((x0, 0, z0), (0, 0, z1 - z0), (0, h, 0), (-1, 0, 0), side),
              ((x1, 0, z0), (0, 0, z1 - z0), (0, h, 0), (1, 0, 0), side)]
    return S


def path(s):
    """Camera position and view direction (unit, horizontal) at path progress s in 0..1."""
    s = min(1.0, max(0.0, s))
    z = 1.9 - 3.9 * s
    x = 0.32 * math.sin(2 * math.pi * 0.85 * s + 0.3) - 0.1
    dx = 0.32 * math.cos(2 * math.pi * 0.85 * s + 0.3) * 2 * math.pi * 0.85
    head = math.atan2(dx, -3.9) + 0.6 * math.sin(2 * math.pi * 1.6 * s)     # looks left and right as it goes
    return np.array([x, CAM_Y, z]), np.array([math.sin(head), 0.0, math.cos(head)])


def _seen(P, Nrm=None, steps=360):
    """First path progress s at which each point is inside the camera's view cone and range (and faces it); inf if never."""
    first = np.full(len(P), np.inf)
    for i in range(steps + 1):
        s = i / steps
        c, d = path(s)
        v = P - c
        L = np.linalg.norm(v, axis=1) + 1e-9
        ok = (L < RANGE) & ((v @ d) / L > math.cos(FOV))
        if Nrm is not None:
            ok &= np.einsum("ij,ij->i", Nrm, -v) > 0
        first = np.where(ok & np.isinf(first), s, first)
    return first


@lru_cache(maxsize=1)
def gaussians(cell=0.2, h=0.03):
    """3D Gaussians fitted to the drawn room: mean, two in-surface axes (2 x 1-sigma vectors), colour, first-seen progress."""
    out = []
    for o, u, v, n, cf in _surfaces():
        o, u, v, n = (np.asarray(q, float) for q in (o, u, v, n))
        nu, nv = max(2, int(np.linalg.norm(u) / h)), max(2, int(np.linalg.norm(v) / h))
        groups = {}
        for i in range(nu):
            for j in range(nv):
                a, b = (i + 0.5) / nu, (j + 0.5) / nv
                p = o + u * a + v * b
                c, k = cf(a, b)
                key = (int(a * np.linalg.norm(u) / cell), int(b * np.linalg.norm(v) / cell), k)
                groups.setdefault(key, ([], c))[0].append(p)
        for pts, c in groups.values():
            if len(pts) < 3:
                continue
            P = np.array(pts)
            mu = P.mean(0)
            C = np.cov(P.T) + np.eye(3) * 1e-6
            w, E = np.linalg.eigh(C)
            a1 = E[:, 2] * math.sqrt(w[2]); a2 = E[:, 1] * math.sqrt(max(w[1], (0.012) ** 2))
            out.append((mu, a1, a2, c, n))
    mu = np.array([g[0] for g in out]); nr = np.array([g[4] for g in out])
    first = _seen(mu + nr * 0.01, nr)
    return [(g[0], g[1], g[2], g[3], f) for g, f in zip(out, first)]


@lru_cache(maxsize=1)
def landmarks():
    """Sparse landmark points: the corners a feature tracker picks, with first-seen progress."""
    P = []
    for (x0, x1), (z0, z1), hh, _ in BOXES:
        P += [(x, y, z) for x in (x0, x1) for z in (z0, z1) for y in (0.0, hh)]
    P += [(-RW, y, z) for z in (0.55, 1.25) for y in (0.0, 0.62)]          # door
    P += [(RW, y, z) for z in (-0.25, 0.5) for y in (0.28, 0.6)]           # picture
    P += [(x, y, -RD) for x in (-0.55, 0.35) for y in (0.3, 0.62)]         # window
    P += [(x, 0, -RD) for x in (-RW, RW)] + [(x, RH, -RD) for x in (-RW, RW)]
    rng = np.random.default_rng(3)
    tiles = [(-RW + 0.4 * i, 0.0, -RD + 0.4 * j) for i in range(1, 6) for j in range(1, 12)]
    P += [tiles[k] for k in rng.choice(len(tiles), 14, replace=False)]
    P = np.array(P, float)
    return P, _seen(P)


def _ellipse(c, a1, a2, k, n=12):
    return [c + k * (a1 * math.cos(2 * math.pi * i / n) + a2 * math.sin(2 * math.pi * i / n)) for i in range(n)]


def draw_gauss(R, g, scale=1.0, alpha=1.0, edge=False, layers=((2.1, 0.28), (1.3, 0.42), (0.6, 0.55)), T=None, colour=None):
    mu, a1, a2, c, _ = g
    if T is not None:
        mu, a1, a2 = T(mu), a1 * T.s, a2 * T.s
    c = colour or c
    for k, al in layers:
        R.poly(_ellipse(mu, a1, a2, k * scale), c, al * alpha, edge="white" if edge and k == layers[0][0] else None, shade=True)


class Xf:
    """Scale-and-move of the room (scene 4 draws it small at the top)."""
    def __init__(self, s=1.0, off=(0, 0, 0)):
        self.s, self.off = s, np.asarray(off, float)

    def __call__(self, p):
        return np.asarray(p, float) * self.s + self.off


def room_lines(R, T, alpha=0.6, colour="grey", w=0.008):
    """The real room as thin edges (the world the robot is in)."""
    E = [((-RW, 0, -RD), (RW, 0, -RD)), ((-RW, 0, -RD), (-RW, 0, RD)), ((RW, 0, -RD), (RW, 0, RD)), ((-RW, 0, RD), (RW, 0, RD)),
         ((-RW, RH, -RD), (RW, RH, -RD)), ((-RW, RH, -RD), (-RW, RH, RD)), ((RW, RH, -RD), (RW, RH, RD)),
         ((-RW, 0, -RD), (-RW, RH, -RD)), ((RW, 0, -RD), (RW, RH, -RD)), ((-RW, 0, RD), (-RW, RH, RD)), ((RW, 0, RD), (RW, RH, RD))]
    for (x0, x1), (z0, z1), hh, _ in BOXES:
        for y in (0.0, hh):
            E += [((x0, y, z0), (x1, y, z0)), ((x1, y, z0), (x1, y, z1)), ((x1, y, z1), (x0, y, z1)), ((x0, y, z1), (x0, y, z0))]
        E += [((x, 0, z), (x, hh, z)) for x in (x0, x1) for z in (z0, z1)]
    E += [((-RW, 0.62, 0.55), (-RW, 0.62, 1.25)), ((-RW, 0, 0.55), (-RW, 0.62, 0.55)), ((-RW, 0, 1.25), (-RW, 0.62, 1.25))]
    E += [((RW, y0, z0), (RW, y1, z1)) for (y0, z0, y1, z1) in ((0.28, -0.25, 0.28, 0.5), (0.6, -0.25, 0.6, 0.5), (0.28, -0.25, 0.6, -0.25), (0.28, 0.5, 0.6, 0.5))]
    E += [((x0, y0, -RD), (x1, y1, -RD)) for (x0, y0, x1, y1) in ((-0.55, 0.3, 0.35, 0.3), (-0.55, 0.62, 0.35, 0.62), (-0.55, 0.3, -0.55, 0.62), (0.35, 0.3, 0.35, 0.62))]
    for a, b in E:
        R.line(T(a), T(b), colour, w * T.s, alpha)


def floor_fill(R, T, alpha=0.5):
    R.poly([T((-RW, -0.002, -RD)), T((RW, -0.002, -RD)), T((RW, -0.002, RD)), T((-RW, -0.002, RD))], (0.1, 0.13, 0.2), alpha, shade=False)


def robot(R, T, s, colour="cyan", frustum=True, imu=False, alpha=1.0, big=1.0):
    """The robot: a small body with its camera's view cone."""
    c, d = path(s)
    side = np.array([d[2], 0, -d[0]])
    b = c - np.array([0, CAM_Y * 0.45, 0])
    q = 0.09 * big
    pts = [b + d * q + side * q, b + d * q - side * q, b - d * q - side * q, b - d * q + side * q]
    R.poly([T(p) for p in pts], (0.85, 0.9, 1.0), alpha)
    R.line(T(b), T(c), "white", 0.012 * T.s, alpha)
    R.sphere(T(c), 0.035 * big * T.s, colour, alpha, glow=True)
    if frustum:
        L = 0.55
        up = np.array([0, 1, 0])
        tan = math.tan(FOV)
        cs = [c + (d + side * tan * sx + up * tan * 0.6 * sy) * L for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for k in range(4):
            R.line(T(c), T(cs[k]), colour, 0.007 * T.s, 0.8 * alpha)
            R.line(T(cs[k]), T(cs[(k + 1) % 4]), colour, 0.007 * T.s, 0.8 * alpha)
    if imu:
        R.poly([T(p + np.array([0, 0.035, 0])) for p in [b + (d + side) * 0.04, b + (d - side) * 0.04, b - (d + side) * 0.04, b - (d - side) * 0.04]],
               "amber", alpha, shade=False)
    return c, b


def trail(R, T, s, colour="cyan", w=0.016, alpha=1.0, n=90, marks=0):
    if s <= 0.002:
        return
    pts = [T(path(s * i / n)[0] * np.array([1, 0.2, 1])) for i in range(n + 1)]
    R.polyline(pts, colour, w * T.s, alpha)
    for k in range(1, marks + 1):   # pose markers: one per tracked update
        u = s * k / (marks + 1)
        R.sphere(T(path(u)[0] * np.array([1, 0.2, 1])), 0.022 * T.s, "white", alpha)


def _room_cam(R, t, dur, yaw=0.0, pitch=0.95, dist=6.4, sway=0.1, ty=0.0, tz=0.0):
    R.set_camera(yaw=yaw + sway * math.sin(0.25 * t), pitch=pitch + 0.03 * math.sin(0.3 * t), dist=dist * (1 - 0.04 * ease(t / max(dur, 0.1))),
                 target=(0, ty, tz))


def _bounds(R, T):
    for x in (-RW, RW):
        for z in (-RD, RD):
            for y in (0.0, RH):
                R.bound(T((x, y, z)), 0.02)


def _note(R, text, x, y, size=0.03, colour="white", alpha=1.0, weight="SemiBold"):
    if alpha > 0.01:
        R.screen_text(text, x, y, size, colour, alpha, pill=True, weight=weight)


def _tag(R, anchor, at, text, colour, size=0.03, alpha=1.0):
    """A label beside a thing, joined to it by a thin leader line."""
    if alpha <= 0.01:
        return
    R.line(anchor, at, colour, 0.006, 0.8 * alpha)
    R.sphere(anchor, 0.018, colour, alpha)
    R.label(at, text, colour, size, alpha)


# ------------------------------------------------------------------ 1. the cold open: a robot maps a room while it moves
def s_slam_room(R, t, dur, p):
    """The cold open: a code-drawn room seen from above (illustration). A small robot with a camera drives through it; its
    estimated path is drawn (cyan) and the map forms as 3D Gaussians fitted to the room appear where its camera has looked
    (computed: view cone and range). Notes: from the start "up to 3x the frame rate", at "at"[0] "less than half the GPU memory",
    at "at"[1] "reported by the authors (preprint)"; at "at"[2] the notes give way; at "at"[3] the tag "where am I?" (robot), at
    "at"[4] "what does it look like?" (map); at "at"[5] "SLAM" and at "at"[6] "simultaneous localization and mapping"."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.14, 0.27, 0.36, 0.55, 0.66, 0.84, 0.88))]
    T = Xf()
    _room_cam(R, t, dur)
    s = 0.22 + 0.78 * min(1.0, t / (dur * 0.97))
    floor_fill(R, T)
    room_lines(R, T, 0.55)
    for g in gaussians():
        if g[4] <= s:
            u = min(1.0, (s - g[4]) / 0.04)
            draw_gauss(R, g, 0.4 + 0.6 * ease(u), ease(u), layers=((2.0, 0.5), (1.1, 0.75)))
    trail(R, T, s, "cyan", 0.02)
    c, b = robot(R, T, s, big=1.6)
    _bounds(R, T)
    wa = grow(t, a[3], 0.5)
    _tag(R, c + np.array([0, 0.05, 0]), c + np.array([0.75 if c[0] < 0.2 else -0.75, 0.7, 0.25]), "where am I?", "cyan", 0.034, wa)
    ma = grow(t, a[4], 0.5)
    _tag(R, np.array([RW - 0.02, 0.45, 1.0]), np.array([0.55, 0.95, 2.05]), "what does it look like?", "amber", 0.034, ma)
    top = 0.15 if up else 0.13
    na = 1 - grow(t, a[2], 0.5)
    _note(R, "up to 3x the frame rate", 0.5, top, 0.038, "amber", na, "Bold")
    _note(R, "less than half the GPU memory", 0.5, top + 0.045, 0.038, "amber", na * grow(t, a[0], 0.4), "Bold")
    _note(R, "reported by the authors (preprint)", 0.5, top + 0.088, 0.027, "grey", na * grow(t, a[1], 0.4))
    sa = grow(t, a[5], 0.4)
    _note(R, "SLAM", 0.5, top + 0.01, 0.06, "white", sa, "Bold")
    _note(R, "simultaneous localization and mapping", 0.5, top + 0.07, 0.03, "cyan", grow(t, a[6], 0.5))
    _note(R, "illustration: drawn room, map of fitted 3D blobs", 0.5, 0.74 if up else 0.86, 0.025, "grey", 0.9)
    R.fit_box = (0.06, 0.27, 0.84, 0.715) if up else (0.05, 0.24, 0.95, 0.83)


# ------------------------------------------------------------------ 2. classic visual-inertial: good position, sparse dots
def s_slam_sparse(R, t, dur, p):
    """Classic visual-inertial tracking in the same drawn room (illustration). The robot drives the same path; at "at"[0] its
    camera is tagged, at "at"[1] its motion sensor (amber, "motion sensors (inertial)"), at "at"[2] the note "visual-inertial
    tracking"; at "at"[3] pose markers along the path and "position: tracked well"; at "at"[4] sparse landmark points (corners of
    boxes, door, picture, window, tiles; computed first-seen) light up with sight lines from the camera, tagged "sparse landmark
    points"; at "at"[5] the walls are shaded where nothing was measured ("between the dots: no surface") and the note reads "limited
    detail for a dense map"; at "at"[6] (dense map) the shading stays."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.1, 0.18, 0.27, 0.4, 0.62, 0.78, 0.88))]
    T = Xf()
    _room_cam(R, t, dur, yaw=0.32, pitch=0.82, dist=6.6, sway=0.08)
    s = 0.04 + 0.92 * min(1.0, t / (dur * 0.97))
    floor_fill(R, T)
    room_lines(R, T, 0.65)
    ga = grow(t, a[5], 0.7)
    if ga > 0:   # the surfaces a dense map would need, not measured
        for o, u, v, n, cf in _surfaces()[1:4]:
            o, u, v = (np.asarray(q, float) for q in (o, u, v))
            R.poly([o, o + u, o + u + v, o + v], "pink", 0.13 * ga, shade=False)
    pa = grow(t, a[3], 0.6)
    trail(R, T, s, "cyan", 0.018, 1.0, marks=int(14 * pa * s / 0.9) if pa > 0 else 0)
    c, b = robot(R, T, s, imu=True)
    la = grow(t, a[4], 0.5)
    if la > 0:
        P, first = landmarks()
        cc, d = path(s)
        for q, f in zip(P, first):
            if f <= s:
                R.sphere(q, 0.035, "white", la, glow=True)
                v = q - cc
                L = float(np.linalg.norm(v))
                if L < RANGE and float(v @ d) / L > math.cos(FOV):
                    R.line(cc, q, "white", 0.004, 0.45 * la)
    _bounds(R, T)
    _tag(R, c + np.array([0, 0.04, 0]), c + np.array([0.85 if c[0] < 0.2 else -0.85, 0.75, -0.2]), "camera", "cyan", 0.032, grow(t, a[0], 0.5))
    _tag(R, b + np.array([0, 0.04, 0]), b + np.array([1.0 if c[0] < 0.2 else -1.0, 0.2, -0.45]), "motion sensors (inertial)", "amber", 0.032,
         grow(t, a[1], 0.5))
    top = 0.15 if up else 0.13
    _note(R, "visual-inertial tracking", 0.5, top, 0.04, "white", grow(t, a[2], 0.5), "Bold")
    _note(R, "position: tracked well", 0.5, top + 0.048, 0.032, "green", pa * (1 - grow(t, a[4], 0.4)))
    _note(R, "sparse landmark points", 0.5, top + 0.048, 0.032, "white", la * (1 - grow(t, a[5], 0.4)))
    _note(R, "limited detail for a dense map", 0.5, top + 0.048, 0.032, "pink", grow(t, a[5], 0.4))
    if la > 0 and ga <= 0:
        _tag(R, np.array([RW, 0.6, -0.25]), np.array([0.6, 1.25, 0.6]), "landmark", "white", 0.03, la)
    if ga > 0:
        _tag(R, np.array([-RW, 0.4, -1.4]), np.array([-0.4, 1.2, -1.6]), "between the dots: no surface", "pink", 0.03, ga)
    _note(R, "illustration: drawn room", 0.5, 0.74 if up else 0.86, 0.025, "grey", 0.9)
    R.fit_box = (0.06, 0.25, 0.84, 0.715) if up else (0.05, 0.22, 0.95, 0.83)


# ------------------------------------------------------------------ 3. 3D Gaussian Splatting
def _big_floor_gauss():
    """Index of a floor Gaussian near the middle of the room that is clearly longer one way (2:1 sliver)."""
    G = gaussians()
    best, bi = -1e9, 0
    for i, (mu, a1, a2, c, f) in enumerate(G):
        if abs(mu[1]) > 1e-3:
            continue
        r = float(np.linalg.norm(a1) / max(1e-6, np.linalg.norm(a2)))
        sc = -abs(r - 2.0) - 0.6 * abs(mu[0] + 0.1) - 0.6 * abs(mu[2] - 0.5)
        if sc > best:
            best, bi = sc, i
    return bi


def s_slam_splats(R, t, dur, p):
    """3D Gaussian Splatting, computed on the drawn room: every blob is a Gaussian fitted to the room's surface points (mean,
    covariance, colour; about 600). From the start the blobs grow in as small dots with "3D Gaussian Splatting" as the headline
    at "at"[0]; at "at"[1] they swell to their fitted size, each outlined (distinct fuzzy blobs); at "at"[2] one floor blob (a 2:1
    sliver, facing the camera) lifts out magnified 8x with its long and short axes, "one Gaussian: a fuzzy 3D blob (8x)", until
    "at"[4]; at "at"[3] the outlines go and the blobs widen and blend into soft overlapping light: "blended: a smooth, realistic
    view"; at "at"[4], [5], [6] the goals "accurate tracking", "detailed picture", "efficient" light
    up; at "at"[7] "all three at once: hard"."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.03, 0.2, 0.33, 0.48, 0.67, 0.75, 0.82, 0.9))]
    T = Xf()
    _room_cam(R, t, dur, yaw=-0.12, pitch=0.97, dist=6.4, sway=0.1)
    sw = grow(t, a[1], 1.0)
    bl = grow(t, a[3], 1.4)
    G = gaussians()
    for g in G:
        if bl < 0.5:   # distinct blobs, each outlined
            draw_gauss(R, g, 0.5 + 0.5 * sw, 0.7 + 0.3 * sw, edge=sw > 0.2, layers=((2.0, 0.3), (1.2, 0.42), (0.6, 0.55)))
        else:          # blended: wider, softer, overlapping, no rings (alpha builds smoothly toward the centre)
            u = (bl - 0.5) / 0.5
            draw_gauss(R, g, 1.0 + 0.3 * u, 1.0, layers=((2.6, 0.16), (2.1, 0.17), (1.6, 0.18), (1.1, 0.2), (0.6, 0.22)))
    _bounds(R, T)
    ha = grow(t, a[2], 0.5) * (1 - grow(t, a[4], 0.5))
    if ha > 0:   # one floor Gaussian (faces the camera), lifted and magnified 8x with its two main axes
        gi = _big_floor_gauss()
        mu, a1, a2, col_, nr = G[gi]
        k = 8.0 * ease(min(1.0, ha * 1.4))
        lift = mu + np.array([0.0, 0.08 + 0.75 * ha, 0.25 * ha])
        R.line(mu + np.array([0, 0.01, 0]), lift, "white", 0.006, 0.8 * ha)
        R.polyline(_ellipse(mu + np.array([0, 0.012, 0]), a1, a2, 2.1, 20), "white", 0.006, ha, closed=True)
        for kk, al in ((2.6, 0.22), (2.1, 0.25), (1.5, 0.3), (0.9, 0.35), (0.4, 0.4)):
            R.poly(_ellipse(lift, a1 * k, a2 * k, kk, 28), _mix(col_, "white", 0.25), al * ha, shade=False)
        R.polyline(_ellipse(lift + np.array([0, 0.01, 0]), a1 * k, a2 * k, 2.1, 36), "white", 0.012, ha, closed=True)
        for ax, nm in ((a1, "long axis"), (a2, "short axis")):
            R.arrow(lift + np.array([0, 0.02, 0]), lift + np.array([0, 0.02, 0]) + ax * k * 2.1, "white", 0.016, ha, 0.12)
        R.label(lift + a1 * k * 2.1 * 1.22 + np.array([0, 0.05, 0]), "long axis", "white", 0.026, ha)
        R.label(lift + a2 * k * 2.1 + a2 / np.linalg.norm(a2) * 0.42 + np.array([0, 0.05, 0]), "short axis", "white", 0.026, ha)
        R.label(lift - a1 * k * 2.1 * 1.3 + np.array([0, 0.1, 0]), "one Gaussian: a fuzzy 3D blob (8x)", "white", 0.03, ha)
    top = 0.15 if up else 0.13
    _note(R, "3D Gaussian Splatting", 0.5, top, 0.042, "white", grow(t, a[0], 0.5) * (1 - grow(t, a[7] - 0.45, 0.4)), "Bold")
    _note(R, "all three at once: hard", 0.5, top, 0.042, "pink", grow(t, a[7], 0.4), "Bold")
    _note(R, "blended: a smooth, realistic view", 0.5, top + 0.05, 0.03, "cyan", bl * (1 - grow(t, a[4], 0.4)))
    for k, txt in enumerate(("accurate tracking", "detailed picture", "efficient")):
        _note(R, txt, 0.5, top + 0.05 + 0.04 * k, 0.03, "amber", grow(t, a[4 + k], 0.4))
    _note(R, "illustration: blobs fitted to a drawn room", 0.5, 0.74 if up else 0.86, 0.025, "grey", 0.9)
    R.fit_box = (0.06, 0.3, 0.84, 0.715) if up else (0.05, 0.3, 0.95, 0.83)


# ------------------------------------------------------------------ 4. HyViGS-SLAM: three modules, each at its own pace
P_BATCH, K_PER = 0.16, 4                    # batch length (share of the timeline) and keyframes per batch


def _batch_steps():
    """Mapper step k ends (timeline share) after batch k's geometry is predicted."""
    return [(k + 1.95) * P_BATCH for k in range(int(1 / P_BATCH)) if (k + 1.95) * P_BATCH <= 1.0]


def _map_state(G, tau):
    """Which Gaussians the mapper holds at timeline share tau, and how optimized each is (0 coarse .. 1 fitted).
    Step 0: a sparse set (every third Gaussian of batch 0). Step k >= 1: expand (all of batches < k fill in, batch k's sparse set
    is added) and optimize (everything already held tightens)."""
    steps = _batch_steps()
    done = [i for i, st in enumerate(steps) if st <= tau]
    if not done:
        return []
    k = done[-1]
    since = min(1.0, (tau - steps[k]) / (0.35 * P_BATCH))
    out = []
    for i, g in enumerate(G):
        b = int(g[4] / P_BATCH) if np.isfinite(g[4]) else 99
        if b < k or (b == k and i % 3 == 0):
            fresh = b == k or (b == k - 1 and i % 3 != 0)
            out.append((g, since if fresh else 1.0))
    return out


def map_counts():
    G = gaussians()
    return [len(_map_state(G, st + 1e-6)) for st in _batch_steps()]


def s_slam_lanes(R, t, dur, p):
    """HyViGS-SLAM's three asynchronous modules on one timeline (schematic; rates illustrative, no real frequencies). Top: the
    drawn room, small, with the robot (the tracker's pose) and the mapper's Gaussians. Bottom: three lanes filled in by a
    playhead from "at"[0]: tracker (a pose tick every 1/80 of the timeline), pretrained geometry model (collects 4 keyframes,
    then predicts dense geometry for the whole batch), mapper (after each full batch: expand + optimize, then the map at the top
    changes in a step; a step line counts the Gaussians it holds, computed). "at": [0] lanes appear, [1] tracker lane lit, [2]
    its name adds ", high frequency", [3] geometry lane lit, [4] its name adds ": in batches", [5] mapper lane lit, [6] "starts
    sparse" at the first step, [7] its name adds ": expand + optimize", [8] brackets mark each full batch of keyframes."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.07, 0.2, 0.28, 0.38, 0.48, 0.6, 0.72, 0.82, 0.9))]
    yaw, pitch = 0.0, 0.62
    R.set_camera(yaw=yaw, pitch=pitch, dist=7.4, target=(0, -0.2, 0))
    rt, upv = R.R[0], R.R[1]
    tau = min(1.0, max(0.0, (t - a[0]) / max(1.0, dur * 0.985 - a[0])))
    T = Xf(0.88, np.array([0, 0.0, 0]) + upv * 1.4)
    G = gaussians()
    floor_fill(R, T, 0.6)
    room_lines(R, T, 0.45)
    for g, opt in _map_state(G, tau):
        draw_gauss(R, g, 1.6 - 0.6 * ease(opt), 0.55 + 0.45 * opt, T=T, layers=((2.0, 0.3), (1.1, 0.5)),
                   colour=_mix((0.6, 0.6, 0.65), g[3], 0.3 + 0.7 * ease(opt)))
    trail(R, T, tau, "cyan", 0.03)
    robot(R, T, max(0.002, tau), frustum=True)
    for x in (-RW, RW):
        for z in (-RD, RD):
            R.bound(T((x, 0, z)), 0.02)
    # lanes, in a plane facing the camera, below the room
    o = np.array([0, -0.2, 0]) - upv * 0.75
    X0, L = -1.5, 3.0
    def S(x, y, dz=0.0):
        return o + rt * x + upv * y - R.R[2] * dz
    lanes = [("tracker: camera position", "cyan", 0.0, a[1]), ("pretrained geometry model", "violet", -0.95, a[3]), ("mapper", "amber", -1.9, a[5])]
    ap = grow(t, a[0] - 0.3, 0.5)
    hi = [grow(t, a[1], 0.4) * (1 - grow(t, a[3], 0.4)), grow(t, a[3], 0.4) * (1 - grow(t, a[5], 0.4)), grow(t, a[5], 0.4)]
    extra = [(a[2], ", high frequency"), (a[4], ": in batches"), (a[7], ": expand + optimize")]
    for k, (name, c, y, at) in enumerate(lanes):
        if t >= extra[k][0]:
            name += extra[k][1]
        lit = 0.55 + 0.45 * max(hi[k], 1.0 if t < a[1] else 0.0)
        R.poly([S(X0, y - 0.22, -0.01), S(X0 + L, y - 0.22, -0.01), S(X0 + L, y + 0.22, -0.01), S(X0, y + 0.22, -0.01)],
               _mix((0.06, 0.08, 0.14), c, 0.12 + 0.18 * hi[k]), ap, edge=c if hi[k] > 0.5 else None, shade=False)
        R.label(S(X0 + 0.02 + 0.03 * len(name), y + 0.34), name, _mix(c, "white", 0.3), 0.027, ap * max(lit, 0.8))
    xp = X0 + L * tau
    if ap > 0:
        for yl in (0.0, -0.95, -1.9):
            R.line(S(xp, yl + 0.24), S(xp, yl - 0.24), "white", 0.01, 0.7 * ap)
    # tracker: a pose every 1/80
    for i in range(1, int(tau * 80) + 1):
        x = X0 + L * i / 80
        R.line(S(x, -0.1), S(x, 0.1), "cyan", 0.009, ap)
    # geometry model: keyframes collected per batch, then one block per full batch
    steps = _batch_steps()
    for b in range(int(1 / P_BATCH) + 1):
        for j in range(K_PER):
            tk = (b + (j + 0.5) / K_PER) * P_BATCH
            if tk <= tau:
                x = X0 + L * tk
                R.poly([S(x - 0.045, -0.95 - 0.06), S(x + 0.045, -0.95 - 0.06), S(x + 0.045, -0.95 + 0.06), S(x - 0.045, -0.95 + 0.06)], "white", 0.9 * ap, shade=False)
        g0, g1 = (b + 1) * P_BATCH, (b + 1.6) * P_BATCH
        if g0 <= tau and g1 <= 1.0:
            xe = X0 + L * min(tau, g1)
            R.poly([S(X0 + L * g0, -0.95 - 0.15, 0.01), S(xe, -0.95 - 0.15, 0.01), S(xe, -0.95 + 0.15, 0.01), S(X0 + L * g0, -0.95 + 0.15, 0.01)],
                   "violet", 0.85 * ap, shade=False)
        m0, m1 = (b + 1.6) * P_BATCH, (b + 1.95) * P_BATCH
        if m0 <= tau and m1 <= 1.0:
            xe = X0 + L * min(tau, m1)
            R.poly([S(X0 + L * m0, -1.9 - 0.15, 0.01), S(xe, -1.9 - 0.15, 0.01), S(xe, -1.9 + 0.15, 0.01), S(X0 + L * m0, -1.9 + 0.15, 0.01)],
                   "amber", 0.85 * ap, shade=False)
            R.arrow(S(X0 + L * m0, -1.1, 0.02), S(X0 + L * m0, -1.73, 0.02), "violet", 0.01, ap, 0.08)
    # Gaussians held by the mapper: a step line under the mapper lane
    cnt = map_counts()
    top = max(cnt) if cnt else 1
    pts, prev = [S(X0, -2.75)], 0
    for st, n in zip(steps, cnt):
        if st > tau:
            break
        pts += [S(X0 + L * st, -2.75 + 0.4 * prev / top), S(X0 + L * st, -2.75 + 0.4 * n / top)]
        prev = n
    pts.append(S(X0 + L * tau, -2.75 + 0.4 * prev / top))
    if ap > 0:
        R.polyline(pts, "amber", 0.012, ap)
        R.label(S(X0 + 0.95, -2.95), "Gaussians in the map", "amber", 0.026, ap)
    for x in (X0, X0 + L):
        R.bound(S(x, 0.3), 0.02); R.bound(S(x, -3.05), 0.02)
    if steps:
        sa = grow(t, a[6], 0.4)
        if sa > 0 and steps[0] <= tau:
            x = X0 + L * steps[0]
            _tag(R, S(x, -2.75 + 0.4 * cnt[0] / top, 0.02), S(x + 0.9, -2.45, 0.02), "starts sparse", "white", 0.027, sa)
        fb = grow(t, a[8], 0.5)
        if fb > 0:
            for b in range(len(steps)):
                if (b + 1) * P_BATCH <= tau:
                    x0, x1 = X0 + L * b * P_BATCH + 0.02, X0 + L * (b + 1) * P_BATCH - 0.02
                    R.polyline([S(x0, -1.21), S(x0, -1.26), S(x1, -1.26), S(x1, -1.21)], "white", 0.008, fb)
    _note(R, "HyViGS-SLAM: three modules, own pace", 0.5, 0.135 if up else 0.12, 0.03, "white", grow(t, a[0] - 0.3, 0.5), "Bold")
    _note(R, "schematic: rates and blob counts illustrative", 0.5, 0.745 if up else 0.87, 0.024, "grey", 0.9)
    R.fit_box = (0.06, 0.165, 0.84, 0.72) if up else (0.05, 0.16, 0.95, 0.84)


# ------------------------------------------------------------------ 5. the reported results
def s_slam_results(R, t, dur, p):
    """The authors' results as ranges, never one point (ORI sequences R03, R05). Panel 1: frame rate relative to VINGS-Mono and
    VIGS-SLAM: earlier systems = 1x (grey bar); HyViGS-SLAM a solid bar to "fps"[0] (2.36x) with a lighter range to "fps"[1]
    (3.02x); axis from 0. Panel 2: peak GPU memory, earlier systems = 100% (grey); HyViGS-SLAM "mem" 57.9% to 71.8% lower, i.e. a
    solid bar to 28.2% with a lighter range to 42.1%. "at": [0] "ORI test sequences R03, R05" + "reported by the authors", [1]
    frame-rate range grows, [2] the 1x bar of the earlier systems, [3] memory panel, [4] "real-world indoor + outdoor datasets",
    [5] "localization: competitive" and "rendering: high quality" (words, no numbers), [6] "developers' own results, a
    preprint", [7] "not yet independently checked"."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.04, 0.12, 0.25, 0.35, 0.5, 0.58, 0.75, 0.84))]
    f0, f1 = (list(p.get("fps", [2.36, 3.02])) + [2.36, 3.02])[:2]
    m0, m1 = (list(p.get("mem", [57.9, 71.8])) + [57.9, 71.8])[:2]
    R.set_camera(yaw=0.0, pitch=0.0, dist=6.2 * (1 - 0.03 * ease(t / dur)), target=(0, 0, 0))
    x0, L = -1.55, 3.0
    grey = (0.55, 0.58, 0.66)

    def bar(y, v0, v1, c, al=1.0, hh=0.13):
        if al > 0 and v1 > v0:
            R.poly([(x0 + L * v0, y - hh, 0), (x0 + L * v1, y - hh, 0), (x0 + L * v1, y + hh, 0), (x0 + L * v0, y + hh, 0)], c, al, shade=False)

    def name(y, text, c, al):
        R.label((x0 + 0.019 * len(text), y, 0), text, c, 0.026, al)

    # panel 1: frame rate (axis 0..3.5x)
    sc = 1 / 3.5
    pa = grow(t, a[1] - 0.4, 0.5)
    if pa > 0:
        R.label((0, 2.6, 0), "frame rate vs VINGS-Mono, VIGS-SLAM", "white", 0.03, pa)
        R.line((x0, 0.82, 0), (x0 + L, 0.82, 0), "grey", 0.012, pa)
        for v in (0, 1, 2, 3):
            R.line((x0 + L * v * sc, 0.82, 0), (x0 + L * v * sc, 0.74, 0), "grey", 0.01, pa)
            R.label((x0 + L * v * sc, 0.58, 0), f"{v}x", "grey", 0.026, pa)
    e = grow(t, a[2], 0.6)
    if e > 0:
        name(2.2, "earlier systems = 1x", "grey", e)
        bar(1.9, 0, sc * e, grey)
    g = grow(t, a[1], 1.2)
    if g > 0:
        name(1.45, "HyViGS-SLAM", "amber", min(1.0, 2 * g))
        bar(1.15, 0, f0 * sc * g, "amber")
        u = min(1.0, max(0.0, (g - 0.6) / 0.4))
        if u > 0:
            bar(1.15, f0 * sc, (f0 + (f1 - f0) * u) * sc, _mix("amber", (0.1, 0.1, 0.15), 0.5))
            R.label((x0 + L * (f0 + f1) / 2 * sc, 1.45, 0), f"{f0:.2f}x to {f1:.2f}x", "amber", 0.03, u)
    # panel 2: peak GPU memory (earlier systems = 100%)
    ma = grow(t, a[3], 0.6)
    if ma > 0:
        R.label((0, -0.05, 0), "peak GPU memory", "white", 0.03, ma)
        name(-0.45, "earlier systems = 100%", "grey", ma)
        bar(-0.75, 0, 1.0 * ma, grey)
        g2 = grow(t, a[3] + 0.3, 1.2)
        lo, hi = (100 - m1) / 100, (100 - m0) / 100
        name(-1.2, "HyViGS-SLAM", "cyan", min(1.0, 2 * g2))
        bar(-1.5, 0, lo * g2, "cyan")
        u = min(1.0, max(0.0, (g2 - 0.6) / 0.4))
        if u > 0:
            bar(-1.5, lo, lo + (hi - lo) * u, _mix("cyan", (0.1, 0.1, 0.15), 0.5))
            R.label((x0 + L * hi + 0.95, -1.5, 0), f"{m0:g}% to {m1:g}% lower", "cyan", 0.028, u)
    # verdicts in words, and the caveat
    top = 0.15 if up else 0.13
    _note(R, "ORI test sequences R03, R05", 0.5, top, 0.03, "white", grow(t, a[0], 0.4))
    _note(R, "reported by the authors", 0.5, top + 0.04, 0.026, "grey", grow(t, a[0], 0.4))
    ra = grow(t, a[4], 0.5)
    if ra > 0:
        R.label((0, -2.05, 0), "real-world indoor + outdoor datasets:", "white", 0.028, ra)
        R.label((0, -2.45, 0), "localization: competitive", "green", 0.03, grow(t, a[5], 0.5))
        R.label((0, -2.85, 0), "rendering: high quality", "green", 0.03, grow(t, a[5] + 1.3, 0.5))
    _note(R, "developers' own results, a preprint", 0.5, 0.722 if up else 0.84, 0.028, "amber", grow(t, a[6], 0.4))
    _note(R, "not yet independently checked", 0.5, 0.75 if up else 0.88, 0.028, "amber", grow(t, a[7], 0.4))
    for x in (x0, x0 + L):
        R.bound((x, 2.75, 0), 0.02); R.bound((x, -3.0, 0), 0.02)
    R.fit_box = (0.06, 0.21, 0.84, 0.665) if up else (0.05, 0.2, 0.95, 0.8)


SCENES.update({"slam_room": s_slam_room, "slam_sparse": s_slam_sparse, "slam_splats": s_slam_splats,
               "slam_lanes": s_slam_lanes, "slam_results": s_slam_results})
