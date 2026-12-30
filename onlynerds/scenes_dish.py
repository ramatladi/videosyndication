"""Only Nerds scenes for the dish explainer (30 Dec 2026). Drawn with nerd3d's renderer; registered at the end of nerd3d.py.

One schematic Cassegrain beam-waveguide antenna is the backbone of every scene: a paraboloid main reflector (30 m dish), a convex
sub-reflector on four struts, and four beam-waveguide mirrors drawn as a GENERIC chain down into the pedestal (the source gives no
geometry for them, so every scene that shows them says "schematic"). World units: main-reflector rim radius 1.6, focal length 0.8.
Every "at" list holds shares of the scene's whole duration (PAD before the line included), measured from the narration audio.
"""
import math
import numpy as np
import nerd3d as N

SCENES = {}
ease, grow = N.ease, N.grow

F = 1.1          # main-reflector focal length (prime focus at y = F; f/D about 0.34)
RM = 1.6         # rim radius
SUBY, SUBR = 0.95, 0.27
PIV = np.array([0.0, -0.18, 0.0])   # elevation pivot (dish tilts about the z axis through here)
BWG = [np.array(v, float) for v in ((0, -0.55, 0), (0.85, -0.55, 0), (0.85, -1.25, 0), (-0.25, -1.25, 0))]
BWN = [N.norm(np.array(v, float)) for v in ((1, 1, 0), (-1, -1, 0), (-1, 1, 0), (1, -1, 0))]
FEED = np.array([-0.25, -1.68, 0.0])
STEEL = (0.42, 0.5, 0.62)
ZOOM = 1.2
BOX = (0.05, 0.215, 0.95, 0.865)   # clear of the pill at the top (0.16) and the note at the bottom (0.9)
SURF = ["main reflector", "sub-reflector", "mirror 3", "mirror 4", "mirror 5", "mirror 6"]


def zpar(r):
    return r * r / (4 * F)


def zsub(r):
    return SUBY + 0.5 * r * r


def _at(p, i, d):
    a = p.get("at") or []
    return float(a[i]) if i < len(a) else d


def _tilt(P, ang):
    """Rotate points of the moving part of the dish about the elevation axis (z through PIV)."""
    if not ang:
        return np.asarray(P, float)
    c, s = math.cos(ang), math.sin(ang)
    M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return (np.asarray(P, float) - PIV) @ M.T + PIV


def _c(x):
    return N.col(x) if isinstance(x, str) else tuple(x)


def _mix(a, b, u):
    a, b = _c(a), _c(b)
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def _tag(R, anchor, pos, text, color="white", a=1.0, size=0.03):
    """Label beside a thing with a thin leader line from the thing to the label."""
    if a <= 0.01:
        return
    anchor, pos = np.asarray(anchor, float), np.asarray(pos, float)
    if not getattr(R, "plain", False):
        R.line(anchor, anchor + (pos - anchor) * 0.8, color, 0.007, 0.75 * a)
        R.sphere(anchor, 0.03, color, a)
    R.label(pos, text, color, size, a)


def _disc(c, n, r, k=20):
    u = N.norm(np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)))
    v = np.cross(n, u)
    return [c + r * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]


def _bump(r, ph):
    """Smooth made-up residual pattern (illustration only): a few low-order ripples, zero at the centre."""
    return (r / RM) * (0.55 * np.sin(3 * ph + 1.3 * r) + 0.35 * np.cos(5 * ph - 2.2 * r) + 0.3 * np.sin(2.4 * r * r - ph))


def _main_pts(r, ph, bumps=0.0):
    y = zpar(r) + bumps * 0.09 * _bump(r, ph)
    return np.stack([r * np.cos(ph), y, r * np.sin(ph)], -1)


def _rig(R, cols=None, alph=None, tilt=0.0, bumps=0.0, ped=1.0, rings=7, spokes=28, hide=()):
    """Draw the antenna. cols/alph: per surface (main, sub, m3..m6) colour and opacity; tilt: elevation change in radians."""
    cols = list(cols or [STEEL] * 6)
    alph = list(alph or [0.9] * 6)
    # main reflector mesh
    rr = np.linspace(0.16, RM, rings + 1)
    pp = np.linspace(0, 2 * math.pi, spokes + 1)
    if 0 not in hide and alph[0] > 0.01:
        for i in range(rings):
            for j in range(spokes):
                q = np.array([_main_pts(rr[i], pp[j], bumps), _main_pts(rr[i + 1], pp[j], bumps),
                              _main_pts(rr[i + 1], pp[j + 1], bumps), _main_pts(rr[i], pp[j + 1], bumps)])
                c = cols[0]
                if bumps:
                    b = float(_bump((rr[i] + rr[i + 1]) / 2, (pp[j] + pp[j + 1]) / 2))
                    c = _mix(STEEL, "amber" if b > 0 else "cyan", min(1, abs(b) * 1.6) * min(1, bumps))
                R.poly(_tilt(q, tilt), c, alph[0], edge="white" if j % 2 == 0 else None)
        rim = _tilt(_main_pts(np.full(48, RM), np.linspace(0, 2 * math.pi, 48)), tilt)
        R.polyline(rim, _c(cols[0]), 0.016, min(1, alph[0] + 0.1), closed=True)
        # back structure and the yoke down to the pedestal
        for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            R.line(_tilt([[0, -0.22, 0]], tilt)[0], _tilt(_main_pts(np.array(RM * 0.98), np.array(a)), tilt), "grey", 0.01, 0.45)
    # sub-reflector and its four struts
    if 1 not in hide and alph[1] > 0.01:
        sr = np.linspace(0, SUBR, 4)
        sp = np.linspace(0, 2 * math.pi, 17)
        for i in range(3):
            for j in range(16):
                q = [(sr[a_] * math.cos(sp[b_]), zsub(sr[a_]), sr[a_] * math.sin(sp[b_])) for a_, b_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                R.poly(_tilt(q, tilt), cols[1], alph[1])
        for a in (0.785, 2.356, 3.927, 5.498):
            R.line(_tilt([[RM * 0.97 * math.cos(a), zpar(RM * 0.97), RM * 0.97 * math.sin(a)]], tilt)[0],
                   _tilt([[SUBR * math.cos(a), zsub(SUBR) + 0.02, SUBR * math.sin(a)]], tilt)[0], "grey", 0.016, 0.85)
    # pedestal (fixed) with the room at its foot
    if ped > 0.01:
        x0, x1, y0, y1, z0, z1 = -0.72, 1.18, -2.0, -0.28, -0.5, 0.5
        Cn = [np.array((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        for i in range(8):
            for j in range(i + 1, 8):
                if sum(abs(Cn[i] - Cn[j]) > 1e-6) == 1:
                    R.line(Cn[i], Cn[j], "grey", 0.012, 0.55 * ped)
        R.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0.12, 0.16, 0.24), 0.5 * ped, shade=False)
    # beam-waveguide mirrors (schematic positions) and the receiver/feed horn
    for k in range(4):
        if 2 + k in hide or alph[2 + k] <= 0.01:
            continue
        R.poly(_disc(BWG[k], BWN[k], 0.2), cols[2 + k], alph[2 + k], edge="white")
    if ped > 0.01:
        horn = [FEED + (0.13 * math.cos(a), 0.0, 0.13 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        for h in horn:
            R.line(h, FEED + (0, -0.25, 0), "grey", 0.012, 0.8 * ped)
        R.polyline(horn, "grey", 0.014, 0.9 * ped, closed=True)


def _sub_hit(H):
    """Where the line from main-reflector point H towards the prime focus meets the sub-reflector."""
    Fp = np.array([0, F, 0.0])
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        P = H + (Fp - H) * m
        r = math.hypot(P[0], P[2])
        if P[1] < zsub(r):
            lo = m
        else:
            hi = m
    return H + (Fp - H) * lo


RAYX = (-1.38, -0.95, -0.55, 0.55, 0.95, 1.38)


def _ray(x, z=0.0, spread=0.0, top=1.75):
    """Vertices of one ray: sky, main reflector, sub-reflector, the four mirrors, the feed (bundle converges at the feed)."""
    H = np.array([x, zpar(math.hypot(x, z)), z])
    S = _sub_hit(H)
    o = np.sign(x) * spread
    pts = [np.array([x, top, z]), H, S]
    for k, m in enumerate(BWG):
        side = np.array([0, 0, 1.0]) if k in (0, 3) else np.array([0, 0, 1.0])
        pts.append(m + side * o * (1 - 0.22 * k) + (np.array([o * (0.7 - 0.15 * k), 0, 0]) if k in (1, 2) else 0))
    pts.append(FEED.copy())
    return pts


def _along(R, pts, k, color, w=0.022, a=1.0, head=True):
    """Draw a polyline up to float vertex index k, with a bright head where it has got to."""
    pts = [np.asarray(q, float) for q in pts]
    k = max(0.0, min(len(pts) - 1.0, k))
    i = int(k)
    for j in range(min(i, len(pts) - 1)):
        R.line(pts[j], pts[j + 1], color, w, a)
    if i < len(pts) - 1:
        q = pts[i] + (pts[i + 1] - pts[i]) * (k - i)
        R.line(pts[i], q, color, w, a)
        if head and k > 0:
            R.sphere(q, 0.05, "white", a, glow=True)


def _keys(t, keys):
    """Piecewise-linear vertex index from (time, index) keyframes."""
    if t <= keys[0][0]:
        return keys[0][1] if t >= keys[0][0] else -1.0
    for (t0, k0), (t1, k1) in zip(keys, keys[1:]):
        if t <= t1:
            return k0 + (k1 - k0) * ease((t - t0) / max(1e-6, t1 - t0)) if False else k0 + (k1 - k0) * (t - t0) / max(1e-6, t1 - t0)
    return keys[-1][1]


def _cam(R, t, yaw=0.42, pitch=0.36, dist=7.6, target=(0.15, -0.55, 0), sway=0.12):
    R.set_camera(yaw=yaw + sway * math.sin(0.18 * t), pitch=pitch + 0.03 * math.sin(0.23 * t), dist=dist, target=target, zoom=ZOOM)
    R.fit_box = BOX


def _note(R, text, y=0.86, a=1.0):
    R.screen_text(text, 0.5, y, 0.026, "grey", a, pill=True, weight="SemiBold")


def _pill(R, text, y, a, color="white", size=0.034, x=0.5):
    R.screen_text(text, x, y, size, color, a, pill=True, weight="SemiBold")


# ------------------------------------------------------------------ 1. the antenna and its old and new job
def s_dish_hero(R, t, dur, p):
    """The Warkworth 30 m Cassegrain antenna (schematic). "at": [name label, place pill, satellite link, radio-telescope rays,
    'surfaces? alignment?' tags] as shares of the scene."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.08, 0.2, 0.35, 0.62, 0.85))]
    _cam(R, t, yaw=0.5, pitch=0.34, dist=7.4)
    _rig(R)
    _tag(R, (-RM * 0.92, zpar(RM * 0.92), 0), (-2.25, 1.55, 0), "Warkworth antenna, 30 m", "white", grow(t, T[0], 0.6), 0.032)
    _pill(R, "near Auckland, New Zealand", 0.16, grow(t, T[1], 0.6), "amber")
    sat = grow(t, T[2], 0.8) * (1 - grow(t, T[3], 1.0))
    if sat > 0.01:  # first job: a link to a satellite
        S = np.array([1.6, 1.7, 0])
        R.sphere(S, 0.09, "white", sat, glow=True)
        for sx in (-1, 1):
            R.poly([S + (sx * 0.12, -0.05, -0.1), S + (sx * 0.42, -0.05, -0.1), S + (sx * 0.42, 0.05, 0.1), S + (sx * 0.12, 0.05, 0.1)], "blue", sat)
        for k in range(5):
            u = ((t * 0.7 + k / 5) % 1.0)
            R.sphere(np.array([0, F, 0]) + (S - np.array([0, F, 0])) * u, 0.035, "amber", sat * 0.9)
        _tag(R, S + (0, 0.1, 0), (2.25, 1.45, 0), "satellite link: its first job", "amber", sat, 0.028)
    sky = grow(t, T[3], 1.0)
    if sky > 0:  # new job: listening to the sky
        for x in RAYX:
            _along(R, _ray(x)[:3], min(2.0, 2.0 * grow(t, T[3], 2.2)), "cyan", 0.016, sky, head=False)
        _tag(R, (1.38, 1.6, 0), (2.25, 1.45, 0), "now: a radio telescope", "cyan", sky, 0.03)
    q = grow(t, T[4], 0.6)
    _tag(R, (-0.9, zpar(0.9), 0.4), (-2.35, -0.2, 0), "surfaces?", "amber", q, 0.03)
    _tag(R, (SUBR, zsub(SUBR), 0), (-2.35, 0.55, 0), "alignment?", "amber", q, 0.03)
    _note(R, "schematic", 0.9)
    R.bound((0, 1.75, 0), 0.05)


# ------------------------------------------------------------------ 2. the signal path
def s_dish_path(R, t, dur, p):
    """Signal path through a Cassegrain beam-waveguide antenna (schematic): rays from the sky hit the main reflector, go up to the
    sub-reflector, then down through four beam-waveguide mirrors to the receiver in the pedestal room. "at": [main reflector,
    sub-reflector, 'Cassegrain design', four mirrors, receiver, pedestal room]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.12, 0.38, 0.5, 0.62, 0.84, 0.92))]
    _cam(R, t)
    hi = [grow(t, T[0], 0.6), grow(t, T[1], 0.6)] + [grow(t, T[3] + 0.45 * k, 0.4) for k in range(4)]
    cols = [_mix(STEEL, "cyan", hi[0]), _mix(STEEL, "amber", hi[1])] + [_mix(STEEL, "green", h) for h in hi[2:]]
    _rig(R, cols)
    keys = [(T[0], 0.0), (T[0] + 1.3, 1.0), (T[1], 2.0), (T[3], 3.0), (T[3] + 0.45, 4.0), (T[3] + 0.9, 5.0), (T[3] + 1.35, 6.0), (T[4], 7.0)]
    k = _keys(t, keys)
    if k >= 0:
        for x in RAYX:
            _along(R, _ray(x, spread=0.05), k, "white", 0.016, 0.95)
    _tag(R, (-RM * 0.95, zpar(RM * 0.95), 0), (-2.7, -0.2, 0), "main reflector", "cyan", hi[0], 0.03)
    _tag(R, (-SUBR * 0.6, zsub(SUBR * 0.6), 0), (-2.2, 1.15, 0), "sub-reflector", "amber", hi[1], 0.03)
    _pill(R, "Cassegrain design", 0.16, grow(t, T[2], 0.6), "white", 0.036)
    _tag(R, BWG[1] + (0.12, 0, 0), (2.75, -0.05, 0), "4 beam-waveguide mirrors", "green", hi[2], 0.028)
    _tag(R, FEED + (-0.1, 0, 0), (-2.3, -1.0, 0), "receiver", "white", grow(t, T[4], 0.6), 0.03)
    _tag(R, (1.18, -1.9, 0.5), (2.5, -1.7, 0), "pedestal room", "grey", grow(t, T[5], 0.6), 0.028)
    _note(R, "schematic: mirror positions not to scale", 0.9)


# ------------------------------------------------------------------ 3. six surfaces, one frame
def s_dish_six(R, t, dur, p):
    """The six reflecting surfaces light up as they are named: main reflector and sub-reflector (earlier measurements, amber), the
    four beam-waveguide mirrors (new work, cyan), then all six together and the shared x-y-z frame with its origin at the
    main reflector's vertex. "at": [main, sub, four mirrors, all six, shared frame, vertex]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.2, 0.38, 0.55, 0.72, 0.9))]
    _cam(R, t, yaw=0.38)
    a = [grow(t, T[0], 0.5), grow(t, T[1], 0.5)] + [grow(t, T[2] + 0.35 * k, 0.4) for k in range(4)]
    pulse = 0.25 * math.sin(6 * (t - T[3])) ** 2 * (T[3] < t < T[3] + 1.6)
    cols = [_mix(STEEL, "amber", a[0]), _mix(STEEL, "amber", a[1])] + [_mix(STEEL, "cyan", x) for x in a[2:]]
    cols = [_mix(c, "white", pulse) for c in cols]
    _rig(R, cols)
    _tag(R, (-RM * 0.85, zpar(RM * 0.85), 0), (-2.4, 1.6, 0), "earlier: main + sub-reflector", "amber", min(a[0], 1), 0.028)
    _tag(R, BWG[1] + (0.12, 0, 0), (2.85, -0.05, 0), "new: 4 beam-waveguide mirrors", "cyan", a[2], 0.028)
    _pill(R, "all 6 reflecting surfaces measured together", 0.16, grow(t, T[3], 0.6), "white", 0.032)
    g = grow(t, T[4], 0.9)
    if g > 0:
        O = np.zeros(3)
        for d_, c_ in (((0.9, 0, 0), "red"), ((0, 0.9, 0), "green"), ((0, 0, 0.9), "blue")):
            R.arrow(O, O + np.array(d_) * g, c_, 0.022, 1.0, 0.13)
        _tag(R, (0.0, 0.0, 0.0), (-2.5, -0.45, 0), "one shared frame", "white", g, 0.028)
    _tag(R, (0, 0, 0), (-2.6, -1.5, 0), "origin: vertex of the main dish", "green", grow(t, T[5], 0.6), 0.028)
    if t > T[5]:
        R.sphere((0, 0, 0), 0.06, "green", 1.0, glow=True)
    _note(R, "schematic", 0.9)


# ------------------------------------------------------------------ 4. laser scanning
_RNG = np.random.default_rng(30)
_PM_R = RM * np.sqrt(_RNG.uniform(0.02, 1, 420))
_PM_P = _RNG.uniform(0, 2 * math.pi, 420)
_PS_R = SUBR * np.sqrt(_RNG.uniform(0, 1, 70))
_PS_P = _RNG.uniform(0, 2 * math.pi, 70)
_PB = [(_RNG.uniform(-0.18, 0.18, 36), _RNG.uniform(-0.18, 0.18, 36)) for _ in range(4)]


def _cloud():
    """Point cloud (illustration): positions, surface index, sweep order 0..1 for each point."""
    P, S, O = [], [], []
    for r, ph in zip(_PM_R, _PM_P):
        P.append(_main_pts(r, ph)); S.append(0); O.append(0.62 * ((ph % (2 * math.pi)) / (2 * math.pi)))
    for r, ph in zip(_PS_R, _PS_P):
        P.append(np.array([r * math.cos(ph), zsub(r), r * math.sin(ph)])); S.append(1); O.append(0.62 * ((ph % (2 * math.pi)) / (2 * math.pi)))
    for k, (a, b) in enumerate(_PB):
        n = BWN[k]
        u = N.norm(np.cross(n, (0, 0, 1)))
        v = np.cross(n, u)
        for x, y in zip(a, b):
            if x * x + y * y < 0.033:
                P.append(BWG[k] + x * u + y * v); S.append(2 + k); O.append(0.66 + 0.085 * k + 0.08 * (x + 0.18) / 0.36)
    return np.array(P), np.array(S), np.array(O)


CLOUD = _cloud()
SCAN1, SCAN2 = np.array([0.0, 0.22, 0.0]), np.array([0.25, -0.95, 0.0])
PCOL = ["cyan", "amber", "green", "violet", "pink", "orange"]


def _scanner(R, P, a):
    R.sphere(P, 0.07, "red", a, glow=True)
    for dx, dz in ((0.12, 0.08), (-0.12, 0.08), (0, -0.14)):
        R.line(P, P + (dx, -0.22, dz), "white", 0.01, a)


def s_dish_scan(R, t, dur, p):
    """Terrestrial laser scanning (illustration): a scanner sweeps the visible surfaces, first the dish from inside, then the mirrors
    in the pedestal, and the measured points pile up into a point cloud; no targets are placed on the surfaces. "at": [scanner
    appears, sweep starts, 'no targets' note, point cloud (surfaces fade, points remain), every mirror (points pulse)]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.08, 0.3, 0.5, 0.75, 0.88))]
    _cam(R, t, yaw=0.32, pitch=0.42)
    fade = 1 - 0.8 * grow(t, T[3], 1.0)
    _rig(R, alph=[0.75 * fade] * 6, ped=0.6 + 0.4 * fade)
    sa = grow(t, T[0], 0.5)
    sweep = (t - T[1]) / max(0.5, T[3] - T[1])      # 0..1 over the sweep
    two = sweep > 0.64
    if sa > 0:
        _scanner(R, SCAN1, sa * (1 - grow(sweep, 0.62, 0.05)))
        if two:
            _scanner(R, SCAN2, 1.0)
        _tag(R, SCAN2 if two else SCAN1, (2.35, 1.5, 0), "terrestrial laser scanner", "red", sa, 0.028)
    P, S, O = CLOUD
    seen = O < sweep
    pc = grow(t, T[3], 0.8)
    pul = 0.4 * math.sin(5 * (t - T[4])) ** 2 if t > T[4] else 0
    for q, s in zip(P[seen], S[seen]):
        R.sphere(q, 0.022 + 0.008 * pc, _mix("white", "cyan", 0.4 + pul), 0.95)
    if 0 < sweep < 1:  # the laser beams now
        live = np.where((O > sweep - 0.03) & (O <= sweep))[0][:3]
        for i in live:
            R.line(SCAN2 if O[i] > 0.64 else SCAN1, P[i], "red", 0.008, 0.9)
    _pill(R, "no targets placed on the surfaces", 0.16, grow(t, T[2], 0.6), "white", 0.032)
    _tag(R, P[30], (-2.4, 1.45, 0), "point cloud", "cyan", pc, 0.03)
    _note(R, "illustration", 0.9)


# ------------------------------------------------------------------ 5. split by surface, compare with model shapes
def _icon(kind, x0, y0, w=0.62, h=0.34):
    xs = np.linspace(-1, 1, 25)
    if kind == "par":
        ys = xs ** 2
    elif kind == "hyp":
        ys = 1 - np.sqrt(1 + 3 * xs ** 2) / 2 + 0.5
        ys = 1 - (np.sqrt(1 + 3 * xs ** 2) - 1) / 1.0
    elif kind == "flat":
        ys = 0.45 + 0 * xs
    else:  # off-axis: one side of a parabola, the rest dashed
        ys = ((xs + 1) / 2 + 0.25) ** 2 / 1.6
    return [(x0 + x * w / 2, y0 + (y - 0.5) * h, 0) for x, y in zip(xs, ys)]


def s_dish_models(R, t, dur, p):
    """Points split by surface (one colour per surface), then each compared with a smooth model shape (thin wire fades in). On the
    right a GENERIC list of the four model shapes used, each lit as it is named (shaped paraboloid, shaped hyperboloid, flat plane,
    off-axis paraboloid) with a small profile sketch; the list is not tied to particular mirrors. "at": [split, model shape,
    four list items]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.32, 0.6, 0.72, 0.82, 0.9))]
    R.set_camera(yaw=0.04 * math.sin(0.2 * t), pitch=0.3, dist=8.6, target=(1.05, -0.5, 0), zoom=ZOOM)
    R.fit_box = BOX
    m = grow(t, T[1], 1.2)
    _rig(R, cols=[STEEL] * 6, alph=[0.12 + 0.35 * m] * 6, ped=0.6, rings=5, spokes=20)
    P, S, O = CLOUD
    sp = grow(t, T[0], 0.8)
    for q, s in zip(P, S):
        R.sphere(q, 0.026, _mix("white", PCOL[s], sp), 0.95)
    if sp > 0:
        _tag(R, P[40], (-2.25, 1.7, 0), "points split by surface", "white", sp, 0.028)
    _tag(R, (-RM * 0.7, zpar(RM * 0.7) + 0.02, 0.6), (-2.3, -1.0, 0), "compared with a model shape", "grey", m, 0.028)
    X = 2.75
    R.label((X + 1.0, 1.75, 0), "model shapes used", "white", 0.03, grow(t, T[2] - 0.6, 0.5))
    for i, (kind, name) in enumerate((("par", "shaped paraboloid"), ("hyp", "shaped hyperboloid"), ("flat", "flat plane"), ("off", "off-axis paraboloid"))):
        a = grow(t, T[2 + i], 0.5)
        y = 1.05 - 0.78 * i
        c = _mix("grey", "white", a)
        R.polyline(_icon(kind, X, y), c, 0.018, 0.35 + 0.65 * a)
        if kind == "off":
            R.polyline(_icon("par", X, y)[:12], c, 0.006, 0.25 + 0.3 * a)
        R.label((X + 1.7, y, 0), name, "white", 0.028, 0.3 + 0.7 * a)
    R.label((X + 1.0, -1.55, 0), "a model per surface", "grey", 0.024, grow(t, T[1], 0.6))
    _note(R, "schematic", 0.9)


# ------------------------------------------------------------------ 6. residuals
def s_dish_residual(R, t, dur, p):
    """Leftover differences between the measured main reflector and its model shape, drawn as smooth bumps (ILLUSTRATION,
    EXAGGERATED: made-up pattern, no values, no colour scale), with a cross-section showing the bumps and their RMS (computed from
    the drawn profile) as 'a kind of average size'; then the stated range 0.7 to 1.5 mm across the six surfaces.
    "at": [bumps grow, cross-section, RMS lines, range pill]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.15, 0.32, 0.45, 0.68))]
    R.set_camera(yaw=0.05 * math.sin(0.2 * t), pitch=0.42, dist=6.6, target=(0, 0.1, 0), zoom=ZOOM)
    R.fit_box = BOX
    b = grow(t, T[0], 1.5)
    _rig(R, bumps=b, ped=0.0, hide=(1, 2, 3, 4, 5), rings=9, spokes=36)
    _tag(R, (-RM * 0.75, zpar(RM * 0.75) + 0.05, 0.3), (-2.3, 1.5, 0), "surface errors: leftover bumps", "amber", b, 0.028)
    c = grow(t, T[1], 0.8)
    if c > 0:  # cross-section along one diameter, laid out flat below the dish
        xs = np.linspace(-RM, RM, 80)
        prof = np.array([_bump(abs(x), 0.0 if x >= 0 else math.pi) for x in xs])
        prof = prof - prof.mean()          # residuals from a best fit scatter around zero
        y0, k = -1.1, 0.5
        R.line((-RM, y0, 0.9), (RM, y0, 0.9), "white", 0.01, 0.8 * c)
        pts = [(x, y0 + k * v, 0.9) for x, v in zip(xs, prof)]
        R.polyline(pts[: max(2, int(len(pts) * c))], "amber", 0.02, 1.0)
        R.label((-RM - 0.3, y0, 0.9), "0", "white", 0.026, c)
        rms = float(np.sqrt(np.mean(prof ** 2)))
        g = grow(t, T[2], 0.7)
        if g > 0:
            for sgn in (1, -1):
                for x in np.linspace(-RM, RM - 0.1, 16):
                    R.line((x, y0 + sgn * k * rms, 0.9), (x + 0.1, y0 + sgn * k * rms, 0.9), "cyan", 0.018, g)
            _tag(R, (RM, y0 + k * rms, 0.9), (2.35, -0.55, 0.9), "RMS: a kind of average size", "cyan", g, 0.028)
    _pill(R, "RMS 0.7 to 1.5 mm across the six surfaces", 0.16, grow(t, T[3], 0.6), "amber", 0.034)
    _note(R, "illustration, bumps exaggerated", 0.9)


# ------------------------------------------------------------------ 7. sizes and distances against the drawing
def _dim(R, a, b, color, al, tick=0.08):
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = N.norm(b - a)
    n = np.array([-u[1], u[0], 0])
    R.arrow((a + b) / 2, b, color, 0.012, al, 0.1)
    R.arrow((a + b) / 2, a, color, 0.012, al, 0.1)
    for q in (a, b):
        R.line(q - n * tick, q + n * tick, color, 0.01, al)


def s_dish_dims(R, t, dur, p):
    """Side view (schematic): mirror diameters (main and sub-reflector) and distances between mirrors drawn as dimension arrows as
    they are named, then the finding 'within a few percent of the manufacturer's drawing' (no number). "at": [diameters,
    distances, finding]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.28, 0.6))]
    R.set_camera(yaw=0.06 * math.sin(0.2 * t), pitch=0.14, dist=7.6, target=(0.2, -0.45, 0), zoom=ZOOM)
    R.fit_box = BOX
    _rig(R, alph=[0.8] * 6)
    d = grow(t, T[0], 0.6)
    if d > 0:
        _dim(R, (-RM, zpar(RM) + 0.18, 0), (RM, zpar(RM) + 0.18, 0), "cyan", d)
        _dim(R, (-SUBR, zsub(SUBR) + 0.2, 0), (SUBR, zsub(SUBR) + 0.2, 0), "cyan", d)
        _tag(R, (SUBR * 0.6, zsub(SUBR) + 0.2, 0), (1.5, zsub(SUBR) + 0.55, 0), "mirror diameters", "cyan", d, 0.028)
    e = grow(t, T[1], 0.6)
    if e > 0:
        X = -RM - 0.35
        _dim(R, (X, 0.0, 0), (X, SUBY, 0), "amber", e)
        R.line((0, 0, 0), (X - 0.08, 0, 0), "amber", 0.006, 0.5 * e)
        R.line((-SUBR, SUBY, 0), (X - 0.08, SUBY, 0), "amber", 0.006, 0.5 * e)
        _dim(R, BWG[0] + (0, 0.28, 0), BWG[1] + (0, 0.28, 0), "amber", e)
        _dim(R, BWG[1] + (0.3, 0, 0), BWG[2] + (0.3, 0, 0), "amber", e)
        _tag(R, (-RM - 0.35, 0.3, 0), (-2.7, -0.7, 0), "distances between mirrors", "amber", e, 0.028)
    _pill(R, "within a few percent of the manufacturer's drawing", 0.16, grow(t, T[2], 0.6), "green", 0.032)
    _note(R, "schematic, not to scale", 0.9)


# ------------------------------------------------------------------ 8. ray tracing
def s_dish_rays(R, t, dur, p):
    """Ray tracing through the reconstructed mirrors (schematic): many rays run from the sky through all six surfaces and meet at the
    feed; the main reflector's focal length is marked on the axis, the focus at the feed glows, then 'measured layout fits
    together'. "at": [rays start, reconstructed mirrors, focal length, focus at the feed, layout check]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.25, 0.45, 0.6, 0.82))]
    _cam(R, t, yaw=0.36)
    rc = grow(t, T[1], 0.8)
    _rig(R, cols=[_mix(STEEL, "cyan", 0.6 * rc)] * 6)
    if rc > 0:  # the mirrors as reconstructed from the points
        P, S, O = CLOUD
        for q in P[::3]:
            R.sphere(q, 0.018, "cyan", 0.7 * rc)
    k = 7.0 * grow(t, T[0], 3.0)
    if k > 0:
        for z in (0.0, 0.6, -0.6):
            for x in RAYX:
                if z and abs(x) < 0.7:
                    continue
                _along(R, _ray(x, z * (1.2 - abs(x) * 0.3), spread=0.06), k, "white", 0.011, 0.75, head=k < 7)
    f = grow(t, T[2], 0.7)
    if f > 0:
        R.line((0, 0, 0), (0, F * f, 0), "amber", 0.02, 1.0)
        R.sphere((0, F, 0), 0.05, "amber", f)
        _tag(R, (0, F * 0.5, 0), (-2.3, 1.2, 0), "focal length", "amber", f, 0.03)
    g = grow(t, T[3], 0.6)
    if g > 0:
        R.sphere(FEED, 0.09 + 0.02 * math.sin(5 * t), "red", g, glow=True)
        _tag(R, FEED + (0.08, 0, 0), (2.3, -1.6, 0), "focus at the feed", "red", g, 0.03)
    _pill(R, "measured layout fits together", 0.16, grow(t, T[4], 0.6), "green", 0.034)
    _note(R, "schematic", 0.9)


# ------------------------------------------------------------------ 9. the Ruze curve
LAM = 50.0  # mm, 6 GHz


def ruze(sigma_mm):
    return np.exp(-(4 * math.pi * np.asarray(sigma_mm, float) / LAM) ** 2)


def s_dish_ruze(R, t, dur, p):
    """The textbook Ruze curve computed in code: efficiency = exp(-(4 pi sigma / lambda)^2) at 6 GHz (lambda = 50 mm), sigma = RMS
    surface error 0 to 4 mm. A dot slides down the curve ('lower efficiency'); then a horizontal reference line and y tick at 88%
    (main reflector alone; no x value marked). "at": [curve draws, dot slides, 88% line, 88% tick]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.15, 0.35, 0.6, 0.85))]
    R.set_camera(yaw=0.05 * math.sin(0.2 * t), pitch=0.05, dist=6.4, target=(0.1, 0.05, 0), zoom=ZOOM)
    R.fit_box = BOX
    W_, H_, ox, oy, xmax = 4.2, 2.4, -2.0, -1.2, 4.0
    X = lambda s: ox + s / xmax * W_
    Y = lambda e: oy + e * H_
    R.arrow((ox, oy, 0), (ox + W_ + 0.25, oy, 0), "grey", 0.014, 0.9, 0.1)
    R.arrow((ox, oy, 0), (ox, oy + H_ + 0.25, 0), "grey", 0.014, 0.9, 0.1)
    for s in range(5):
        R.line((X(s), oy, 0), (X(s), oy - 0.06, 0), "grey", 0.01, 0.9)
        R.label((X(s), oy - 0.22, 0), f"{s}", "grey", 0.024)
    for e in (0, 50, 100):
        R.line((ox, Y(e / 100), 0), (ox - 0.06, Y(e / 100), 0), "grey", 0.01, 0.9)
        R.label((ox - (0.5 if e == 0 else 0.4), Y(e / 100), 0), f"{e}%", "grey", 0.024)
        if e:
            R.line((ox, Y(e / 100), -0.01), (ox + W_, Y(e / 100), -0.01), "grey", 0.004, 0.3)
    R.label((ox + W_ / 2, oy - 0.55, 0), "RMS surface error (mm)", "white", 0.026)
    R.label((ox + 0.85, oy + H_ + 0.35, 0), "surface-error efficiency", "white", 0.026)
    s = np.linspace(0, xmax, 200)
    e = ruze(s)
    m = int(len(s) * grow(t, T[0], 2.5))
    pts = [(X(a), Y(b), 0) for a, b in zip(s[:m], e[:m])]
    if len(pts) > 1:
        R.polyline(pts, "cyan", 0.028, 1.0)
    d = grow(t, T[1], 2.2) * (1 - grow(t, T[2], 0.6))
    if d > 0.01:
        sd = 0.2 + 3.4 * grow(t, T[1], 2.2)
        R.sphere((X(sd), Y(float(ruze(sd))), 0), 0.07, "white", d, glow=True)
    h = grow(t, T[2], 0.8)
    if h > 0:
        for x in np.linspace(0, W_ - 0.12, 22):
            R.line((ox + x, Y(0.88), 0.01), (ox + x + 0.11 * h, Y(0.88), 0.01), "amber", 0.014, h)
        R.label((ox + 2.3, Y(0.88) + 0.24, 0), "main reflector alone", "amber", 0.026, h)
    g = grow(t, T[3], 0.6)
    if g > 0:
        R.line((ox - 0.1, Y(0.88), 0.01), (ox + 0.1, Y(0.88), 0.01), "amber", 0.02, g)
        R.label((ox + W_ + 0.5, Y(0.88), 0), "88%", "amber", 0.032, g)
    R.screen_text("efficiency = exp(−(4πσ/λ)²),  λ = 50 mm", 0.5, 0.16, 0.032, "white", grow(t, T[0], 0.6), pill=True, weight="SemiBold")
    _note(R, "textbook Ruze curve, 6 GHz", 0.9)


# ------------------------------------------------------------------ 10. all six in quadrature
def s_dish_quad(R, t, dur, p):
    """Combining errors in quadrature, written out as it is said (left), and two bars on a 0-100% axis (right): main reflector alone
    88% (shown from the start, said in the scene before) and all six surfaces 71.9% (grows on its word); no per-surface values.
    "at": [six errors, square each, add up, square root, overall RMS 2.3 mm, 71.9% bar]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.15, 0.3, 0.38, 0.45, 0.68, 0.85))]
    R.set_camera(yaw=0.0, pitch=0.12, dist=6.4, target=(-1.2, 0.35, 0), zoom=ZOOM)
    R.fit_box = BOX
    lines = ["errors of the 6 surfaces: e1 … e6", "square each: e1², e2², …, e6²", "add them up: e1² + e2² + … + e6²", "square root: √(e1² + … + e6²)"]
    for i, l in enumerate(lines):
        a = grow(t, T[i], 0.5)
        cur = (i == 3 and t > T[i]) or (T[i] < t < (T[i + 1] if i < 3 else 1e9))
        R.screen_text(l, 0.27, 0.3 + 0.095 * i, 0.034, "white" if cur else "grey", a, pill=False, weight="SemiBold", max_width=0.44)
    R.screen_text("overall RMS ≈ 2.3 mm", 0.27, 0.7, 0.045, "amber", grow(t, T[4], 0.6), pill=True, weight="Bold", max_width=0.44)
    base, Hh = -0.9, 2.4
    R.line((0.0, base, 0), (3.2, base, 0), "grey", 0.012, 0.9)
    R.line((0.0, base, 0), (0.0, base + Hh, 0), "grey", 0.01, 0.6)
    for e in (0, 50, 100):
        R.label((-0.3, base + Hh * e / 100, 0), f"{e}%", "grey", 0.022)
    for i, (v, name, c, a) in enumerate(((88.0, "main reflector alone", "cyan", 1.0), (71.9, "all six surfaces", "amber", grow(t, T[5], 1.0)))):
        x = 0.8 + 1.75 * i
        h = Hh * v / 100 * max(0.002, a)
        q = [(x - 0.3, base, 0), (x + 0.3, base, 0), (x + 0.3, base + h, 0), (x - 0.3, base + h, 0)]
        R.poly(q, c, 0.9 if a > 0.01 else 0.0)
        R.label((x, base - 0.25, 0), name, "white", 0.022)
        if a > 0.01:
            R.label((x, base + h + 0.25, 0), f"{v:g}%", c, 0.03, a)
    R.label((1.6, base + Hh + 0.55, 0), "surface-error efficiency, 6 GHz", "white", 0.024)
    R.fit_box = (0.52, 0.12, 0.95, 0.86)


# ------------------------------------------------------------------ 11. what the numbers leave out
def s_dish_limits(R, t, dur, p):
    """What the estimates cover and leave out (schematic): 'surface errors only' on the main reflector, 'not total efficiency';
    feed misalignment (a ghost feed off its place), blockage (shadow of the sub-reflector and struts), spillover (a ray that misses
    a mirror): each tagged 'left out'; then the dish tilts to a lower elevation and 'other elevations: not reported'.
    "at": [surface errors, not total, feed misalignment, blockage, spillover, other elevations, bending note]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.08, 0.2, 0.38, 0.48, 0.55, 0.7, 0.84))]
    _cam(R, t, yaw=0.4)
    tilt = 0.62 * grow(t, T[5], 2.5)
    out = 1 - grow(t, T[5] - 0.3, 0.6)
    _rig(R, cols=[_mix(STEEL, "green", 0.6 * grow(t, T[0], 0.6) * out)] + [STEEL] * 5, tilt=tilt)
    if out > 0.01:
        for x in RAYX[3:]:
            _along(R, _ray(x, spread=0.05), 7, "white", 0.012, 0.6 * out, head=False)
    _tag(R, (-RM * 0.8, zpar(RM * 0.8), 0), (-2.4, 1.45, 0), "counted: surface errors only", "green", grow(t, T[0], 0.6) * out, 0.028)
    _pill(R, "not the dish's total efficiency", 0.16, grow(t, T[1], 0.6) * out, "amber", 0.032)
    a = grow(t, T[2], 0.6) * out
    if a > 0.01:
        G = FEED + (0.35, 0.02, 0)
        R.polyline([G + (0.13 * math.cos(q), 0, 0.13 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "pink", 0.014, a, closed=True)
        _tag(R, G + (0.12, 0, 0), (2.4, -1.6, 0), "feed misalignment: left out", "pink", a, 0.026)
    b = grow(t, T[3], 0.6) * out
    if b > 0.01:
        sh = [(SUBR * 1.15 * math.cos(q), zpar(SUBR * 1.15) + 0.01, SUBR * 1.15 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        R.poly(sh, (0.02, 0.02, 0.04), 0.85 * b, shade=False)
        _tag(R, (-0.15, zpar(0.3) + 0.02, 0.15), (-2.4, 0.45, 0), "blockage: left out", "pink", b, 0.026)
    c = grow(t, T[4], 0.6) * out
    if c > 0.01:
        S = np.array([SUBR * 0.98, zsub(SUBR * 0.98), 0])
        _along(R, [S, S + (0.9, -0.95, 0)], 1.0 * grow(t, T[4], 1.0), "pink", 0.016, c)
        _tag(R, S + (0.65, -0.7, 0), (2.4, 0.9, 0), "spillover: left out", "pink", c, 0.026)
    e = grow(t, T[5] + 0.5, 0.6)
    if e > 0:
        _tag(R, _tilt([[-RM * 0.9, zpar(RM * 0.9), 0]], tilt)[0], (-2.4, 1.3, 0), "other elevations: not reported", "amber", e, 0.028)
    _pill(R, "the structure can bend and change the dish's shape", 0.16, grow(t, T[6], 0.6), "white", 0.03)
    _note(R, "schematic", 0.9)


# ------------------------------------------------------------------ 12. why it matters: geodetic VLBI
def _mini(R, base, axis, scale, path_a=0.0):
    """Small Cassegrain dish at base pointing along axis; returns its reference point and feed point."""
    axis = N.norm(np.asarray(axis, float))
    u = N.norm(np.cross(axis, (0, 0, 1)))
    w = np.array([0, 0, 1.0])
    piv = np.asarray(base, float) + (0, 0.75 * scale, 0)
    f = 0.42 * scale
    rr = np.linspace(0.1, 1, 5) * 0.75 * scale
    pp = np.linspace(0, 2 * math.pi, 21)
    for i in range(4):
        for j in range(20):
            q = [piv + axis * (r * r / (4 * f)) + r * (math.cos(a) * u + math.sin(a) * w) for r, a in ((rr[i], pp[j]), (rr[i + 1], pp[j]), (rr[i + 1], pp[j + 1]), (rr[i], pp[j + 1]))]
            R.poly(q, STEEL, 0.9, edge="white" if j % 3 == 0 else None)
    R.line(base, piv, "grey", 0.03, 0.9)
    R.line(np.asarray(base) + (-0.25 * scale, 0, 0), np.asarray(base) + (0.25 * scale, 0, 0), "grey", 0.03, 0.9)
    sub = piv + axis * f * 0.85
    R.sphere(sub, 0.05 * scale, "grey", 0.9)
    if path_a > 0.01:
        rim = piv + axis * (rr[-1] ** 2 / (4 * f)) + rr[-1] * u
        R.line(rim, sub, "violet", 0.016, path_a)
        R.line(sub, piv, "violet", 0.016, path_a)
        R.line(piv, base, "violet", 0.016, path_a)
    return piv, sub


def s_dish_vlbi(R, t, dur, p):
    """Why it matters (illustration, not to scale): three uses appear as they are named (receiver placement, new frequency bands,
    geodesy); then two telescopes far apart (Warkworth and a generic other telescope) catch flat wavefronts from one distant source:
    one ray ends in each dish's feed; the same wavefront reaches Warkworth first, and the extra path it must still travel along the
    other ray is marked in red ('extra path: arrives later'),
    the baseline between their reference points is drawn, and finally the signal path inside each dish to its feed lights up. "at": [3 uses (3 shares), second telescope,
    wavefronts, later arrival, baseline, path to each feed]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.18, 0.28, 0.52, 0.58, 0.66, 0.75, 0.92))]
    R.set_camera(yaw=0.05 * math.sin(0.2 * t), pitch=0.12, dist=6.6, target=(0, -0.1, 0), zoom=ZOOM)
    R.fit_box = BOX
    for i, (txt, x) in enumerate((("receiver placement", 0.2), ("new frequency bands", 0.5), ("geodesy", 0.8))):
        _pill(R, txt, 0.16, grow(t, T[i], 0.5), "green" if i == 2 else "white", 0.03, x)
    d = N.norm(np.array([0.45, -0.89, 0]))       # direction the signal travels: from the upper left, down to the right
    gy = -1.0
    A, B = np.array([-1.9, gy, 0]), np.array([1.9, gy, 0])
    s1 = grow(t, T[3], 0.8)
    R.line((-2.9, gy, 0), (2.9, gy, 0), "grey", 0.012, 0.6)
    pa, fa = _mini(R, A, -d, 1.3, grow(t, T[7], 0.6))
    R.label(A + (0, -0.32, 0), "Warkworth", "amber", 0.028)
    if s1 > 0.01:
        pb, fb = _mini(R, B, -d, 1.3, grow(t, T[7], 0.6))
        R.label(B + (0, -0.32, 0), "another telescope", "amber", 0.028, s1)
    else:
        pb, fb = B + (0, 0.75 * 1.3, 0), B + (0, 1.3, 0)
    R.bound((0, 2.3, 0), 0.05)
    perp = np.array([-d[1], d[0], 0])
    sa, sb = float(fa @ d), float(fb @ d)     # the signal reaches Warkworth's feed first (smaller x.d), the other one later

    def start(f):
        """Where the ray that ends in feed f enters the picture (top edge y = 2.3)."""
        return f - d * ((2.3 - f[1]) / -d[1])

    w = grow(t, T[4], 0.5)
    if w > 0:   # one ray into each dish's feed, with the same wavefront travelling down both
        rays = [(fa, 1.0)] + ([(fb, s1)] if s1 > 0.01 else [])
        for f, al in rays:
            R.arrow(start(f), f, "cyan", 0.018, w * al, 0.14)
        per, speed = 3.0, 1.2
        lo = min(float(start(fa) @ d), float(start(fb) @ d))
        for k in range(2):
            sv = lo + ((t - T[4]) * speed + k * per * speed / 2) % (per * speed)
            for f, al in rays:
                fs = float(f @ d)
                if float(start(f) @ d) <= sv <= fs:
                    R.sphere(f + d * (sv - fs), 0.06, "white", w * al, glow=True)
                hit = math.exp(-((sv - fs) / 0.1) ** 2)
                if hit > 0.05:
                    R.sphere(f, 0.12, "white", hit * al, glow=True)
        _tag(R, start(fa) + d * 0.5, (-2.3, 2.0, 0), "signal from a distant source", "cyan", w, 0.026)
    g = grow(t, T[5], 0.6)
    if g > 0 and s1 > 0.01:   # the wavefront at the moment it reaches Warkworth's feed, and the extra path to the other feed
        q = [d * sa + perp * u for u in np.linspace(-4, 4, 161)]
        E = fb - d * (sb - sa)                  # on the ray into the other dish, level with Warkworth's feed
        q = [x for x in q if -2.6 <= x[0] <= E[0] + 0.25 and gy <= x[1] <= E[1] + 0.15]
        for i in range(0, len(q) - 3, 4):
            R.line(q[i], q[i + 2], "white", 0.01, 0.75 * g)
        R.label(q[-1] + perp * 0.0 + np.array([-0.95, 0.05, 0]), "same wavefront", "white", 0.022, g) if len(q) > 1 else None
        R.line(E, fb, "red", 0.032, g)
        R.sphere(E, 0.05, "red", g)
        _tag(R, (E + fb) / 2 + perp * 0.02, (2.5, 1.95, 0), "extra path: arrives later", "red", g, 0.026)
    h = grow(t, T[6], 0.6)
    if h > 0:
        for x in np.linspace(pa[0], pb[0] - 0.15, 20):
            R.line((x, pa[1], 0.02), (x + 0.12 * h, pa[1], 0.02), "amber", 0.014, h)
        R.label((0, pa[1] - 0.35, 0), "distance between reference points", "amber", 0.026, h)
    if t > T[7]:
        _tag(R, (fa + pa) / 2, (-0.2, 0.4, 0), "signal path to each feed", "violet", grow(t, T[7], 0.6), 0.026)
    _note(R, "illustration, not to scale", 0.9)


# ------------------------------------------------------------------ 13. close
def s_dish_close(R, t, dur, p):
    """Closing picture: the antenna turning slowly with all six surfaces lit (main and sub-reflector amber, the four mirrors cyan),
    the shared frame at the vertex and rays to the feed; three short notes appear as they are said. "at": [six mirrors, one frame,
    cost estimate]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.45, 0.6, 0.75))]
    R.set_camera(yaw=0.25 + 0.06 * t, pitch=0.36, dist=7.6, target=(0.15, -0.55, 0), zoom=ZOOM)
    R.fit_box = BOX
    _rig(R, cols=["amber", "amber", "cyan", "cyan", "cyan", "cyan"])
    for x in RAYX:
        _along(R, _ray(x, spread=0.05), 7.0 * min(1, ((t * 0.25) % 1.4)), "white", 0.012, 0.7)
    for d_, c_ in (((0.8, 0, 0), "red"), ((0, 0.8, 0), "green"), ((0, 0, 0.8), "blue")):
        R.arrow((0, 0, 0), d_, c_, 0.02, grow(t, T[1], 0.6), 0.12)
    for i, (txt, c) in enumerate((("6 mirrors mapped", "white"), ("1 shared frame", "green"), ("surface-error cost estimated", "amber"))):
        _pill(R, txt, 0.16, grow(t, T[i], 0.5), c, 0.032, (0.2, 0.45, 0.75)[i])
    _note(R, "schematic", 0.9)


SCENES.update({"dish_hero": s_dish_hero, "dish_path": s_dish_path, "dish_six": s_dish_six, "dish_scan": s_dish_scan,
               "dish_models": s_dish_models, "dish_residual": s_dish_residual, "dish_dims": s_dish_dims, "dish_rays": s_dish_rays,
               "dish_ruze": s_dish_ruze, "dish_quad": s_dish_quad, "dish_limits": s_dish_limits, "dish_vlbi": s_dish_vlbi,
               "dish_close": s_dish_close})
