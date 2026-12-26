"""Simulated worlds for Only Nerds: scenes that draw real runs (gravity, impacts, forecasts) instead of diagrams.

Everything is computed: simprep.py and simruns/ make the data in simdata/, this module only draws it. Glowing particles, planets and
shaded balls are painted by fx.c (compiled on first use) on the background; labels and lines go through nerd3d as usual,
with the same camera, so they stay attached to the picture. Used by the "simulated future" and "unknown past" videos.
"""
import ctypes, hashlib, json, math, os, subprocess, sys, tempfile
from functools import lru_cache
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("ON_SIMDATA", HERE / "simdata"))
FP, UP = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint8)
CYAN, AMBER, VIOLET, PINK, GREEN, ORANGE = (.22, .74, .97), (.98, .75, .14), (.65, .55, .98), (.96, .45, .71), (.13, .77, .37), (.98, .45, .09)


@lru_cache(1)
def lib():
    src = HERE / "fx.c"
    so = Path(tempfile.gettempdir()) / f"onfx-{hashlib.sha256(src.read_bytes()).hexdigest()[:16]}.so"
    if not so.exists():
        tmp = so.with_suffix(f".{os.getpid()}.so")
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", str(src), "-o", str(tmp), "-lm"], check=True)
        tmp.rename(so)
    return ctypes.CDLL(str(so))


def fp(a):
    a = np.ascontiguousarray(a, np.float32)
    return a, a.ctypes.data_as(FP)


def cf(x):
    return ctypes.c_float(float(x))


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def grow(t, a=0.0, d=1.0):
    return ease((t - a) / d)


def wide(R):
    return R.W >= R.H


def proj32(R, P):
    v = (np.asarray(P, np.float32) - R.cam_pos.astype(np.float32)) @ R.R.T.astype(np.float32)
    z = np.maximum(v[:, 2], .05)
    return (R.cx + R.fit_dx + R.f * v[:, 0] / z).astype(np.float32), (R.cy + R.fit_dy - R.f * v[:, 1] / z).astype(np.float32), z


_acc = {}


def glow(R, layers, gain=1.0):
    """layers: list of (points (n,3), world radius or None, colours (n,3) or (3,), pixel radius at 4K or None)."""
    def paint(px):
        key = (R.W, R.H)
        if key not in _acc:
            _acc[key] = np.zeros((R.H, R.W, 3), np.float32)
        a = _acc[key]; L = lib(); ap = a.ctypes.data_as(FP)
        L.acc_clear(ap, R.W, R.H)
        for x, y, r, c in ready:
            L.acc_splat(ap, R.W, R.H, len(x), fp(x)[1], fp(y)[1], fp(r)[1], fp(c)[1])
        L.acc_blend(ap, px.ctypes.data_as(UP), R.W, R.H, px.shape[1], cf(gain))
    ready = []
    k = R.unit / 2160
    for P, rw, c, rp in layers:
        if len(P) == 0:
            continue
        x, y, z = proj32(R, P)
        r = (R.f * np.asarray(rw, np.float32) / z) if rp is None else np.full(len(x), rp * k, np.float32) if np.isscalar(rp) else np.asarray(rp, np.float32) * k
        small = np.maximum(r, 1.0)          # keep the light when a point is under a pixel (previews)
        c = np.broadcast_to(np.asarray(c, np.float32), (len(x), 3)) * np.minimum(1, (r / small) ** 2)[:, None]
        ready.append((x, y, small.astype(np.float32), c.astype(np.float32)))
    R.raster.append(paint)


def balls(R, P, rad, c, amb=.3):
    """Opaque shaded balls, nearest on top (Moon impact)."""
    x, y, z = proj32(R, P); r = (R.f * np.broadcast_to(np.asarray(rad, np.float32), x.shape) / z).astype(np.float32)
    o = np.argsort(-z); x, y, r, c = x[o], y[o], r[o], np.asarray(c, np.float32)[o]
    Lc = R.R @ R.light
    R.raster.append(lambda px: lib().balls(px.ctypes.data_as(UP), R.W, R.H, px.shape[1], len(x), fp(x)[1], fp(y)[1], fp(r)[1], fp(c)[1], fp(Lc)[1], cf(amb)))


def planet(R, center, rad, tex, yaw=0.0, tilt=0.0, light=None, amb=.2, rim=(.35, .65, 1.), rimk=.6, alpha=1.0, mode=0, spots=None):
    """Ray-traced textured sphere with the frame's camera. Texture is equirectangular, centre column = longitude 0."""
    cam, RR, f, cx, cy = R.cam_pos.copy(), R.R.copy(), R.f, R.cx + R.fit_dx, R.cy + R.fit_dy
    B = body(yaw, tilt).T
    L = np.asarray(light if light is not None else R.light, float); L = L / np.linalg.norm(L)
    sp = np.zeros((1, 4)) if spots is None or not len(spots) else np.asarray(spots); ns = 0 if spots is None else len(spots)
    R.bound(center, rad)
    R.raster.append(lambda px: lib().sphere(px.ctypes.data_as(UP), R.W, R.H, px.shape[1], fp(cam)[1], fp(RR)[1], cf(f), cf(cx), cf(cy), fp(np.asarray(center, float))[1], cf(rad),
                                            fp(B)[1], tex.ctypes.data_as(UP), tex.shape[1], tex.shape[0], fp(L)[1], cf(amb), fp(np.asarray(rim))[1], cf(rimk), cf(alpha), mode, ns, fp(sp)[1]))


def body(yaw, tilt=0.0):
    """Body -> world rotation: spin about north, then lean the pole toward the camera side."""
    c, s, a, b = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt)
    return np.array([[1, 0, 0], [0, a, -b], [0, b, a]]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def ll(lon, lat, r=1.0):
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack(np.broadcast_arrays(np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)), -1) * np.asarray(r)[..., None]


def front(R, P, center, rad):
    """True for points not hidden behind the sphere."""
    d = P - R.cam_pos; o = np.asarray(center) - R.cam_pos; n = np.linalg.norm(d, axis=1); u = d / n[:, None]
    tb = u @ o; m2 = (o @ o) - tb * tb
    return ~((m2 < rad * rad * .998) & (n > tb))


# ------------------------------------------------------------------ textures
def _noise(h, w, oct_, seed, base=4):
    import cv2
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(oct_):
        gh, gw = base * 2 ** o, base * 2 ** (o + 1)
        g = rng.random((gh + 3, gw)).astype(np.float32); g = np.concatenate([g, g[:, :3]], 1)
        # periodic in longitude: sample a wrapped grid
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        out += amp * cv2.remap(g, xx / w * gw, yy / h * gh, cv2.INTER_CUBIC); amp *= .55
    return (out - out.min()) / (out.max() - out.min())


@lru_cache(8)
def earth_tex(style="night"):
    import cv2
    m = cv2.imread(str(DATA / "land.png"), 0); h, w = m.shape; k = (m / 255).astype(np.float32)[..., None]
    n = _noise(h, w, 6, 3)[..., None]
    coast = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
    sea, land, edge = {"night": ((.020, .055, .13), (.09, .15, .24), (.30, .52, .72)), "day": ((.05, .27, .55), (.30, .60, .36), (.70, .92, .80))}[style]
    img = np.array(sea) * (1 - k) * (.8 + .35 * n) + np.array(land) * k * (.6 + .8 * n)
    img = img * (1 - .75 * coast) + np.array(edge) * .75 * coast
    if style == "night":  # latitude/longitude grid, 15 degrees
        g = np.zeros((h, w, 1), np.float32)
        for i in range(1, 12): g[int(i * h / 12) - 1:int(i * h / 12) + 2] = 1
        for i in range(24): c = int(i * w / 24); g[:, max(0, c - 1):c + 2] = 1
        img += g * .035
    return np.ascontiguousarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


@lru_cache(8)
def rock_tex(kind="moon"):
    import cv2
    h, w = 1024, 2048
    rng = np.random.default_rng(12)
    n = _noise(h, w, 7, 21); big = _noise(h, w, 3, 5)
    if kind == "moon":
        g = .62 + .25 * (n - .5); g -= .25 * np.clip((big - .52) * 6, 0, 1)
        g = g.astype(np.float32)
        for _ in range(900):  # craters: dark floor, bright rim
            la = math.asin(rng.uniform(-.97, .97)); x, y = rng.random() * w, (.5 - la / math.pi) * h; r = 2.2 / rng.random() ** .55; r = min(r, 46)
            ax = (int(r / math.cos(la)), int(r)); cv2.ellipse(g, (int(x), int(y)), ax, 0, 0, 360, float(rng.uniform(.62, .85)), 2, cv2.LINE_AA)
            cv2.ellipse(g, (int(x), int(y)), (max(1, ax[0] - 2), max(1, ax[1] - 2)), 0, 0, 360, float(rng.uniform(.38, .55)), -1, cv2.LINE_AA)
        g = cv2.GaussianBlur(g, (0, 0), 1.0)
        img = g[..., None] * np.array([1.0, .98, .94])
    elif kind == "sun":
        fine = _noise(h, w, 4, 9, 48)
        img = np.stack([np.full((h, w), 1.0), .62 + .26 * fine + .06 * n, .12 + .28 * fine], -1)
    elif kind == "early":  # young Earth: seas and unknown land shapes, drawn soft on purpose
        k = np.clip((big * .7 + n * .3 - .55) * 7, 0, 1)[..., None]
        img = np.array([.05, .20, .34]) * (1 - k) + np.array([.42, .34, .26]) * k * (.7 + .6 * n[..., None])
    elif kind == "ice":
        img = np.array([.35, .72, .85]) * (.8 + .3 * big[..., None])
    return np.ascontiguousarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def tag(R, text, a=1.0):
    R.screen_text(text, .5, .815, .058, "amber", a, weight="Bold")
    R.fit_box = (.05, .10, .95, .765)


def curve_pts(P, n=4):
    """Resample polylines (m, k, 3) n times finer along k."""
    m, k, _ = P.shape; u = np.linspace(0, k - 1, (k - 1) * n + 1); i = np.minimum(u.astype(int), k - 2); f = (u - i)[None, :, None]
    return P[:, i] * (1 - f) + P[:, i + 1] * f


# ------------------------------------------------------------------ the shape of a forecast
@lru_cache(2)
def _fan(seed=3, n=700, k=90):
    rng = np.random.default_rng(seed); w = np.cumsum(rng.normal(size=(n, k)), 1) / math.sqrt(k)
    w = np.concatenate([np.zeros((n, 1)), w], 1) + rng.normal(size=(n, 1)) * np.linspace(0, .12, k + 1)[None]
    return w


def s_fan(R, t, dur, p):
    """Many possible lines from one moment: a point (0D), a line (1D), a fan (2D), then the odds as height (3D). {"mode":"future"|"past",
    "at":[f1,f2,f3]} at = when (share of the scene) the line, the fan and the height appear. "past" runs it backwards and clue gates remove most lines."""
    past = p.get("mode") == "past"; at = p.get("at", [.15, .32, .6]); T = [a * dur for a in at]
    w = _fan(8 if past else 3); n, k = w.shape; Y = w * .62
    a3 = grow(t, T[2], 2.2); a2 = grow(t, T[1], 2.2); a1 = grow(t, T[0], 1.6)
    R.set_camera(yaw=(.55 * a3 + .05 * math.sin(.3 * t)) * (1 if past else -1), pitch=.06 + .30 * a3, dist=6.2)
    x = np.linspace(-2.7, 2.7, k) * (-1 if past else 1)
    P = np.zeros((n, k, 3)); P[..., 0] = x; P[..., 1] = Y * a2
    rank = np.argsort(np.argsort(w[:, -1])) / (n - 1); mid = 1 - np.abs(rank - .5) * 2
    c = np.outer(mid, CYAN) + np.outer(1 - mid, (.75, .35, .95))
    alive = np.ones(n, bool); life, cut = np.ones(n), 0.
    if past:
        a3 = 0; R.set_camera(yaw=.12 * math.sin(.25 * t), pitch=.16, dist=6.2)
        ref = Y[int(np.argsort(np.abs(rank - .66))[0])]
        gates = [.32, .58, .85]
        for g, f in enumerate(gates):
            ga = grow(t, T[2] + g * (dur - T[2] - 2.5) / 3, 1.0); j = int(f * (k - 1)); half = .20
            ok = np.abs(Y[:, j] - ref[j]) < half
            if ga > 0:
                X = x[j]
                for s_ in (1, -1):
                    R.line((X, ref[j] + s_ * half, 0), (X, ref[j] + s_ * (half + .75 * ga), 0), "amber", .035, ga)
                R.label((X, ref[j] + 1.18, 0), f"clue {g + 1}", "amber", .028, ga)
            if ga > .5:                    # lines a clue rules out fade over 0.35 s
                alive &= ok; e = grow(t, T[2] + g * (dur - T[2] - 2.5) / 3 + .5, .35); life *= np.where(ok, 1, 1 - e); cut = max(cut, 0 if ok.all() else e)
    m = max(2, int(a1 * (k - 1)) + 1)
    Q = curve_pts(P[:, :m], 5)
    lum = (1 + 2 * cut) * life + .06 * (1 - life)      # life and cut stay 1 and 0 in the future video
    amp = (.13 + .5 * (1 - a2) / n * 3) * lum
    C = (c * amp[:, None])[:, None].repeat(Q.shape[1], 1).reshape(-1, 3)
    layers = [(Q.reshape(-1, 3), None, C, 4.2)]
    if a3 > 0:                         # odds: how many lines end here, as height
        e = np.linspace(-1.7, 1.7, 90); d = np.exp(-((Y[:, -1][None] - e[:, None]) / .12) ** 2).sum(1); d /= d.max()
        H = np.stack([np.full(90, x[-1]), e, d * 1.5 * a3], -1)
        R.polyline(H, "amber", .035, a3)
        for i in range(0, 90, 3):
            R.line((x[-1], e[i], 0), H[i], "amber", .012, .5 * a3)
        R.label((x[-1], -1.15, 1.75), "more lines = more likely", "amber", .028, a3)
    glow(R, layers)
    R.bound((-2.7, 0, 0), .15); R.bound((2.7, 0, 0), .15)
    if a2 > .02 or t > T[1] - 1:
        R.bound((x[-1], 1.75, 0), .02); R.bound((x[-1], -1.75, 0), .02)
    R.sphere((x[0], 0, 0), .10 + .015 * math.sin(3 * t), "red", glow=True)
    R.label((x[0], -.42, 0), "today" if past else "now", "white", .032)
    if a1 > .5:
        R.label((x[-1] * .55, -1.85 if a2 > .3 else -.42, 0), "back in time" if past else "time", "white", .028, a1)
    d = 0 if t < T[0] else 1 if t < T[1] else 2 if t < T[2] or past else 3
    if past:
        tag(R, "many pasts, one today" if t < T[2] else f"{int(alive.sum())} of {n} pasts still fit", 1)
    else:
        tag(R, ["0D: a point", "1D: a line", "2D: a fan of futures", "3D: the odds"][d])


def s_timestack(R, t, dur, p):
    """3D worlds lined up along time = 4D. {"labels":["2026","2037"], "say4d": share of the scene when the 4D tag appears}."""
    R.set_camera(yaw=.42 + .10 * math.sin(.25 * t), pitch=.20, dist=6.6)
    n = 7; tex = earth_tex("day")
    for i in range(n - 1, -1, -1):
        a = grow(t, .2 if i == 0 else .17 * dur + i * .42, 1.0)
        if a <= 0:
            continue
        X = -3.3 + i * 1.1; z = 0
        planet(R, (X, .12, z), .53 * (.6 + .4 * a), tex, yaw=.5 + .25 * t - i * .9, tilt=.3, light=(-.35, .5, .8), alpha=a * (1 - .06 * i), amb=.35, rimk=.6)
    if t > .17 * dur:
        g = grow(t, .17 * dur, 3.2)
        R.arrow((-3.8, -.85, 0), (-3.8 + 7.6 * g, -.85, 0), "amber", .035)
    L = p.get("labels", ["now", "later"])
    R.label((-3.3, -1.2, 0), L[0], "white", .03, grow(t, .5)); R.label((3.3, -1.2, 0), L[1], "white", .03, grow(t, .17 * dur + 2.6))
    R.label((0, -1.2, 0), "time", "amber", .03, grow(t, .17 * dur + .8))
    tag(R, "3D: one world" if t < float(p.get("say4d", .5)) * dur else "4D: a world, moment by moment")


# ------------------------------------------------------------------ tonight
POLE = (80.8, -72.7)


@lru_cache(1)
def _mag():
    """Rows: magnetic east, magnetic pole, third axis, in body coordinates."""
    z = ll(POLE[1], POLE[0]); e = np.cross([0, 1, 0], z); e /= np.linalg.norm(e); return np.stack([e, np.cross(z, e), z])


def edge_lat(kp):
    return 66.5 - kp * 18.5 / 9


def s_aurora(R, t, dur, p):
    """Night-side Earth with the auroral oval growing with storm strength Kp (edge at 66.5 deg geomagnetic at Kp 0, 48 at Kp 9).
    {"city":"Edinburgh","lon":-3.2,"lat":55.95,"need":5,"kp":[1,6,3.7]} kp = path of the index through the scene."""
    R.set_camera(yaw=0, pitch=.0, dist=5.2)
    r = 1.62; C = np.zeros(3); yaw = math.radians(18) + .10 * math.sin(.22 * t); tilt = .78; B = body(yaw, tilt)
    kp = float(np.interp(t / dur, np.linspace(.1, .95, len(p["kp"])), p["kp"])) if p.get("kp") else 4.
    planet(R, C, r, earth_tex("night"), yaw, tilt, light=(-.6, .35, .5), amb=.45, rimk=.8)
    n, hN = 1500, 26
    rng = np.random.default_rng(1); ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    M = _mag(); pts, cols = [], []
    for band, (off, gain) in enumerate(((0.8, 1.), (2.6, .7), (4.6, .4))):
        wob = .7 * np.sin(5 * ph + .5 * t + band) + .45 * np.sin(13 * ph - .8 * t + 2 * band) + .25 * np.sin(31 * ph + 1.3 * t)
        la = np.radians(edge_lat(kp) + off + wob * .8)
        ray = .55 + .45 * np.sin(47 * ph + 2 * np.sin(3 * ph + .7 * t) + 2.1 * t + band) * np.sin(19 * ph - 1.1 * t)
        base = np.outer(np.cos(la) * np.cos(ph), M[0]) + np.outer(np.cos(la) * np.sin(ph), M[1]) + np.outer(np.sin(la), M[2])
        h = np.linspace(0, 1, hN)
        P = (base[:, None] * (r * (1.012 + .085 * h))[None, :, None]).reshape(-1, 3) @ B.T
        v = (np.exp(-h * 2.6)[None] * ray[:, None] * gain).reshape(-1, 1)
        k = np.tile(h, n)[:, None]
        cols.append(v * ((1 - k) * np.array([.10, .95, .42]) + k * np.array([.75, .15, .65])) * (.045 + .012 * kp)); pts.append(P)
    P, c = np.concatenate(pts), np.concatenate(cols); ok = front(R, P, C, r)
    glow(R, [(P[ok], None, c[ok], 7.)])
    q = (B @ ll(p.get("lon", -3.2), p.get("lat", 55.95))) * r * 1.01
    lit = round(kp) >= float(p.get("need", 5))
    R.sphere(q, .038, "amber" if not lit else "green", glow=True)
    R.label(q + np.array([.0, -.24, 0]), p.get("city", "Edinburgh"), "amber" if not lit else "green", .030)
    R.screen_text(f"Kp {kp:.0f}", .845, .30, .075, "green" if lit else "white", 1, weight="Bold")
    R.screen_text("storm strength", .845, .365, .026, "grey")
    if p.get("chance"):
        a = grow(t, dur * float(p.get("chance_at", .62)), .8)
        R.screen_text(p["chance"], .155, .30, .085, "amber", a, weight="Bold"); R.screen_text(p.get("chance_label", ""), .155, .39, .026, "white", a, max_width=.155)
    if p.get("note"): R.screen_text(p["note"], .5, .862, .026, "grey", grow(t, 1))
    R.bound((0, 0, 0), r * 1.13); R.fit_box = (.24, .10, .76, .88 if not p.get("note") else .83)


# ------------------------------------------------------------------ warmest year
@lru_cache(4)
def _beads(n, mean, lo, hi, rec, target):
    """n runs of the year drawn from the published forecast: its middle, its 80% range and its chance of a record."""
    from scipy.interpolate import PchipInterpolator
    q = PchipInterpolator([0, .02, target, .10, .50, .90, .985, 1], [rec - .07, rec - .03, rec, lo, mean, hi, hi + .08, hi + .13])
    r = np.random.default_rng(27); v = q(r.permutation((np.arange(n) + .5) / n)); v += np.exp(-((v - mean) / .055) ** 2) * r.normal(size=n) * .024   # round off the middle
    w = .012; b = np.round(v / w).astype(int); cnt = {}; pos = np.zeros((n, 3)); per = 4
    for i, q in enumerate(b):
        j = cnt.get(q, 0); cnt[q] = j + 1; pos[i] = (q * w, j // per, j % per - 1.5)
    return v, pos, max(cnt.values()) / per


def s_beads(R, t, dur, p):
    """Thousands of simulated years piling up by temperature. {"n":3000,"mean":1.39,"lo":1.30,"hi":1.49,"record":1.26,"chance":0.94}."""
    n = int(p.get("n", 3000)); rec = p.get("record", 1.26); v, pos, top = _beads(n, p.get("mean", 1.39), p.get("lo", 1.30), p.get("hi", 1.49), rec, 1 - p.get("chance", .94))
    R.set_camera(yaw=.30 + .16 * math.sin(.22 * t), pitch=.20, dist=6.6)
    sx = 5.6 / .48; X = (pos[:, 0] - p.get("mean", 1.39)) * sx; dy = 2.55 / top; r = .068
    P = np.stack([X, -1.35 + pos[:, 1] * dy, pos[:, 2] * .15], -1)
    t0 = .4 + np.sort(np.random.default_rng(2).random(n)) * dur * .55; u = (t - t0) / .7; on = u > 0; u = np.clip(u, 0, 1)
    P[:, 1] = P[:, 1] + (1.5 - P[:, 1]) * (1 - u * u); hot = v > rec
    c = np.where(hot[:, None], (1.0, .42, .12), (.25, .70, 1.0))
    balls(R, P[on], r, c[on], .38)
    x0 = (rec - p.get("mean", 1.39)) * sx
    R.screen_text("temperature above the 1901–2000 average, °C", .5, .862, .026, "grey", grow(t, .8))
    R.poly([(x0, -1.45, -.55), (x0, 1.35, -.55), (x0, 1.35, .55), (x0, -1.45, .55)], "cyan", .22, shade=False)
    R.line((x0, -1.45, .55), (x0, 1.35, .55), "cyan", .025)
    R.label((x0 - .1, 1.62, .3), f"record to beat: +{rec:.2f} °C", "cyan", .028)
    for q in (1.2, 1.3, 1.4, 1.5, 1.6):
        R.label(((q - p.get("mean", 1.39)) * sx, -1.72, .5), f"+{q:.1f}", "grey", .026)
    R.line((-2.9, -1.45, .5), (2.9, -1.45, .5), "grey", .02)
    done = int(on.sum())
    if done:
        s = f"{int(hot[on].sum()):,} of {done:,} runs set a record"
        R.screen_text(s, .5, .805, .046, "orange", grow(t, .8)); 
    R.bound((-2.8, 0, 0), .1); R.bound((2.8, 0, 0), .1); R.fit_box = (.05, .10, .95, .755)


# ------------------------------------------------------------------ the crescent
def s_crescent(R, t, dur, p):
    """The very young Moon after sunset, lit from almost behind (elongation in degrees), with the odds of two dates beside it.
    {"elong":11.5,"place":"South Africa","days":[["Mon 8 Feb",51],["Tue 9 Feb",49]],"odds_at":.6}."""
    R.set_camera(yaw=0, pitch=0, dist=14, fov=20.14)
    e = math.radians(p.get("elong", 11.5)); d = np.array([-.88, -.47, 0]); d /= np.linalg.norm(d)   # the Sun is below the horizon, lower left
    L = math.sin(e) * d + np.array([0, 0, -math.cos(e)])
    a = ease((t - dur * float(p.get("odds_at", .6))) / 1.2); X = 0 - 1.75 * a
    glow(R, [(np.array([[X - 3.4, -5.4, 0]]), 5.2, np.array([[1.0, .42, .12]]) * .55, None), (np.array([[0, -5.5, 0]]), 5.6, np.array([[.6, .25, .55]]) * .35, None)])
    y0 = .42 - .50 * t / dur
    planet(R, (X, y0, 0), 1.45, rock_tex("moon"), yaw=.4 + .02 * t, light=L, amb=.10, rimk=0)
    # the lit edge scatters in the camera the way a real thin crescent does
    ang = np.linspace(-1.25, 1.25, 300); base = math.atan2(d[1], d[0]); q = np.stack([X + 1.44 * np.cos(base + ang), y0 + 1.44 * np.sin(base + ang), np.zeros(300)], -1)
    glow(R, [(q, .10, np.outer(np.cos(ang / 1.25 * np.pi / 2) ** 1.5, (1., .93, .8)) * .10, None)])
    R.label((X, y0 - 1.72, 0), p.get("caption", "the Moon, about a day old"), "white", .028, grow(t, 1))
    if a > 0:
        R.label((1.95, 1.45, 0), p.get("place", ""), "white", .036, a)
        for i, (day, v) in enumerate(p.get("days", [])):
            x = 1.35 + i * 1.2; h = 2.2 * v / 100 * a; c = ("amber", "violet")[i]
            for z in (-.18, .18):
                pass
            q = [(x - .32, -.95, 0), (x + .32, -.95, 0), (x + .32, -.95 + h, 0), (x - .32, -.95 + h, 0)]
            R.poly(q, c, .95 * a, shade=False)
            R.label((x, -.95 + h + .25, 0), f"{v}%", c, .038, a); R.label((x, -1.25, 0), day, c, .027, a)
    R.bound((-1.75, .42, 0), 1.5); R.bound((1.2, .15, 0), 1.45)


# ------------------------------------------------------------------ the Sun
MONTHS = [2026.4, 2027.4, 2027.9, 2028.4, 2029.4, 2031.6, 2032.0]
MID, LOW, HIGH = [85, 57, 46, 37, 22, 3, 5], [85, 41, 26, 21, 9, 0, 0], [85, 79, 62, 60, 48, 14, 22]


@lru_cache(1)
def _spots():
    r = np.random.default_rng(6); return r.random((60, 40, 3)), 2.5 + 3 * r.random(60), r.random(60)


def s_sun(R, t, dur, p):
    """The Sun losing its spots toward the next minimum, beside the forecast and its 80% band (solar cycle 25)."""
    R.set_camera(yaw=0, pitch=0, dist=14, fov=20.14)
    u = ease(min(1, max(0, (t - dur * .12) / (dur * .7)))); yr = 2026.4 + (2031.6 - 2026.4) * u; ssn = float(np.interp(yr, MONTHS, MID))
    H, life, off = _spots(); want = ssn / 85 * 26; sp = []
    lat0 = 16 - 10 * (yr - 2026.4) / 5.2                # Sporer's law: spots drift toward the equator as a cycle ages
    for i in range(60):
        a = min(1, max(0, want - i))
        if a <= 0:
            continue
        s = t / life[i] + off[i]; k, f = int(s) % 40, s % 1; h = H[i, k]
        size = a * math.sin(math.pi * f) ** .5 * (.022 + .05 * h[2] ** 2)
        if size > .004:
            v = ll((h[0] - .5) * 360 + 0, (1 if i % 2 else -1) * (lat0 + (h[1] - .5) * 9)); sp.append((*v, math.cos(size)))
    c = (-2.05, .1, 0)
    glow(R, [(np.array([c]), 2.9, np.array([[1., .5, .12]]) * .55, None)])
    planet(R, c, 1.45, rock_tex("sun"), yaw=.22 * t, tilt=.1, mode=1, rim=(1., .55, .15), rimk=.9, spots=sp)
    X = lambda y: .15 + (y - 2026.4) / 6.4 * 3.35
    Y = lambda s: -1.25 + s / 95 * 2.5
    ys = np.linspace(2026.4, yr, max(2, int(60 * u) + 2)); lo, hi, md = (np.interp(ys, MONTHS, q) for q in (LOW, HIGH, MID))
    for i in range(len(ys) - 1):
        if ys[i] >= 2029.4: break      # the forecast gives a range only this far
        R.poly([(X(ys[i]), Y(lo[i]), 0), (X(ys[i + 1]), Y(lo[i + 1]), 0), (X(ys[i + 1]), Y(hi[i + 1]), 0), (X(ys[i]), Y(hi[i]), 0)], "amber", .30, shade=False)
    for i in range(len(ys) - 1):
        if ys[i + 1] <= 2029.45 or i % 4 < 2:
            R.line((X(ys[i]), Y(md[i]), .02), (X(ys[i + 1]), Y(md[i + 1]), .02), "amber", .04)
    a = grow(yr, 2030.2, .8)
    if a > 0:                          # 80% window for the minimum: August 2030 to July 2032
        R.poly([(X(2030.6), Y(0), 0), (X(2032.55), Y(0), 0), (X(2032.55), Y(30), 0), (X(2030.6), Y(30), 0)], "cyan", .28 * a, shade=False)
        R.label((X(2031.6), Y(42), 0), "low: about Aug 2031", "cyan", .026, a)
    R.sphere((X(yr), Y(md[-1]), .05), .075, "white", glow=True)
    R.line((X(2026.4), Y(0), 0), (X(2032.8), Y(0), 0), "grey", .02); R.line((X(2026.4), Y(0), 0), (X(2026.4), Y(98), 0), "grey", .02)
    for y in (2027, 2029, 2031):
        R.label((X(y + .0), Y(0) - .28, 0), str(y), "grey", .026)
    R.label((X(2029.9), Y(88), 0), "sunspot number", "amber", .028); R.label((X(2029.9), Y(74), 0), "shaded: 80% ranges", "grey", .023)
    R.label((c[0], -1.72, 0), f"year {int(yr + .0001)}", "white", .034)


# ------------------------------------------------------------------ earthquakes: odds, not dates
def s_decades(R, t, dur, p):
    """1,000 simulated decades as a field of beads; the ones with a strong earthquake rise. {"cities":[["Los Angeles",84],["Istanbul",73],
    ["Johannesburg",6.2]], "at":[0,.4,.7]} percentages = long-run chance of at least one M6+ within 300 km in ten years."""
    R.set_camera(yaw=.22 + .16 * math.sin(.15 * t), pitch=.62, dist=6.9)
    C, at = p["cities"], [a * dur for a in p.get("at", [0, .4, .7])]; k = max(i for i, a in enumerate(at) if t >= a); s = t - at[k]
    rng = np.random.default_rng((100, 128, 200)[k % 3]); nx, nz = 50, 20; hit = rng.random(nx * nz) < 1 - math.exp(math.log(1 - C[k][1] / 100)); when = rng.random(nx * nz)
    gx, gz = np.meshgrid(np.linspace(-3.7, 3.7, nx), np.linspace(-1.4, 1.4, nz)); gx, gz = gx.ravel(), gz.ravel()
    seg = (at[k + 1] if k + 1 < len(at) else dur) - at[k]; T0 = (float(p.get('start', .02)) * dur if k == 0 else .25) + when * min(3.2, .42 * seg); u = np.clip((s - T0) / .5, 0, 1); ju = hit * u; amp = np.exp(-np.maximum(0, s - T0 - .3) * 1.6) * (s > T0) * hit
    y = -.75 + ju * (.42 + .20 * amp * np.sin(18 * (s - T0)))
    rel = min(1, s / .4); c = np.outer(1 - ju, (.16, .34, .62)) + np.outer(ju, (1., .55, .12))
    balls(R, np.stack([gx, y, gz], -1), .062 + .018 * ju, c, .42)
    m = hit & (s > T0)
    a = min(1, s / .5) * (min(1, max(0, (at[k + 1] - t) / .4)) if k + 1 < len(at) else 1)
    R.screen_text(C[k][0], .5, .155, .056, "white", a); R.screen_text(f"{int(m.sum())} of 1,000 simulated decades" if m.any() else "1,000 simulated decades", .5, .235, .038, "amber", a, weight="Bold")
    R.screen_text("one bead = ten years; raised = at least one magnitude 6 or stronger within 300 km", .5, .84, .026, "grey", 1)
    [R.bound((a, -.35, b), .1) for a in (-3.7, 3.7) for b in (-1.4, 1.4)]; R.fit_box = (.05, .28, .95, .79)


# ------------------------------------------------------------------ people
@lru_cache(1)
def _people():
    return np.load(DATA / "people.npy")


def s_people(R, t, dur, p):
    """One light per million people, 8,318 today to 9,000 in November 2037, placed around each country's cities."""
    Q = _people(); u = min(1, max(0, (t - dur * .30) / (dur * .5))); r = 1.72; yaw = -math.radians(112 - 96 * ease(t / dur)); tilt = .30
    R.set_camera(yaw=0, pitch=0, dist=5.6); C = np.zeros(3)
    planet(R, C, r, earth_tex("night"), yaw, tilt, amb=.5, rimk=.7, light=(-.3, .5, .8))
    alive = (Q[:, 2] <= u) & (Q[:, 3] > u) if u < 1 else (Q[:, 2] <= 1) & (Q[:, 3] > 1)
    P = (ll(Q[:, 0], Q[:, 1], np.full(len(Q), r * 1.006)) @ body(yaw, tilt).T); ok = alive & front(R, P, C, r); new = Q[:, 2] > 0
    age = np.clip((u - Q[:, 2]) * dur * .5, 0, 5); c = np.where(new[:, None], (1.0, .28, .55), (1.0, .72, .28))
    glow(R, [(P[ok], .021, c[ok] * .9, None), (P[ok & new], .055, c[ok & new] * (.22 + 1.2 * np.exp(-age[ok & new] * 2))[:, None], None)])
    n = int(alive.sum()); yr = 2026.98 + u * (2037.84 - 2026.98)
    R.screen_text(f"{n / 1000:.3f}", .155, .30, .10, "amber", 1, weight="Bold"); R.screen_text("billion people", .155, .385, .030, "white")
    R.screen_text(f"{int(yr)}", .845, .30, .10, "white", 1, weight="Bold")
    R.screen_text("1 light = 1 million", .845, .385, .026, "grey"); R.screen_text("pink = added since 2026", .845, .43, .026, "pink", grow(t, dur * .32), max_width=.25)
    R.fit_box = (.26, .10, .74, .88)


# ------------------------------------------------------------------ more than three dimensions
def s_hyper(R, t, dur, p):
    """An n-dimensional cube built one direction at a time and rotated in all of them, drawn as its 3D shadow.
    {"names":["left-right","near-far","up-down","time","the odds"], "at":[...]} at = share of the scene when each direction is added."""
    names = p.get("names", ["left-right", "near-far", "up-down", "time", "the odds"]); D = len(names); at = p.get("at") or [i / (D + 1) for i in range(D)]
    R.set_camera(yaw=.5 + .10 * math.sin(.2 * t), pitch=.28, dist=6.8)
    ext = np.array([grow(t, a * dur, 1.3) for a in at]); cols = ["cyan", "green", "blue", "violet", "amber", "pink"]
    V = np.array([[1 if i >> k & 1 else -1 for k in range(D)] for i in range(2 ** D)], float) * ext
    M = np.eye(D)
    for i, j, s in [(0, 3, .33), (1, 4, .27), (2, 3, .21), (0, 4, .17), (3, 4, .15), (0, 2, .10)]:
        if i < D and j < D:
            q = np.eye(D); a = s * max(0, t - at[max(i, j)] * dur); q[i, i] = q[j, j] = math.cos(a); q[i, j] = -math.sin(a); q[j, i] = math.sin(a); M = q @ M
    W = V @ M.T; k = np.ones(len(W))
    for d in range(3, D):
        k *= 3.4 / (3.4 - W[:, d])
    X = W[:, :3] * k[:, None] * .82; shown = int((ext > .02).sum()); X = X[:, [0, 2, 1]]
    used = set()
    for i in range(2 ** D):
        if any(ext[d] < .02 and (i >> d & 1) for d in range(D)):
            continue
        for d in range(D):
            if ext[d] > .02 and not i >> d & 1:
                R.line(X[i], X[i | 1 << d], cols[d], .026, .9)
        R.sphere(X[i], .055, "white")
    for d in range(D):
        R.screen_text(f"{d + 1}D  {names[d]}", .15, .22 + .105 * d, .034, cols[d], ext[d], max_width=.24)
    R.fit_box = (.30, .10, .95, .88)


# ------------------------------------------------------------------ ten dimensions side by side, then as many as you like
AX = [("left-right", "", "", ""), ("near-far", "Los Angeles", "", ""), ("up-down", "", "", ""), ("time", "May 2027", "2026", "2037"), ("the odds", "", "rare", "likely"),
      ("storms", "Kp index", "0", "9"), ("warmth", "°C, 2027", "+1.1", "+1.7"), ("sunspots", "May 2027", "0", "140"), ("quakes", "10 years", "0", "8"), ("people", "billions", "8.2", "8.5")]
AXC = np.array([CYAN, GREEN, (.36, .55, 1.), VIOLET, AMBER, (.30, .95, .62), (1., .42, .20), (1., .86, .35), (.96, .45, .71), (.55, .85, 1.)])


@lru_cache(1)
def _futures(n=300, seed=11):
    """n complete futures for Los Angeles in May 2027 as heights 0..1 on ten axes, and how likely each is (0..1). Independent draws, one per
    equal slice of each forecast, so the shares match the published ones. Place and time are fixed; population has one central projection only."""
    from scipy import stats
    from scipy.optimize import brentq
    r = np.random.default_rng(seed); q = lambda: r.permutation((np.arange(n) + .5) / n)
    # storm index: a gamma curve with one night in ten reaching Kp 5 (the published chance) and a middle night of 3 (our choice)
    k = brentq(lambda k: stats.gamma.ppf(.9, k) / stats.gamma.ppf(.5, k) - 5 / 3, .5, 60); G = stats.gamma(k, scale=5 / stats.gamma.ppf(.9, k)); kp = np.minimum(G.ppf(q()), 9)
    big = _beads(3000, 1.39, 1.30, 1.49, 1.26, .06)[0]; tm = np.sort(big)[(q() * 3000).astype(int)]; K = stats.gaussian_kde(big)   # the runs of the "beads" scene
    S = stats.lognorm(math.log(79 / 41) / 2 / 1.28155, scale=57); sn = S.ppf(q())                       # 57, 80% range 41-79
    m = -math.log(.16); E = stats.poisson(m); eq = E.ppf(q())                                          # 84% chance of at least one
    rel = lambda d: np.log(d / d.max())
    L = rel(G.pdf(kp)) + rel(K(tm)) + rel(S.pdf(sn)) + rel(E.pmf(eq)); lo = np.quantile(L, .02); like = np.clip((L - lo) / (L.max() - lo), 0, 1)
    ppl = 8.318 + 186e-6 * 141                                                                          # 25 Dec 2026 to 15 May 2027
    H = np.stack([np.full(n, (180 - 118.2) / 360), np.full(n, (90 + 34.05) / 180), np.full(n, .30), np.full(n, .125), .06 + .88 * like, kp / 9, (tm - 1.1) / .6, sn / 140,
                  (eq + r.uniform(-.10, .10, n)) / 8, np.full(n, (ppl - 8.2) / .3)], 1)
    return np.clip(H, 0, 1), like


@lru_cache(1)
def _flines():
    """The futures as finely sampled curves from axis 4 to axis 10 (closer samples where they are steep; each line has its own phase, so no banding)."""
    H, like = _futures(); n = len(H); r = np.random.default_rng(1)
    b = np.concatenate([3 + i + np.arange(k) / k for i, k in enumerate((150, 110, 80, 70, 80, 90))]); w = np.concatenate([np.full(k, 1 / k) for k in (150, 110, 80, 70, 80, 90)])
    U = b[None] + r.random((n, 1)) * w[None]; a = np.minimum(U.astype(int), 8); f = U - a; f = f * f * (3 - 2 * f); I = np.arange(n)[:, None]
    C = np.outer(1 - like, (.42, .20, .95)) + np.outer(like, (1., .80, .34)); amp = .045 + .34 * like ** 2.6
    return U.astype(np.float32), (H[I, a] * (1 - f) + H[I, a + 1] * f).astype(np.float32), (C * amp[:, None]).astype(np.float32), (14 * r.random((n, 1))).astype(np.float32)


def s_axes(R, t, dur, p):
    """Ten dimensions as parallel axes: ten directions grow from one point, stand up side by side, and complete simulated futures run across
    them; then the row of axes runs on without end. {"at":[five shares: axes 6D..10D light], "stand", "line", "all", "more", "billion"} = shares of the scene."""
    T = lambda k, d: float(p.get(k, d)) * dur
    on = [.15 + .28 * i for i in range(5)] + [a * dur for a in p.get("at", [.12, .15, .19, .23, .27])]
    ts, tl, ta, tm, tb = T("stand", .42), T("line", .5), T("all", .6), T("more", .72), T("billion", .93)
    st = grow(t, ts, 1.7); mv = grow(t, tm - .4, 3.0); sp, h0, h1 = 1.12, -.92, 1.55
    # camera: in front of the row, then behind its first axis, looking along it
    R.set_camera(yaw=.022 * math.sin(.5 * t) * (1 - mv) - 1.04 * mv, pitch=.03 + .035 * mv, dist=8 + .75 * mv - .10 * max(0, t - tm) * mv, target=(-1.25 * mv, .16 * mv, 0))
    j = np.arange(10); X = (j - 4.5) * sp; Z = -.10 * np.abs(j - 4.5) * (1 - mv)
    th = -math.pi / 2 - 2 * math.pi * (j + .5) / 10 + .06 * math.sin(.4 * t); wz = .8 * np.where(j % 2, 1, -1) * np.cos(.35 * t + j)
    tip = np.stack([2.75 * np.cos(th), .28 + 1.42 * np.sin(th), wz], -1); org = np.array([0, .28, 0])
    A = org * (1 - st) + np.stack([X, np.full(10, h0), Z], -1) * st                                     # the ring of directions unrolls into a row
    d2 = tip - org; ln = np.hypot(d2[:, 0], d2[:, 1]) * (1 - st) + (h1 - h0) * st; an = np.unwrap(np.arctan2(d2[:, 1], d2[:, 0])); an += -2 * math.pi * round((an[4] + 1.5 * math.pi) / (2 * math.pi)); an = an * (1 - st) - 1.5 * math.pi * st
    B = A + np.stack([ln * np.cos(an), ln * np.sin(an), wz * (1 - st)], -1)
    sh = lambda P: (lambda xy: ((xy[0] - R.cx) / R.W + .5, xy[1] / R.H))(R.project(P)[0][0])
    g = np.array([grow(t, a, .55) for a in on]); fl = np.array([math.exp(-max(0, t - a - .3) * 1.8) if t > a else 0 for a in on]); layers = []
    s = np.linspace(0, 1, 260)[:, None]
    dim = 1 - .35 * grow(t, tl, 1.5) * (1 - mv)
    for i in range(10):
        if g[i] > 0:
            layers.append((A[i] + (B[i] - A[i]) * s * g[i], None, AXC[i] * (.42 + 1.1 * fl[i]) * dim, 9.))
            layers.append((A[i] + (B[i] - A[i]) * s[::4] * g[i], None, AXC[i] * (.05 + .16 * fl[i]) * dim, 34.))
    if st < 1:
        layers.append((org[None], None, np.array([.9, .95, 1.]) * (1 - st), 70.))
    # the futures
    H, like = _futures()
    one = int(np.argsort(-like)[18]); head = 9 * grow(t, tl, max(1.2, ta - tl - .2))
    if t > ta:
        U, Y, C, ph = _flines(); ho = 3 + 6.6 * grow(t, ta, 2.0); m = U < ho                          # a bright pulse runs along each line
        v = np.clip((ho - U) / .6, 0, 1) * (1 + .9 * np.exp(-((U - (1.9 * t + ph) % 14 + 1) / .22) ** 2)) * (1 - .20 * mv)
        P = np.empty(U.shape + (3,), np.float32); P[..., 0] = (U - 4.5) * sp; P[..., 1] = h0 + (h1 - h0) * Y; P[..., 2] = -.10 * np.abs(U - 4.5) * (1 - mv)
        layers.append((P[m], None, (C[:, None] * v[..., None])[m].astype(np.float32), 5.2 - 1.7 * mv))
    if t > tl:
        u1 = np.linspace(0, head, int(700 * head) + 2); a1 = np.minimum(u1.astype(int), 8); f1 = u1 - a1; f1 = f1 * f1 * (3 - 2 * f1); h = H[one]
        P1 = np.stack([(u1 - 4.5) * sp, h0 + (h1 - h0) * (h[a1] * (1 - f1) + h[a1 + 1] * f1), np.interp(u1, j, Z)], -1)
        k1 = np.where(u1 < 3, 1, 1 - .8 * grow(t, ta + .4, 1.4))[:, None]                               # up to the odds axis every line is the same one
        layers.append((P1, None, np.array([1., .97, .9]) * .30 * k1, 7.))
        if head < 9:
            layers.append((P1[-1:], None, np.array([1., .95, .85]), 46.))
    a = grow(t, ts + 1.6, .6)
    if a > 0:                                    # where every line passes: the fixed place and date, and the single population figure
        fx = [0, 1, 2, 3, 9]; P = np.stack([X[fx], h0 + (h1 - h0) * H[0, fx], Z[fx]], -1); layers.append((P, None, np.array([1., 1., 1.]) * a, 24.))
    if mv > 0:                                   # axes with no name yet, on and on
        e = max(0, t - tm); m = np.arange(10, 10 + int(min(420, 6 * math.exp(1.15 * e)))); rise = np.clip(np.log(6 * math.exp(1.15 * e) / np.maximum(1, m - 9)) * 1.4, 0, 1)
        gx = (m - 4.5) * sp; far = np.clip(9 / (gx + 9), .05, 1); s2 = np.linspace(0, 1, 150)
        P = np.stack(np.broadcast_arrays(gx[:, None], h0 + (h1 - h0) * s2[None] * rise[:, None], 0.), -1)
        hue = .5 + .5 * np.cos(.45 * m[:, None] + np.array([0, 2.1, 4.2])); c = (.45 * hue + .55 * np.array([.45, .75, 1.])) * (.80 * far ** 1.1 * np.clip((len(m) - np.arange(len(m))) / (.4 * len(m)), 0, 1) * (1 + 1.6 * np.exp(-((np.log(m - 8) - (1.5 * e) % 7) / .35) ** 2)))[:, None]
        sx = proj32(R, np.stack([gx, np.zeros(len(m)), np.zeros(len(m))], -1))[0] / R.W; c = c * np.clip((.95 - sx) / .07, 0, 1)[:, None]
        layers.append((P.reshape(-1, 3), None, np.repeat(c, 150, 0), np.repeat(np.maximum(1.6, 9 * far), 150)))
    glow(R, layers)
    # words, placed from the camera so that they never jump
    for i in range(10):
        q = org + (tip[i] - org) * 1.0; x, y = sh(q); ca, sa = math.cos(th[i]), math.sin(th[i]); al = grow(t, on[i] + .2, .45) * (1 - grow(t, ts, .5)); ink = tuple(np.clip(AXC[i] * .75 + .25, 0, 1))
        if al > 0:
            R.screen_text(f"{i + 1}D {AX[i][0]}", x + .080 * ca, y - .048 * sa, .034, ink, al, max_width=.3)
        al = grow(t, ts + 1.2, .6); keep = 1 - grow(t, tm - .3, .6)
        if al > 0:
            x, y = sh(B[i]); R.screen_text(f"{i + 1}D", max(x, .068), y - .072, .036, ink, al * (keep if i not in (0, 9) else 1))
            if keep > 0:
                x0, y0 = sh(A[i])
                R.screen_text(AX[i][3], x, y - .030, .026, "white", al * keep); R.screen_text(AX[i][2], x0, y0 + .026, .026, "white", al * keep)
                R.screen_text(AX[i][0], max(x0, .0945), .703, .030, ink, al * keep); R.screen_text(AX[i][1], x0, .745, .026, "grey", al * keep)
    d = int(sum(t >= a for a in on))
    if t < ts + .4:
        tag(R, f"{d}D", 1)
    elif t < tm:
        tag(R, "10D: one line, one future" if t > tl else "10D", 1)
    else:
        z = min(1, max(0, (t - tm - 1.9) / (tb - tm - 1.9))); N = int(10 ** (1 + 8 * z)); N = N if N < 1000 else int(float(f"{N:.1e}"))
        tag(R, "unlimited dimensions" if t < tm + 1.9 else "a billion dimensions" if z >= 1 else f"{N:,}D", 1)
    R.screen_text("lines drawn at random from each forecast's range", .5, .862, .026, "grey", grow(t, ta, .8) * (1 - grow(t, tm - .3, .6)))
    R.fit_box = None


# ------------------------------------------------------------------ timeline
def s_corridor(R, t, dur, p):
    """Milestones on one line of time, lit one by one. {"items":[["2027","warmest year?","94%"],...], "at":[shares]}."""
    I = p["items"]; n = len(I); at = p.get("at") or [.08 + .8 * i / n for i in range(n)]
    R.set_camera(yaw=.10 * math.sin(.22 * t), pitch=.12, dist=6.4)
    w = 7.2; g = min(1, max(0, (t - .2) / (max(at) * dur + .4)))
    R.line((-w / 2, 0, 0), (w / 2, 0, 0), "grey", .02, .5); R.line((-w / 2, 0, 0), (-w / 2 + w * g, 0, 0), "cyan", .045)
    rng = np.random.default_rng(5); u = rng.random((900, 3)); z = np.stack([-w / 2 + ((u[:, 0] + .03 * t) % 1) * w, (u[:, 1] - .5) * .5 * np.sin(6 * u[:, 2] + t), (u[:, 2] - .5) * .9], -1)
    glow(R, [(z[z[:, 0] < -w / 2 + w * g], .025, np.array(CYAN) * .5, None)])
    for i, it in enumerate(I):
        x = -w / 2 + w * (i + .5) / n; a = grow(t, at[i] * dur, .7); s = 1 if i % 2 == 0 else -1; c = (p.get("colors") or ["amber", "violet", "green", "pink", "orange", "cyan"])[i % 6]
        if a <= 0:
            continue
        R.line((x, 0, 0), (x, s * .62 * a, 0), c, .022, a); R.sphere((x, 0, 0), .13 * a, c, glow=True)
        for j, q in enumerate(it):
            R.label((x, s * .92 + (len(it) - 1 - 2 * j) * .17 + (0 if s > 0 else 0), 0), q, "white" if j else c, (.040 if j == 0 else .027), a)
    if p.get("note"): R.screen_text(p["note"], .5, .84, .026, "grey", grow(t, 1))
    R.bound((-w / 2, 0, 0), .1); R.bound((w / 2, 0, 0), .1)


# ------------------------------------------------------------------ sponsor card
def s_sponsor(R, t, dur, p):
    """Sponsor credit: {"name","logo","site"}. Added by make.py from the plan's "sponsor"."""
    R.set_camera(yaw=.12 * t, pitch=.35, dist=6.2)
    k = np.arange(2600); th = k * 2.39996; y = 1 - 2 * (k + .5) / 2600; r = np.sqrt(1 - y * y); S = np.stack([r * np.cos(th), y, r * np.sin(th)], -1) * 2.9
    S *= (1 + .03 * np.sin(4 * S[:, :1] + t)); glow(R, [(S, .018, np.array([.25, .55, 1.]) * .5 * grow(t, 0, 1.2), None)])
    R.screen_text("This video was sponsored by", .5, .34, .046, "white", grow(t, .1, .6))
    R.screen_logo(p.get("logo"), .5, .485, .125, grow(t, .3, .7))
    R.screen_text(p.get("site", ""), .5, .64, .046, "amber", grow(t, .8, .7))


SCENES = {"fan": s_fan, "timestack": s_timestack, "aurora": s_aurora, "beads": s_beads, "crescent": s_crescent, "sun": s_sun, "decades": s_decades,
          "people": s_people, "hyper": s_hyper, "axes": s_axes, "corridor": s_corridor, "sponsor": s_sponsor}
import simpast  # noqa: E402  the past
SCENES.update(simpast.SCENES)
