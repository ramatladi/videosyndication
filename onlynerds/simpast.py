"""The unknown past, simulated: scenes that draw real runs for Only Nerds. Data: simdata/ (small, committed) and the big runs in
$ON_SIMBIG (cosmic web and Moon impact, made by simruns/pm.py and simruns/sph.c)."""
import json, math, os
from functools import lru_cache
from pathlib import Path
import numpy as np
import sims as S
from sims import AMBER, CYAN, PINK, VIOLET, DATA, body, ease, glow, balls, grow, ll, planet, tag, earth_tex, rock_tex

BIG = Path(os.environ.get("ON_SIMBIG", DATA))


# ------------------------------------------------------------------ cosmic web: 2 million particles under gravity
@lru_cache(1)
def _pm():
    X = np.load(BIG / "pm_x.npy", mmap_mode="r"); d = np.load(BIG / "pm_d.npy").astype(np.float32)
    u = np.clip((d + .7) / 2.9, 0, 1)[:, None]
    lo, mid, hi = np.array((.16, .22, .85)), np.array((.75, .30, .85)), np.array((1., .78, .42))
    c = np.where(u < .5, lo + (mid - lo) * u * 2, mid + (hi - mid) * (u - .5) * 2)
    return X, np.load(BIG / "pm_a.npy"), (c * (.45 + 1.1 * u)).astype(np.float32)


def _pm_at(q, sel=slice(None)):
    X, a, c = _pm(); q = min(len(a) - 1.001, max(0, q)); i = int(q); f = np.float32(q - i)
    A = X[i][sel].astype(np.float32) / 65536; B = X[i + 1][sel].astype(np.float32) / 65536; D = B - A; D -= np.round(D)
    return (A + D * f) % 1.0 - .5, float(a[i] * (1 - f) + a[i + 1] * f)


def _sc(q, a):
    return float(np.interp(q, np.arange(len(a)), a))


@lru_cache(1)
def _slab():
    z = _pm()[0][-1][:, 2] / 65536; return np.where(np.abs(z - .5) < .05)[0]


def s_cosmic(R, t, dur, p):
    """The cosmic web growing from tiny ripples: a real gravity run with 2,097,152 particles in a box 100 million parsecs/h wide.
    {"view":"box"|"slice","from":0,"to":1} from/to = share of cosmic growth shown."""
    X, a, c = _pm(); f0, f1 = p.get("from", 0.), p.get("to", 1.); u = ease((t - .8) / (dur * p.get("run", .72))); q = (f0 + (f1 - f0) * u) * (len(a) - 1)
    L = 3.3; g = ease((_sc(q, a) - .05) / .55); c = c * np.float32(g) + np.float32((1 - g) * .42) * np.array((.42, .40, .95), np.float32)   # colour = how crowded each place ends up
    if p.get("view") == "slice":
        i = _slab(); P, sc = _pm_at(q, i); P = P * np.array([L * 1.75, L * 1.75, .3], np.float32); P[:, 1] *= 1; w = np.abs(P[:, 1]) < 1.75; P = P[w]
        R.set_camera(yaw=0, pitch=0, dist=5.6 - .5 * ease(t / dur)); glow(R, [(P, None, c[i][w] * .60, 3.4)])
        R.bound((-L * .87, 0, 0), .05); R.bound((L * .87, 0, 0), .05); R.bound((0, 1.75, 0), .02); R.bound((0, -1.75, 0), .02)
    else:
        P, sc = _pm_at(q); P = P[:, [0, 2, 1]] * np.float32(L); R.set_camera(yaw=.45 + .11 * t, pitch=.30, dist=6.9 - .8 * ease(t / dur))
        glow(R, [(P, None, c * .115, 2.6)]); b = L / 2
        V = [(x, y, z) for x in (-b, b) for y in (-b, b) for z in (-b, b)]
        for i in range(8):
            for j in range(i + 1, 8):
                if sum(m != n for m, n in zip(V[i], V[j])) == 1:
                    R.line(V[i], V[j], "blue", .010, .30)
    age = _age(sc)
    txt = f"{age * 1000:.0f} million years after the Big Bang" if age < 1 else f"{age:.1f} billion years after the Big Bang"
    if sc > .996: txt = "today"
    R.screen_text(txt, .5, .835, .044, "amber", grow(t, .3), weight="Bold"); R.fit_box = (.05, .10, .95, .79)


def _age(a, Om=.31, OL=.69, h=.68):
    return 2 / (3 * math.sqrt(OL)) * math.asinh(math.sqrt(OL / Om) * a ** 1.5) * 9.778 / h


# ------------------------------------------------------------------ the lost planet
@lru_cache(1)
def _gp():
    A = np.load(DATA / "giants_path.npy"); return A[:, 0], A[:, 1:].reshape(-1, 5, 3)


GK = 2.8 / 17                        # scene units per Earth-Sun distance in the close view
GCAM = dict(pitch=.50, dist=12., fov=27.15, target=(0, -.18, 0))   # seen from behind, so the planet comes in and leaves across the empty upper half


def _gyaw(t):
    return math.pi + .20 + .010 * t


def _gxyz(Q):
    return np.stack([Q[..., 0], Q[..., 2], -Q[..., 1]], -1)


def _gpos(y):
    """Positions at any year: a smooth curve through the run's own samples (every 0.56 years)."""
    T, X = _gp(); y = np.atleast_1d(np.clip(y, T[1], T[-3])); i = np.searchsorted(T, y, side="right") - 1; f = ((y - T[i]) / (T[i + 1] - T[i]))[:, None, None]
    A, B, C, D = X[i - 1], X[i], X[i + 1], X[i + 2]
    return _gxyz(B + .5 * f * (C - A + f * (2 * A - 5 * B + 4 * C - D + f * (3 * (B - C) + D - A))))


@lru_cache(4)
def _gplan(key, dur):
    """The clock (seconds -> simulated year, only the playback speed) and the zoom that keeps the fifth planet in the frame."""
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import gaussian_filter1d, minimum_filter1d
    clock, wide_at = key; a = np.array(clock); t = np.arange(0, dur + 2, 1 / 30); y = PchipInterpolator(a[:, 0] * dur, a[:, 1])(np.minimum(t, dur))
    q = _gpos(y)[:, 4]; v = _gpos(y + 1)[:, 4] - q; u = v / np.linalg.norm(v, axis=1)[:, None]; out = ease_arr((t - .90 * dur) / (.04 * dur))[:, None]
    lo, hi = np.full(len(t), .005), np.full(len(t), GK)
    cam = [_cam(x) for x in t]
    for _ in range(18):
        m = (lo + hi) / 2; P = q * m[:, None] + u * out * .95; ok = np.array([_inbox(c, x) for c, x in zip(cam, P)]); lo, hi = np.where(ok, m, lo), np.where(ok, hi, m)
    g = ease_arr((t - (wide_at * dur - 1.2)) / 1.2); L = np.log(GK) * (1 - g) + np.log(lo) * g
    L = gaussian_filter1d(minimum_filter1d(L, 19), 9, mode="nearest")
    return t, y, np.exp(L)


def ease_arr(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def _cam(t):
    p, d, yw = GCAM["pitch"], GCAM["dist"], _gyaw(t); pos = np.array(GCAM["target"]) + d * np.array([math.cos(p) * math.sin(yw), math.sin(p), math.cos(p) * math.cos(yw)])
    f = (np.array(GCAM["target"]) - pos) / d; r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); return pos, np.stack([r, np.cross(r, f), f])


def _inbox(c, P):
    v = c[1] @ (P - c[0]); k = .5 / math.tan(math.radians(GCAM["fov"]) / 2); return v[2] > 1 and abs(k * v[0] / v[2]) * 9 / 16 < .375 and -.27 < k * v[1] / v[2] < .33


def s_giants(R, t, dur, p):
    """A real run with five giant planets: one ice giant swings past Jupiter and is thrown out for good.
    {"clock":[[share of the scene, simulated year],...], "wide": share when the camera pulls back to show all five}: playback speed and camera only."""
    clock = tuple(map(tuple, p.get("clock") or [[0, p["from"]], [1, p["to"]]])); w0 = p.get("wide", .48); tt, yy, kk = _gplan((clock, w0), dur)
    y = float(np.interp(t, tt, yy)); k = float(np.interp(t, tt, kk)); Z = (k / GK) ** .35; T, X = _gp(); R.set_camera(yaw=_gyaw(t), **GCAM); rt, up = R.R[0], R.R[1]
    cols = [(1., .70, .40), (.98, .86, .50), (.45, .85, .95), (.42, .56, 1.), (1., .30, .38)]
    span = [14.5, 34, 90, 62, 10 ** 6]; layers = []; px = np.empty((0, 3))
    for j in range(5):
        y_a = max(T[1], y - span[j], 612100 if j == 4 else 0); n = 900 if j < 4 else 2600; ys = np.linspace(y_a, y, n) if j < 4 else y - (y - y_a) * np.linspace(1, 0, n) ** 1.5
        Q = _gpos(ys)[:, j] * k; P, step = _even(R, Q, .7 if j < 4 else .55); fade = (np.linspace(.04, 1, len(P)) if j < 4 else np.linspace(.35, 1, len(P)))[:, None] ** (1.5 if j < 4 else 1)
        layers.append((P, None, np.array(cols[j]) * fade * (.34 if j < 4 else .62), 5.5 if j < 4 else 8.5))
    layers.append((np.zeros((1, 3)), .95 * Z, np.array([[1., .75, .35]]) * .5, None)); glow(R, layers)
    R.sphere((0, 0, 0), .16 * Z, (1., .85, .45), glow=True)
    rad = [.24, .20, .145, .145, .18]; q = _gpos(y)[0] * k
    for j in range(5):
        if j < 4 or _inframe(R, q[4]): R.sphere(q[j], rad[j] * (Z if j < 4 else 1), cols[j], glow=j == 4)
    hide = 1 - ease((t / dur - w0 + .078) / .025)
    for j, (nm, at, off) in enumerate(GLAB):
        a = min(ease((t / dur - at) / .03), hide)
        if a > 0: _lead(R, q[j], q[j] + rt * off[0] + up * off[1], rad[j], nm, cols[j], a)
    a5 = ease((t / dur - w0 + .028) / .03); out = ease((t / dur - .905) / .025); near = ease((abs(y - 612346.9) - 3.6) / 2)          # no label during the encounter
    if a5 > 0 and _inframe(R, q[4]):
        a5 *= near
        if a5 > .02:
            if t / dur < .72: _lead(R, q[4], q[4] - up * .62, rad[4], "the fifth planet", cols[4], a5)
            else: _lead(R, q[4], q[4] - up * .62, rad[4], "the lost planet", cols[4], a5)
    if out > 0:
        d = _gpos(y + 1)[0, 4] * k - q[4]; d = d / np.linalg.norm(d); R.arrow(q[4] + d * .32, q[4] + d * (.35 + .75 * out), "white", .05, out, head=.26); R.label(q[4] + up * .62 - rt * .55, "ejected", "white", .034, out)
    r5 = float(np.linalg.norm(q[4])) / k
    R.screen_text(f"lost planet: {r5:.0f} times Earth's distance from the Sun", .5, .835, .038, "white", grow(t, 1.3)); R.fit_box = (.03, .08, .97, .80)


GLAB = (("Jupiter", .05, (-.80, 1.39)), ("Saturn", .06, (-.87, -.50)), ("ice giant", .23, (.65, -.38)), ("ice giant", .245, (-.65, -.37)))   # offsets chosen so labels keep clear of the planets


def _lead(R, q, p, r, text, c, a):
    d = p - q; d = d / np.linalg.norm(d); R.line(q + d * r * 1.15, p, c, .016, .8 * a); R.label(p, text, c, .027, a)


def _inframe(R, q):
    v = R.R @ (np.asarray(q, float) - R.cam_pos)
    return v[2] > 1 and abs(R.f * v[0] / v[2]) < R.W * .46 and abs(R.f * v[1] / v[2]) < R.H * .42


def _even(R, Q, gap):
    """Points along a path at even steps on the screen (gap in share of the dot radius at 4K), so its trail has the same brightness everywhere."""
    x, yv, z = S.proj32(R, Q); u = R.unit / 2160; ds = np.hypot(np.diff(x), np.diff(yv)) / u; ds = np.minimum(ds, 400); s_ = np.concatenate([[0], np.cumsum(ds)]); n = int(min(9000, max(2, s_[-1] / (5.5 * gap))))
    e = np.linspace(0, s_[-1], n); return np.stack([np.interp(e, s_, Q[:, i]) for i in range(3)], -1), n


@lru_cache(1)
def _out():
    return [json.loads(l) for l in open(DATA / "giants_runs.jsonl")]


def s_shadow(R, t, dur, p):
    """Every simulated solar system as one dot: a 3D shadow (Jupiter's distance, Saturn's distance, Saturn's stretch) of the 36-number space.
    Colour = planets lost."""
    Q = [(dict((f[0], f[1:]) for f in r["final"]), len(r["lost"])) for r in _out()]; N = len(Q)
    XYZ = lambda aj, a_s, e: (min(1.9, max(-1.9, (aj - 5.7) / 1.6 * 1.9)), e * 3.4 - 1.4, 1.6 - math.log(max(a_s, 3.) / 3.) / math.log(13) * 3.3); P, L = [], []
    for d, n in Q:
        if 1 in d and 2 in d and 0 < d[2][0] < 39:
            P.append(XYZ(d[1][0], d[2][0], d[2][1])); L.append(n)
    P, L = np.array(P), np.array(L)
    R.set_camera(yaw=-.42 + .22 * math.sin(.16 * t), pitch=.24, dist=6.7)
    x0, x1, y0, y1, z0, z1 = -2.0, 2.0, -1.5, 1.5, 1.7, -1.8
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for i in range(8):
        for j in range(i + 1, 8):
            if sum(m != n for m, n in zip(V[i], V[j])) == 1: R.line(V[i], V[j], "blue", .012, .40)
    R.arrow((x0, y0, z0), (x1, y0, z0), "white", .028); R.arrow((x0, y0, z0), (x0, y1, z0), "white", .028); R.arrow((x1, y0, z0), (x1, y0, z1), "white", .028)
    R.label((0, y0 - .30, z0), "Jupiter's distance", "white", .026); R.label((x0, y1 + .26, z0), "how oval Saturn's orbit is", "white", .026); R.label((x1 + 1.15, y0 - .30, .9), "Saturn's distance", "white", .026)
    k = int(ease((t - .4) / (dur * .5)) * len(P)); cm = np.array([(.2, .8, .4), (.98, .75, .14), (.98, .45, .09), (.95, .2, .35), (.7, .3, .95), (.7, .3, .95)])
    us = np.array(XYZ(5.20, 9.55, .054)); a = grow(t, dur * p.get('ours_at', .62), .6)
    if k: balls(R, P[:k], .078, cm[L[:k]] * (1 - .52 * a), .45)
    if a > 0:
        q = us + R.R[0] * 1.30 + R.R[1] * 1.95; d = (q - us) / np.linalg.norm(q - us)
        R.sphere(us, .20 * a, "cyan", glow=True); R.line(us + d * .24, q, "cyan", .022, a); R.label(q, "the real solar system", "cyan", .032, a)
    R.screen_text("one dot = one simulated solar system", .5, .805, .036, "amber", grow(t, .3)); R.screen_text("planets flung far out: 1 yellow, 2 orange, 3 red (6 not shown: Saturn lost or too far out)", .5, .86, .026, "grey", grow(t, .8), max_width=.88); R.fit_box = (.05, .10, .95, .765)


# ------------------------------------------------------------------ the Moon-making impact
@lru_cache(1)
def _sph():
    f = open(BIG / "sph.bin", "rb"); n = int(np.fromfile(f, np.int32, 1)[0]); mat = np.fromfile(f, np.int32, n); src = np.fromfile(f, np.int32, n)
    D = np.fromfile(f, np.float32); w = 1 + 4 * n; D = D[:len(D) // w * w].reshape(-1, w); return n, mat, src, D[:, 0], D[:, 1:].reshape(-1, 4, n)


def s_impact(R, t, dur, p):
    """The Moon-forming impact, simulated (smoothed particles + gravity): proto-Earth hit at 45 degrees by a Mars-sized body.
    {"hours":[[share,hour],...]} maps the scene onto simulated hours; the camera pulls back as debris spreads."""
    n, mat, src, T, D = _sph(); H = p.get("hours", [[0, 0], [.35, 1.2], [1, 24]]); h = float(np.interp(t / dur, [a for a, _ in H], [b for _, b in H]))
    q = np.clip(np.interp(h * 3.6, T, np.arange(len(T))), 0, len(T) - 1.001); i = int(q); f = np.float32(q - i)
    X = D[i][:3] * (1 - f) + D[i + 1][:3] * f; u = D[i][3] * (1 - f) + D[i + 1][3] * f
    t0 = p.get("center", 1.2); k = ease((h - t0) / 1.5); big = src == 0; c0 = np.median(X[:, big], 1) * (.35 + .65 * k); X = (X - c0[:, None]).T
    P = np.stack([X[:, 0], X[:, 2], -X[:, 1]], -1)
    z = float(np.interp(h, [0, .6, 1.2, 3, 6, 12], [31, 19, 20, 24, 28, 30])); sc = 2.3 / z; P *= sc
    R.set_camera(yaw=1.75 + .03 * t, pitch=.95, dist=6.6)
    P = P - R.R[1] * .38 * k; hub = -R.R[1] * .38 * k
    base = np.where(mat[:, None] == 1, (.78, .80, .86), np.where(src[:, None] == 1, (1., .52, .16), (.20, .50, .80)))
    e = np.clip((u - 2.2) / 14, 0, 1)[:, None]; c = base * (1 - .75 * e) + np.array((1., .80, .45)) * .75 * e
    far = np.linalg.norm(P, axis=1) < 6
    rw = 1.02 / n / (3300 / 5.972e6); rad = (rw ** (1 / 3)) * .62 * sc
    r = np.where(np.linalg.norm(X, axis=1) > 9, max(rad, .020), rad)
    glow(R, [(hub[None], 6.5 * sc * 2.2, np.array([[1., .40, .10]]) * .30 * ease((h - .55) / .6), None)])
    ys = S.proj32(R, P)[1] / R.H; r = r * np.clip((ys - .085) / .04, 0, 1) * np.clip((.775 - ys) / .03, 0, 1); far &= r > 0      # far debris melts away before the logo and the words
    balls(R, P[far], r[far], c[far], .30)
    q = h - p.get("zero", .42); R.screen_text("two worlds on a collision course" if q < 0 else "impact" if q < 1 / 12 else f"{int(q * 12) * 5} minutes after the hit" if q < 1 else "1 hour after the hit" if q < 1.5 else f"{q:.0f} hours after the hit", .5, .812, .044, "amber", grow(t, .3), weight="Bold")
    R.screen_text("simplified run: it shows the debris, not the finished Moon", .5, .860, .027, "grey", ease((h - 2) / 1.5))
    if h < .47:
        a = 1 - ease((h - .43) / .04); m1, m2 = P[big].mean(0), P[~big].mean(0)
        R.label(m1 - R.R[0] * 1.55, "young Earth", (.45, .72, 1.), .030, a); R.label(m2 + R.R[0] * .95, "Theia", (1., .62, .3), .030, a)
    for v, q in ((R.R[0], 3.1), (R.R[0], -3.1), (R.R[1], 1.72), (R.R[1], -1.72)):
        R.bound(v * q, .03)
    R.fit_box = (.05, .10, .95, .77)


# ------------------------------------------------------------------ the short day
def s_shortday(R, t, dur, p):
    """Two Earths spinning at their true relative speed, each with its Moon at its true relative distance:
    1.4 billion years ago (18.7-hour day, Moon at 340,900 km) and today (24 h, 384,400 km). Sizes of the Moons' orbits are not to Earth's scale."""
    R.set_camera(yaw=0, pitch=0, dist=14, fov=20.14); w = 2 * math.pi / 5.0
    for j, (x, per, dist, tex, name, c) in enumerate(((-1.95, 18.68, 340.9, rock_tex("early"), "1.4 billion years ago", "amber"), (1.95, 23.93, 384.4, earth_tex("day"), "today", "cyan"))):
        a = grow(t, .2 + j * .5); y = .28
        ang = w * t * 23.93 / per; ro = 1.62 * dist / 384.4; th = .35 + .10 * t / (dist / 384.4) ** 1.5; m = np.array([x + ro * math.cos(th), y + ro * .34 * math.sin(th), 0])
        moon = lambda: planet(R, m, .15, rock_tex("moon"), light=(-.5, .4, .75), amb=.2, rimk=0, alpha=a)
        if math.sin(th) > 0: moon()
        planet(R, (x, y, 0), .78, tex, yaw=ang, tilt=.32, light=(-.5, .4, .75), amb=.25, rimk=.6, alpha=a)
        ro = 1.62 * dist / 384.4; q = np.linspace(0, 2 * np.pi, 900); O = np.stack([x + ro * np.cos(q), y + ro * .34 * np.sin(q), 0 * q - .0], -1)
        hid = (np.abs(O[:, 0] - x) < .80) & (np.sin(q) > 0)
        glow(R, [(O[~hid], None, np.array((.6, .7, .9)) * .5, 6.)])
        if math.sin(th) <= 0: moon()
        h = 18.7 if j == 0 else 24; R.screen_text(f"{h:g}-hour day" if j else "18.7-hour day", .5 + x / 9.9 * 1.12, .73, .060, c, a, weight="Bold")
        R.screen_text(name, .5 + x / 9.9 * 1.12, .805, .036, "white", a)
        b = ease((t / dur - p.get("days_at", .81)) / .03)          # the notes give way to the days per year when that line is spoken
        R.screen_text("(Moon distances not to scale)" if j else "(land shapes unknown)", .5 + x / 9.9 * 1.12, .855, .026, "grey", a * max(0, 1 - 2 * b))
        R.screen_text("365 days a year" if j else "about 470 days a year", .5 + x / 9.9 * 1.12, .852, .036, c, max(0, 2 * b - 1), weight="Bold")
        spins = int(ang / (2 * math.pi)); R.screen_text(f"turns: {spins}", .5 + x / 9.9 * 1.12, .16, .034, "grey", a)
    R.bound((-3.6, 0, 0), .1); R.bound((3.6, 0, 0), .1); R.fit_box = (.05, .20, .95, .68)


# ------------------------------------------------------------------ chaos: the wall at 60 million years
def s_ghosts(R, t, dur, p):
    """1,000 rewound Earths whose starting points differ by one metre; the error grows tenfold every 10 million years (Laskar et al.)."""
    R.set_camera(yaw=.3 + .03 * t, pitch=.60, dist=6.8); C = p.get("clock", [[.12, 0], [.86, 115]]); My = float(np.interp(t / dur, [q[0] for q in C], [q[1] for q in C])); rr = 2.15
    rng = np.random.default_rng(9); e = 10 ** (My / 10); sig = e / 1.496e11; th0 = .9 - .55 * t; n = 1000; g = rng.normal(size=n)
    th = th0 + g * sig; ec = 1 + .0; P = np.stack([rr * np.cos(th), 0 * th, rr * np.sin(th)], -1); P[:, 1] += rng.normal(size=n) * .012; P *= (1 + rng.normal(size=(n, 1)) * .008)
    q = np.linspace(0, 2 * np.pi, 900); O = np.stack([rr * np.cos(q), 0 * q, rr * np.sin(q)], -1)
    glow(R, [(O, None, np.array((.4, .55, .9)) * .22, 4.), (np.zeros((1, 3)), 1.5, np.array([[1., .7, .3]]) * .6, None), (P, .085, np.array((.25, .75, 1.)) * min(1., .03 + 1.0 * min(1, sig * 3)) , None)])
    R.sphere((0, 0, 0), .20, (1., .85, .45), glow=True)
    b = grow(My, 60, 22)               # beyond 60 million years even the shape (0 to 6% stretch) is unknown: many possible ellipses
    if b:
        h = np.random.default_rng(4); L = []
        for _ in range(36):
            ee, w = .06 * h.random() ** .5, h.random() * 6.2832; rr2 = rr * (1 - ee ** 2) / (1 + ee * np.cos(q - w)); L.append(np.stack([rr2 * np.cos(q), 0 * q, rr2 * np.sin(q)], -1))
        glow(R, [(np.concatenate(L), None, np.array((.35, .75, 1.)) * .16 * b, 4.5)])
    if sig < .25 and b < 1:
        R.sphere((rr * math.cos(th0), 0, rr * math.sin(th0)), .10, "cyan", (1 - sig * 4) * (1 - b), glow=True)
    km = e / 1000; z = lambda v: float(f"{v:.1g}"); s = f"{z(e):.0f} m" if e < 950 else f"{z(km):,.0f} km" if km < 9.5e5 else f"{z(km / 1e6):,.0f} million km"
    dm = 1 - .65 * grow(t, dur * p.get("dino_at", .80), .8); R.screen_text(f"{My:.0f}", .155, .28, .11, "amber", dm, weight="Bold"); R.screen_text("million years back", .155, .37, .028, "white", dm)
    R.screen_text(s, .840, .28, .043, "cyan", dm, weight="Bold", max_width=.28); R.screen_text("size of the error", .840, .37, .028, "white", dm)
    if b: R.screen_text("orbit spread exaggerated", .840, .43, .027, (.70, .75, .84), b)
    # a time line, 0 to 115 million years back, with the wall at 60 and the last giant dinosaurs at 66
    X = lambda m: .10 + .80 * m / 115; a = grow(My, 60, 4); g = grow(t, .3); di = grow(t, dur * p.get("dino_at", .80), .8); yl = .752; pu = di * (1 + .25 * math.sin(5 * t))
    _bar(R, X(0), yl - .0025, X(115), yl + .0025, (.55, .60, .70), .55 * g); _bar(R, X(0), yl - .005, X(My), yl + .005, AMBER, .95 * g)
    if a: _bar(R, X(60), yl - .004, X(115), yl + .004, (.98, .35, .15), .75 * a)
    _bar(R, X(60) - .0022, yl - .038, X(60) + .0022, yl + .030, (.98, .35, .15), g); _dot(R, X(My), yl, .013, AMBER, g)
    if di: _dot(R, X(66), yl, .030 * pu, (.35, .95, .50), .30 * di)
    _dot(R, X(66), yl, .010 + .006 * di, (.35, .95, .50) if di else (.40, .60, .48), g)
    R.screen_text("today", X(0) + .012, yl + .05, .028, "white", g); R.screen_text("the wall: 60", X(60) - .062, yl + .05, .030, "orange", g); R.screen_text("115", X(115) - .012, yl + .05, .028, "white", g)
    R.screen_text("66: last giant dinosaurs", X(66) + .128, yl - .05, .034, (.45, .98, .58), di, weight="Bold")
    if a: R.screen_text("beyond 60: Earth's exact orbit can't be computed", .5, .862, .036, "orange", a, weight="Bold")
    R.bound((0, 0, 0), 2.2); R.fit_box = (.22, .10, .78, .672)


def _bar(R, x0, y0, x1, y1, c, a):
    """A flat bar on the picture (shares of width and height), under the labels."""
    if a <= 0 or x1 <= x0: return
    def paint(px, W=R.W, H=R.H):
        u, v, w_, z = round(x0 * W), round(y0 * H), max(round(x0 * W) + 1, round(x1 * W)), max(round(y0 * H) + 1, round(y1 * H)); A = px[v:z, u * 4:w_ * 4].reshape(z - v, w_ - u, 4)
        A[..., :3] = (A[..., :3] * (1 - a) + np.array(c[::-1]) * 255 * a).astype(np.uint8); px[v:z, u * 4:w_ * 4] = A.reshape(z - v, -1)
    R.raster.append(paint)


def _dot(R, x, y, r, c, a):
    """A round marker; r is a share of the height."""
    if a <= 0 or r <= 0: return
    def paint(px, W=R.W, H=R.H):
        q = r * H; cx, cy = x * W, y * H; u, v, n = int(cx - q) - 1, int(cy - q) - 1, int(2 * q) + 4; yy, xx = np.mgrid[v:v + n, u:u + n]
        m = np.clip(q - np.hypot(xx + .5 - cx, yy + .5 - cy) + .5, 0, 1)[..., None] * a; A = px[v:v + n, u * 4:(u + n) * 4].reshape(n, n, 4)
        A[..., :3] = (A[..., :3] * (1 - m) + np.array(c[::-1]) * 255 * m).astype(np.uint8); px[v:v + n, u * 4:(u + n) * 4] = A.reshape(n, -1)
    R.raster.append(paint)


# ------------------------------------------------------------------ the narrow gate
def _pop(k):  # thousand years ago -> breeding individuals (Hu et al. 2023, simplified)
    return float(np.interp(k, [600, 800, 813, 930, 945, 1300], [27280, 27280, 1280, 1280, 98130, 98130]))


@lru_cache(1)
def _hg():
    r = np.random.default_rng(3); n = 26000; return r.random((n, 4))


def s_hourglass(R, t, dur, p):
    """Our ancestors' breeding population as a tube whose cross-section is to scale: about 98,000 down to 1,280 (930,000 to 813,000 years ago) and back up.
    The result is contested."""
    R.set_camera(yaw=.25 + .12 * t, pitch=.10, dist=6.8); U = _hg(); g = min(1, max(0, (t - .3) / (dur * .55)))
    age = 1150 - 500 * U[:, 0] - ((14 * t) % 500) ; age = 650 + (age - 650) % 500; N = np.interp(age, [650, 800, 813, 930, 945, 1150], [27280, 27280, 1280, 1280, 98130, 98130])
    keep = U[:, 3] < np.maximum(N / 98130, .11); rad = 1.45 * np.sqrt(N / 98130) * np.sqrt(U[:, 1]); y = lambda a: (900 - a) / 250 * 1.75   # up = forward in time
    ph = 2 * np.pi * U[:, 2] + .15 * t; P = np.stack([rad * np.cos(ph), y(age), rad * np.sin(ph)], -1); w = keep & (age > 1150 - 500 * g)
    f = np.clip((N - 1280) / 9e4, 0, 1)[:, None]; c = np.array((1., .35, .20)) * (1 - f) + np.array((.95, .70, .35)) * f
    glow(R, [(P[w], .026, c[w] * .62, None)])
    sh = lambda a: 1.45 * math.sqrt(_pop(a) / 98130)
    q = np.linspace(0, 2 * np.pi, 80)
    for a, s, cc in ((1130, "about 98,000 breeding adults", "amber"), (872, "about 1,280", "red"), (665, "about 27,000", "amber")):
        k = grow(g * 500, min(1150 - a, 470), 25)
        if k:
            r = sh(a) + .04; R.polyline(np.stack([r * np.cos(q), np.full(80, y(a)), r * np.sin(q)], -1), cc, .014, .7 * k, closed=True); R.label((0, y(a), 0) + np.array([math.cos(R_yaw(R)), 0, -math.sin(R_yaw(R))]) * (3.95 if a > 1000 else 2.6), s, cc, .028, k)
    for a in (1150, 930, 813, 650):
        R.label((0, y(a), 0) - np.array([math.cos(R_yaw(R)), 0, -math.sin(R_yaw(R))]) * 2.95, f"{a / 1000:.2f} million years ago" if a > 999 else f"{a},000 years ago", "grey", .024, grow(g * 500, min(1150 - a, 470), 25) if a != 1150 else grow(t, .2))
    if p.get("contested_at") is not None:
        a = grow(t, dur * p["contested_at"]); R.screen_text("contested: other DNA methods don't see it", .5, .815, .038, "orange", a, weight="Bold")
    R.screen_text("cross-section area to scale", .5, .866, .027, "white", .8 * grow(t, 1.5))
    R.bound((0, 1.75, 0), .05); R.bound((0, -1.75, 0), .05); R.fit_box = (.05, .10, .95, .755)


def R_yaw(R):
    d = R.R[2]; return math.atan2(-d[0], -d[2])


# ------------------------------------------------------------------ space plus time
def s_worldline(R, t, dur, p):
    """Space drawn flat, time drawn upward: Earth's yearly circle becomes a spiral, the Moon a tighter spiral around it (loops widened to be seen)."""
    k = grow(t, dur * .36, dur * .28); R.set_camera(yaw=.4 + .10 * t, pitch=1.25 - .95 * k, dist=7.0); r = 1.45; T = .16 * (t + 7)   # years
    H = 1.02 * k; n = 5000; s = np.linspace(T - 2.45, T, n); y = (s - T) * H + 1.55 * k
    E = np.stack([r * np.cos(2 * np.pi * s), y, -r * np.sin(2 * np.pi * s)], -1); m = 2 * np.pi * s * 13.37; M = E + np.stack([.17 * np.cos(m), 0 * m, -.17 * np.sin(m)], -1)
    fd = np.clip((y + 1.75) / .5, .08, 1)[:, None] if k > .5 else 1
    glow(R, [(E, None, np.array(CYAN) * .5 * fd, 6.5), (M, None, np.array((.9, .88, .75)) * .30 * fd, 4.2), (np.array([[0, 1.55 * k, 0]]), 1.1, np.array([[1., .7, .3]]) * .5, None)])
    if k > .05: R.line((0, 1.55 * k, 0), (0, 1.55 * k - 2.55 * k, 0), "amber", .035, .6 * k)
    R.sphere((0, 1.55 * k, 0), .17, (1., .85, .45), glow=True); R.sphere(E[-1], .10, "cyan", glow=True); R.sphere(M[-1], .04, "white")
    if k > .6:
        a = grow(k, .6, .4); q = R.R[0] * 2.35; R.arrow(q + (0, -1.6, 0), q + (0, 1.35, 0), "amber", .03, a); R.label(q + (0, 1.65, 0), "time", "amber", .030, a)
    R.bound((0, 1.6, 0), .2); R.bound((0, -1.7, 0), .1); R.bound(R.R[0] * -2.0, .1); R.bound(R.R[0] * 2.5, .1)
    R.screen_text("Moon's loops enlarged", .5, .864, .026, "grey", grow(t, 1))
    tag(R, "space only: a circle" if k < .3 else "space + time: a spiral")


SCENES = {"cosmic": s_cosmic, "giants": s_giants, "shadow": s_shadow, "impact": s_impact, "shortday": s_shortday, "ghosts": s_ghosts, "hourglass": s_hourglass, "worldline": s_worldline}
