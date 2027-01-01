"""Only Nerds scenes (1 Jan 2027): jet. Registered at the end of nerd3d.py.

How a two-spool high-bypass turbofan works, after NASA Glenn's Beginner's Guide to Aeronautics (turbofan engine, gas turbine parts).
One schematic engine is the backbone of the section scenes: a cutaway side view, front (inlet) on the left, with the fan, the bypass duct,
the compressor (rows of rotors and stators), the burner, the core (high-pressure) turbine, the fan (low-pressure) turbine, the nozzle and two
nested shafts: the OUTER hollow shaft joins the core turbine to the compressor (violet, the core spool), the INNER shaft joins the fan turbine
at the back to the fan and runs through the outer one (green, the fan spool). Bypass air (cyan) passes only the fan, then flows in the duct and skips
the core; core air (white, orange once burned) passes the core turbine first, then the fan turbine. Illustration, not to scale: no
temperatures, speeds, pressures or ratios are drawn. Every "at" list holds shares of the scene's whole duration (PAD before the line
included), measured from the narration audio.
"""
import math
import numpy as np
import nerd3d as N
import machine

SCENES = {}
ease, grow = N.ease, N.grow
BOX = (0.05, 0.215, 0.95, 0.775)   # clear of the pill at the top (0.16) and the note at the bottom (0.84, inside the safe area)
FAN, CORE, BURN, BYP, AIR = "green", "violet", "orange", "cyan", "white"
HOT = (0.98, 0.45, 0.09)


def _at(p, i, d):
    a = p.get("at") or []
    return float(a[i]) if i < len(a) else d


def _T(p, dur, defaults):
    return [dur * _at(p, i, d) for i, d in enumerate(defaults)]


def _mix(a, b, u):
    a, b = N.col(a), N.col(b)
    u = max(0.0, min(1.0, u))
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def _tag(R, anchor, pos, text, color="white", a=1.0, size=0.028):
    """Label beside a thing with a thin leader line from the thing to the label."""
    if a <= 0.01:
        return
    anchor, pos = np.asarray(anchor, float), np.asarray(pos, float)
    if not getattr(R, "plain", False):
        R.line(anchor, anchor + (pos - anchor) * 0.8, color, 0.007, 0.75 * a)
        R.sphere(anchor, 0.03, color, a)
    R.label(pos, text, color, size, a)


def _pill(R, text, y, a, color="white", size=0.032, x=0.5):
    R.screen_text(text, x, y, size, color, a, pill=True, weight="SemiBold")


def _note(R, text="illustration, not to scale", y=0.84, a=1.0):
    R.screen_text(text, 0.5, y, 0.026, "grey", a, pill=True, weight="SemiBold")


def _cam(R, t, target=(0.0, 0.0, 0.0), dist=8.6, yaw=0.32, zoom=1.0):
    R.set_camera(yaw=yaw + 0.05 * math.sin(0.18 * t), pitch=0.1, dist=dist, target=target, zoom=zoom)
    R.fit_box = BOX


# ------------------------------------------------------------------ the schematic section (axis = x, front on the left)
XI, XF, XS = -3.1, -2.25, -1.75          # inlet lip, fan, splitter
XC = (-1.55, 0.2)                          # compressor
XB = (0.3, 1.0)                            # burner
XH = (1.08, 1.36)                          # core (high-pressure) turbine
XL = (1.46, 2.15)                          # fan (low-pressure) turbine
XN = 3.0                                   # nozzle exit
XD = 0.9                                   # bypass duct exit
RN = 1.45                                  # nacelle inner radius


def rc(x):
    """Core passage outer radius (the inner wall of the bypass duct is this plus the cowl)."""
    return float(np.interp(x, [XS, XC[0], XC[1], 0.45, 0.85, XH[0], XL[1], XN], [0.8, 0.76, 0.5, 0.62, 0.62, 0.56, 0.78, 0.6]))


def rh(x):
    """Core passage inner radius (hub)."""
    return float(np.interp(x, [XF - 0.3, XF, XC[0], XC[1], XB[1], XL[1], XN, XN + 0.35], [0.05, 0.36, 0.3, 0.38, 0.32, 0.3, 0.24, 0.03]))


def _band(R, xs, lo, hi, color, alpha, z=0.0):
    """A filled band between two radius functions, drawn in both halves of the section."""
    for s in (1, -1):
        for a, b in zip(xs[:-1], xs[1:]):
            R.poly([(a, s * lo(a), z), (b, s * lo(b), z), (b, s * hi(b), z), (a, s * hi(a), z)], color, alpha, shade=False)


def _row3d(R, x, r0, r1, color, turn, alpha=1.0, n=14, w=0.05, still=False):
    """One row of blades as a 3D ring around the axis; rotors turn, stators stay still."""
    d = 0.18 if still else -0.18
    for k in range(n):
        a = 2 * math.pi * k / n + (0 if still else turn)
        P = [(x - w, r0 * math.cos(a), r0 * math.sin(a)), (x - w, r1 * math.cos(a), r1 * math.sin(a)),
             (x + w, r1 * math.cos(a + d), r1 * math.sin(a + d)), (x + w, r0 * math.cos(a + d), r0 * math.sin(a + d))]
        R.poly(P, color, alpha)


def _rows(x0, x1, n):
    return [x0 + (x1 - x0) * (k + 0.5) / n for k in range(n)]


def _path(kind, f):
    """A streamline as (x, y) points: kind 'byp' (radius share f across the duct) or 'core' (share f across the core passage)."""
    xs = np.linspace(-4.2, 4.2, 120)
    if kind == "byp":
        y0 = 0.93 + f * (RN - 0.1 - 0.93)
        ys = [y0 if x < XD else y0 - 0.06 * min(1, (x - XD) / 1.5) for x in xs]
    else:
        y_in = 0.42 + 0.3 * f
        ys = []
        for x in xs:
            if x < XF:
                ys.append(y_in)
            elif x < XC[0]:
                u = (x - XF) / (XC[0] - XF); yc = rh(XC[0]) + f * (rc(XC[0]) - rh(XC[0]))
                ys.append(y_in + (yc - y_in) * ease(u))
            elif x < XN:
                ys.append(rh(x) + (0.2 + 0.6 * f) * (rc(x) - rh(x)))
            else:
                ys.append((rh(XN) + (0.2 + 0.6 * f) * (rc(XN) - rh(XN))) * (1 - 0.15 * min(1, (x - XN) / 1.2)))
    return np.column_stack([xs, ys])


def _speed(kind, x, fast=1.0):
    if kind == "byp":
        return 1.0 + 0.15 * (x > XF) + 0.1 * (x > XD)
    return float(np.interp(x, [XF, XC[0], XC[1], XB[1], XL[1], XN, XN + 1], [1.0, 0.9, 0.42, 0.5, 0.85, 1.1 + 0.9 * fast, 1.2 + 1.2 * fast]))


def _flow(R, t, kind, f, color, alpha=1.0, n=10, rate=0.55, x_max=None, hot=True, size=0.035, sign=(1, -1), fast=1.0, z=0.03):
    """Particles running along one streamline; they bunch where the flow is slow (squeezed) and spread where it is fast."""
    if alpha <= 0.01:
        return
    P = _path(kind, f)
    if x_max is not None:
        P = P[P[:, 0] <= x_max]
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    v = np.array([_speed(kind, x, fast) for x in 0.5 * (P[1:, 0] + P[:-1, 0])])
    tc = np.concatenate([[0], np.cumsum(seg / v)])
    T = tc[-1]
    for j in range(n):
        tau = ((t * rate * 1.6) + j * T / n + 0.37 * f * T) % T
        x = np.interp(tau, tc, P[:, 0]); y = np.interp(tau, tc, P[:, 1])
        c = color
        if kind == "core" and hot:
            c = _mix(AIR, HOT, (x - XB[0]) / 0.6)
        fade = min(1.0, (tau / T) / 0.06, (1 - tau / T) / 0.06)
        for s in sign:
            R.sphere((x, s * y, z), size, c, alpha * fade)


def _engine(R, t, hi=None, a=1.0, spin=1.0, duct=1.0, shafts=0.5, cut=0.0, rows=True, fan_a=1.0):
    """The schematic section. hi: part -> amount lit (inlet, fan, duct, comp, burn, hpt, lpt, nozzle, oshaft, ishaft).
    shafts: how visible the two shafts are; cut: 0..1 opens the hollow outer shaft to show the inner one inside it."""
    hi = hi or {}
    L = lambda k: hi.get(k, 0.0)
    turn_f, turn_c = 1.1 * spin * t, 1.8 * spin * t
    # nacelle (inlet + bypass duct outer wall)
    xs = np.linspace(XI, XD, 14)
    _band(R, xs, lambda x: RN + 0.05 * (x < XI + 0.2), lambda x: RN + 0.16 - 0.05 * max(0, (x - 0.2) / 0.7), _mix("grey", BYP, 0.6 * L("duct")), 0.5 * a * duct)
    xi = np.linspace(XI, XF - 0.15, 5)
    _band(R, xi, lambda x: RN, lambda x: RN + 0.17, _mix("grey", "white", L("inlet")), (0.45 + 0.5 * L("inlet")) * a * duct, 0.01)
    # core cowl (inner wall of the duct) and casing
    xc = np.linspace(XS, XN, 24)
    _band(R, xc, lambda x: rc(x), lambda x: rc(x) + 0.1 + 0.06 * (XS + 0.3 > x), _mix("grey", BYP, 0.5 * L("duct")), 0.55 * a)
    # hub / centre body outline
    xh = np.linspace(XF - 0.3, XN + 0.35, 30)
    for s in (1, -1):
        R.polyline([(x, s * rh(x), 0) for x in xh], "grey", 0.01, 0.6 * a)
    # fan (green): a 3D ring of wide blades
    fl = L("fan")
    _row3d(R, XF, 0.36, RN - 0.04, _mix(FAN, "white", 0.35 * fl), turn_f, (0.55 + 0.45 * fl) * a * fan_a, n=18, w=0.09)
    if rows:
        cl = L("comp")
        for k, x in enumerate(_rows(XC[0], XC[1], 8)):
            r0, r1 = rh(x) + 0.01, rc(x) - 0.01
            if k % 2 == 0:
                _row3d(R, x, r0, r1, _mix(CORE, "white", 0.3 * cl), turn_c, (0.5 + 0.5 * cl) * a, n=14, w=0.045)
            else:
                _row3d(R, x, r0, r1, _mix("grey", "white", 0.3 * cl), 0, (0.4 + 0.4 * cl) * a, n=14, w=0.045, still=True)
        for x in _rows(XH[0], XH[1], 2):
            _row3d(R, x, rh(x) + 0.01, rc(x) - 0.01, _mix(CORE, "white", 0.35 * L("hpt")), turn_c, (0.5 + 0.5 * L("hpt")) * a, n=14, w=0.05)
        for x in _rows(XL[0], XL[1], 4):
            _row3d(R, x, rh(x) + 0.01, rc(x) - 0.01, _mix(FAN, "white", 0.35 * L("lpt")), turn_f, (0.5 + 0.5 * L("lpt")) * a, n=14, w=0.05)
    # burner: a ring-shaped chamber, drawn as two lit boxes in the section
    bl = L("burn")
    _band(R, np.linspace(XB[0], XB[1], 6), lambda x: rh(x) + 0.05, lambda x: rc(x) - 0.05, _mix(BURN, "white", 0.2 * bl), (0.18 + 0.45 * bl) * a, -0.01)
    # nozzle lit
    nl = L("nozzle")
    if nl > 0.01:
        _band(R, np.linspace(XL[1], XN, 8), lambda x: rc(x), lambda x: rc(x) + 0.12, "white", 0.6 * nl * a, 0.02)
    # shafts: inner fan shaft (green) from the fan to the fan turbine; outer hollow core shaft (violet) from the compressor to the core turbine
    sa = shafts * a
    if sa > 0.01:
        io, ii = L("oshaft"), L("ishaft")
        R.line((XF, 0, 0.02), (XL[1] - 0.1, 0, 0.02), _mix(FAN, "white", 0.3 * ii), 0.05 + 0.02 * ii, (0.6 + 0.4 * ii) * sa)
        for s in (1, -1):   # the hollow shaft seen in section: two walls, open in the middle for the inner shaft
            R.poly([(XC[0] + 0.1, s * 0.09, 0.0), (XH[1], s * 0.09, 0.0), (XH[1], s * 0.16, 0.0), (XC[0] + 0.1, s * 0.16, 0.0)],
                   _mix(CORE, "white", 0.3 * io), (0.55 + 0.45 * io) * sa * (1 - 0.55 * cut), shade=False)
        # spokes joining each turbine and its compressor/fan to its shaft
        for x in (XF,) + tuple(_rows(XL[0], XL[1], 4)):
            for s in (1, -1):
                R.line((x, s * 0.03, 0.01), (x, s * rh(x), 0.01), _mix(FAN, "white", 0.3 * ii), 0.022, (0.45 + 0.5 * ii) * sa)
        for x in tuple(_rows(XC[0], XC[1], 8))[::2] + tuple(_rows(XH[0], XH[1], 2)):
            for s in (1, -1):
                R.line((x, s * 0.16, 0.01), (x, s * rh(x), 0.01), _mix(CORE, "white", 0.3 * io), 0.022, (0.45 + 0.5 * io) * sa)
    R.bound((XI - 0.2, 0, 0), 0.05); R.bound((XN + 0.5, 0, 0), 0.05)


def _all_flow(R, t, core=1.0, byp=1.0, fast=1.0, n=9):
    for f in (0.15, 0.5, 0.85):
        _flow(R, t, "byp", f, BYP, byp, n=n, fast=fast)
    for f in (0.2, 0.8):
        _flow(R, t, "core", f, AIR, core, n=n + 3, fast=fast)


# ------------------------------------------------------------------ 1 and 15. the whole engine, running
def s_jet_hero(R, t, dur, p):
    """The turbofan from machines/turbofan.json, assembled and running, its inlet and bypass duct see-through (simplified, not to
    scale). Optional cues: cyan streaks of bypass air flow around the core and a thin white-orange stream through it, labels appear
    on their words. "at": [core stream 'burned', bypass streaks 'goes around', fan lit 'giant fan']; "labels": true shows the three
    labels; "note": bottom note."""
    T = _T(p, dur, (0.2, 0.35, 0.7))
    m = machine.load("turbofan")
    cam = m["camera"]
    R.set_camera(yaw=0.95 + 0.1 * math.sin(0.15 * t), pitch=0.24, dist=cam["dist"] * 0.82, target=(0, -0.1, 0.1))
    R.fit_box = BOX
    fl = grow(t, T[2], 0.6)
    for q in m["parts"]:
        dim = 0.15 if q.get("cover") else 1.0
        if q["name"] == "fan":
            q = dict(q, color=_mix(FAN, "white", 0.35 * fl))
        machine.part(R, q, 0.0, 0.3 * t, dim)
    c = grow(t, T[0], 0.6)
    b = grow(t, T[1], 0.8)
    # streaks in machine space (axis z, front +z): bypass at the duct's middle radius, core through the middle
    for k in range(10):
        ph = 2 * math.pi * k / 10 + 0.5
        for j in range(3):
            u = ((t * 0.35 + j / 3 + k * 0.13) % 1.0)
            z = 4.0 - 7.2 * u
            fa = math.sin(math.pi * u)
            if b > 0.01:
                r = 1.15 if z > -0.4 else 1.15 - 0.1 * min(1, (-0.4 - z) / 1.5)
                R.line((r * math.cos(ph), r * math.sin(ph), z), (r * math.cos(ph), r * math.sin(ph), z + 0.45), BYP, 0.03, 0.9 * b * fa)
    if c > 0.01:
        for j in range(8):
            u = ((t * 0.3 + j / 8) % 1.0)
            z = 4.0 - 7.2 * u
            ph = 2 * math.pi * j / 8
            r = 0.42 if z > 1.6 else float(np.interp(z, [-3.2, -1.8, -0.2, 1.6], [0.3, 0.55, 0.46, 0.5]))
            col = _mix(AIR, HOT, (-0.0 - z) / 0.6)
            R.line((r * math.cos(ph), r * math.sin(ph), z), (r * math.cos(ph), r * math.sin(ph), z + 0.3), col, 0.028, 0.95 * c * math.sin(math.pi * u))
    if p.get("labels"):
        _tag(R, (0, -0.35, -0.3), (0.0, -2.05, 0.6), "a small part is burned", "orange", c)
        _tag(R, (1.15, 0.0, 0.2), (0.0, 2.1, -0.4), "most air goes around", BYP, b)
        _tag(R, (0.0, 1.1, 2.1), (0.0, 1.95, 3.2), "the fan", FAN, fl, 0.03)
    _note(R, p.get("note", "simplified, not to scale"))


# ------------------------------------------------------------------ 2. what it does
def s_jet_flow(R, t, dur, p):
    """The schematic section (illustration, not to scale) with air flowing through: 'a turbofan' label, a big arrow of air pushed
    backward, then an arrow of the plane pushed forward, the pill 'Newton's third law', which becomes 'Newton's third law: push on the air, the air pushes back'.
    "at": [turbofan, push air backward, plane forward, third law, air pushes back]."""
    T = _T(p, dur, (0.12, 0.35, 0.5, 0.62, 0.85))
    _cam(R, t, target=(0.1, 0.0, 0))
    _engine(R, t, a=1.0)
    _all_flow(R, t)
    _tag(R, (XF, RN + 0.15, 0), (XF - 0.3, RN + 0.75, 0), "turbofan: a gas turbine engine", "white", grow(t, T[0], 0.5), 0.03)
    g = grow(t, T[1], 0.8)
    R.arrow((XN + 0.2, -RN - 0.55, 0), (XN + 0.2 + 2.25 * g, -RN - 0.55, 0), BYP, 0.075, g, 0.36)
    R.label((XN + 1.3, -RN - 0.95, 0), "air pushed backward", BYP, 0.028, g)
    h = grow(t, T[2], 0.8)
    R.arrow((XI + 0.6, -RN - 0.55, 0), (XI + 0.6 - 1.2 * h, -RN - 0.55, 0), "amber", 0.05, h, 0.25)
    R.label((XI - 0.1, -RN - 0.95, 0), "plane pushed forward", "amber", 0.028, h)
    _pill(R, "Newton's third law", 0.16, grow(t, T[3], 0.5) * (1 - grow(t, T[4] - 0.3, 0.3)))
    _pill(R, "Newton's third law: push on the air, the air pushes back", 0.16, grow(t, T[4], 0.5))
    _note(R)


# ------------------------------------------------------------------ 4. the fan splits the air
def s_jet_split(R, t, dur, p):
    """Step one, the fan (illustration, not to scale, no numbers): the fan lights and the incoming air arrives; at 'splits' the air
    parts into a thin core stream (white) and a wide bypass stream (cyan); the core and its label 'core: a small part' light, then the
    duct and 'bypass duct: the rest goes around the core'. "at": [fan, pulls in, splits, core, hot heart, around the core]."""
    T = _T(p, dur, (0.1, 0.2, 0.3, 0.42, 0.55, 0.7))
    _cam(R, t, target=(-0.6, 0.0, 0), dist=7.8)
    fl = grow(t, T[0], 0.5)
    co = grow(t, T[3], 0.5)
    du = grow(t, T[5], 0.6)
    _engine(R, t, hi={"fan": fl, "duct": du, "comp": 0.5 * co, "burn": grow(t, T[4], 0.6)}, shafts=0.3)
    inflow = grow(t, T[1], 0.6)
    sp = grow(t, T[2], 0.8)
    xm = XF + 0.1 + (XN + 1.5 - XF) * sp
    for f in (0.15, 0.5, 0.85):
        _flow(R, t, "byp", f, BYP, inflow * (1 if sp > 0.01 else 0.5), n=9, x_max=xm if sp < 1 else None)
    for f in (0.2, 0.8):
        _flow(R, t, "core", f, AIR, inflow, n=12, x_max=xm if sp < 1 else None)
    if inflow > 0.01 and sp < 1:   # air still arriving ahead of the fan, all one colour before the split
        for j in range(12):
            u = ((t * 0.45 + j / 12) % 1.0)
            x = -4.2 + (XF - 0.05 + 4.2) * u
            for s in (1, -1):
                R.sphere((x, s * (0.3 + 1.05 * ((j * 0.37) % 1)), 0.03), 0.03, "white", 0.6 * inflow * (1 - sp) * math.sin(math.pi * u))
    _tag(R, (XF, RN - 0.1, 0.1), (XF - 0.7, RN + 0.5, 0), "fan", FAN, fl, 0.032)
    _tag(R, (-0.6, -0.45, 0.03), (-0.9, -RN - 0.7, 0), "core: a small part", "white", co, 0.028)
    _tag(R, (0.2, 1.18, 0.03), (2.0, RN + 0.3, 0), "bypass duct: the rest goes around the core", BYP, du, 0.028)
    _pill(R, "the fan splits the air in two", 0.16, sp)
    _note(R)


# ------------------------------------------------------------------ 5. squeeze
def s_jet_squeeze(R, t, dur, p):
    """Step two, the compressor, close up in 3D (illustration, not to scale): eight rows of small blades around a drum; the rotor rows
    (violet) turn and light on 'rotors', the stator rows (grey) stay still and light on 'stators'; the passage narrows from front to
    back and air particles bunch closer together row after row, then 'smaller space: pressure climbs'. "at": [compressor, blades,
    rotors, stators, squeezed, pressure]."""
    T = _T(p, dur, (0.1, 0.25, 0.42, 0.55, 0.72, 0.88))
    R.set_camera(yaw=0.62 + 0.06 * math.sin(0.2 * t), pitch=0.18, dist=4.6, target=(0.0, 0.0, 0))
    R.fit_box = BOX
    a0 = 0.4 + 0.6 * grow(t, T[0], 0.6)
    bl = grow(t, T[1], 0.6)
    ro = grow(t, T[2], 0.5)
    st = grow(t, T[3], 0.5)
    sq = grow(t, T[4], 0.8)
    x0, x1 = -1.6, 1.6
    R0 = lambda x: float(np.interp(x, [x0, x1], [1.2, 0.68]))
    H0 = lambda x: float(np.interp(x, [x0, x1], [0.36, 0.5]))
    # casing: rings at the ends and lines along, the near half left open (cutaway)
    for x in (x0 - 0.15, x1 + 0.15):
        r = R0(min(max(x, x0), x1)) + 0.05
        R.polyline([(x, r * math.cos(q), r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)], "grey", 0.012, 0.6 * a0, closed=True)
    for q in np.linspace(0.3, math.pi - 0.3, 7):
        R.polyline([(x, (R0(x) + 0.05) * math.cos(q + math.pi), (R0(x) + 0.05) * -abs(math.sin(q))) for x in np.linspace(x0, x1, 8)], "grey", 0.01, 0.4 * a0)
    # drum
    for x in np.linspace(x0, x1, 9):
        R.polyline([(x, H0(x) * math.cos(q), H0(x) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28)], "grey", 0.01, 0.5 * a0, closed=True)
    xs = _rows(x0, x1, 8)
    for k, x in enumerate(xs):
        if k % 2 == 0:
            c = _mix(CORE, "white", 0.4 * ro)
            _row3d(R, x, H0(x), R0(x), c, 1.6 * t, (0.35 + 0.35 * bl + 0.3 * ro) * a0, n=16, w=0.07)
        else:
            c = _mix("grey", "white", 0.4 * st)
            _row3d(R, x, H0(x), R0(x), c, 0, (0.3 + 0.35 * bl + 0.3 * st) * a0, n=16, w=0.07, still=True)
    # air: particles in the near-side channel, slowing and packing together towards the back
    if sq > 0.01:
        for lane in range(4):
            f = (lane + 0.5) / 4
            for j in range(14):
                u = ((t * 0.18 + j / 14 + lane * 0.11) % 1.0)
                s_ = 1 - (1 - u) ** 1.6     # position: fast at the front, slow at the back (bunching)
                x = x0 - 0.5 + (x1 - x0 + 0.8) * s_
                xc = min(max(x, x0), x1)
                r = H0(xc) + f * (R0(xc) - H0(xc))
                R.sphere((x, r * 0.55, r * 0.83), 0.045, "white", sq * math.sin(math.pi * u) ** 0.5)
    _tag(R, (xs[0], R0(xs[0]) * 0.9, -0.2), (xs[0] - 0.4, 1.75, -0.2), "rotors turn", CORE, ro, 0.03)
    _tag(R, (xs[3], R0(xs[3]) * 0.9, -0.2), (x1 + 0.5, 1.2, -0.2), "stators stay still", "white", st, 0.03)
    _tag(R, (x1, -0.62, 0.2), (x1 + 0.1, -1.1, 0.2), "smaller space: pressure climbs", "amber", grow(t, T[4], 0.5), 0.028)
    _pill(R, "compressor: rows of small, wing-shaped blades", 0.16, grow(t, T[0], 0.6))
    R.bound((x0 - 0.6, 0, 0), 0.05); R.bound((x1 + 0.4, 0, 0), 0.05)
    _note(R)


# ------------------------------------------------------------------ 6. burn
def s_jet_burn(R, t, dur, p):
    """Step three, the burner (combustor), 3D (illustration, not to scale, no temperatures): an annular chamber seen from the front at
    an angle; squeezed air arrives, then a ring of fuel nozzles sprays fuel cones, an igniter sparks ('electric spark at start-up'), the
    flame ring lights, and the chamber's lining is marked 'lined with ceramic, to cope with the heat'. "at": [burner, squeezed air,
    fuel, ring of nozzles, spark, ceramic]."""
    T = _T(p, dur, (0.08, 0.3, 0.45, 0.55, 0.7, 0.86))
    R.set_camera(yaw=0.75 + 0.05 * math.sin(0.2 * t), pitch=0.3, dist=5.6, target=(0.2, 0.0, 0))
    R.fit_box = BOX
    a0 = 0.4 + 0.6 * grow(t, T[0], 0.6)
    air = grow(t, T[1], 0.6)
    fu = grow(t, T[2], 0.6)
    rn = grow(t, T[3], 0.6)
    sp = grow(t, T[4], 0.3)
    ce = grow(t, T[5], 0.6)
    ri, ro, L = 0.75, 1.45, 1.6
    n = 16
    # chamber walls: inner and outer tubes, amber-white when lined
    wall = _mix("grey", (0.95, 0.9, 0.8), ce)
    for r in (ri, ro):
        for x in (0.0, L):
            R.polyline([(x, r * math.cos(q), r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 48)], wall, 0.014 + 0.01 * ce, 0.7 * a0, closed=True)
        for q in np.linspace(0, 2 * math.pi, 16, endpoint=False):
            R.line((0, r * math.cos(q), r * math.sin(q)), (L, r * math.cos(q), r * math.sin(q)), wall, 0.008, (0.35 + 0.3 * ce) * a0)
    # flame: lit once the spark has fired
    fl = grow(t, T[4] + 0.2, 0.8)
    rm = 0.5 * (ri + ro)
    for k in range(n):
        q = 2 * math.pi * (k + 0.5) / n
        nz = np.array([0.0, rm * math.cos(q), rm * math.sin(q)])
        R.sphere(nz, 0.06, "white", rn * a0)
        if fu > 0.01:     # fuel spray cone
            for j in range(5):
                u = ((t * 1.4 + j / 5 + k * 0.07) % 1.0)
                d = np.array([0.15 + 0.7 * u, 0.0, 0.0])
                sp_r = 0.05 + 0.16 * u
                for s in (-1, 1):
                    off = np.array([0.0, s * sp_r * math.cos(q + 1.5708), s * sp_r * math.sin(q + 1.5708)])
                    R.sphere(nz + d + off, 0.025, "amber", fu * (1 - u) * a0)
        if fl > 0.01:
            R.sphere(nz + np.array([0.95, 0, 0]), 0.16 + 0.03 * math.sin(7 * t + k), HOT, 0.55 * fl * a0, glow=True)
    # igniter spark
    ig = np.array([0.5, ro * math.cos(1.2), ro * math.sin(1.2)])
    R.line(ig, ig + np.array([0, 0.4 * math.cos(1.2), 0.4 * math.sin(1.2)]), "grey", 0.03, sp * a0)
    if sp > 0.01:
        flash = max(0.0, math.sin(18 * t)) * (1 - grow(t, T[4] + 1.2, 0.5))
        R.sphere(ig, 0.13, "white", flash * sp, glow=True)
    # squeezed air arriving from the compressor side
    for j in range(10):
        u = ((t * 0.5 + j / 10) % 1.0)
        q = 2 * math.pi * j / 10 + 0.3
        R.sphere((-1.4 + 1.3 * u, rm * math.cos(q), rm * math.sin(q)), 0.04, "white", air * math.sin(math.pi * u) * a0)
    _tag(R, (-0.6, rm * math.cos(2.2), rm * math.sin(2.2)), (-1.2, 2.0, 0.2), "squeezed air in", "white", air, 0.028)
    q0 = 2 * math.pi * (3.5) / n
    _tag(R, (0.0, rm * math.cos(q0), rm * math.sin(q0)), (-0.9, -2.0, 0.6), "a ring of fuel nozzles", "amber", rn, 0.028)
    _tag(R, ig, ig + np.array([0.4, 0.9, 0.0]), "spark at start-up", "white", sp, 0.028)
    _tag(R, (L, -ro * 0.7, -ro * 0.7), (L + 0.8, -1.85, -0.6), "lined with ceramic, to cope with the heat", (0.95, 0.9, 0.8), ce, 0.026)
    _pill(R, "burner (combustor): fuel sprayed in and burned", 0.16, grow(t, T[0], 0.6))
    R.bound((-1.5, 0, 0), 0.05)
    _note(R)


# ------------------------------------------------------------------ 7. spin
def s_jet_turbine(R, t, dur, p):
    """Step four, the turbine (illustration, not to scale): the core of the section is lit; hot gas (orange) rushes through the core
    turbine rows, which light and spin; 'turbine takes energy from the hot flow'; a glowing pulse runs forward along the outer shaft to
    the compressor, which lights and turns: 'shaft carries it to the compressor'; then 'the engine keeps itself spinning'.
    "at": [turbine, hot gas, spins, takes energy, turn the compressor, keeps itself spinning]."""
    T = _T(p, dur, (0.08, 0.18, 0.3, 0.5, 0.64, 0.86))
    _cam(R, t, target=(0.2, 0.0, 0), dist=7.6)
    ht = grow(t, T[0], 0.5)
    sp = grow(t, T[2], 1.0)
    en = grow(t, T[3], 0.6)
    cp = grow(t, T[4], 0.8)
    _engine(R, t, hi={"hpt": ht, "comp": cp, "oshaft": en, "burn": 0.5}, shafts=0.8, duct=0.45, fan_a=0.5, spin=0.15 + 0.85 * sp)
    for f in (0.2, 0.5, 0.8):
        _flow(R, t, "core", f, AIR, grow(t, T[1], 0.6), n=12)
    if en > 0.01:   # energy pulse: turbine -> shaft -> compressor
        u = ((t - T[3]) * 0.55) % 1.0
        x = XH[1] - (XH[1] - XC[0]) * u
        for s in (1, -1):
            R.sphere((x, s * 0.125, 0.03), 0.07, "amber", en, glow=True)
    _tag(R, (XH[0] + 0.1, 0.62, 0.05), (XH[0] + 0.7, RN + 0.95, 0), "turbine: spun by the hot gas", CORE, ht, 0.028)
    _tag(R, (XH[1] - 0.05, -0.55, 0.05), (0.9, -RN - 0.75, 0), "turbine takes energy from the hot flow", CORE, en, 0.028)
    _tag(R, (-0.75, 0.125, 0.05), (-1.9, RN + 0.95, 0), "shaft carries it to the compressor", "amber", cp, 0.028)
    _pill(R, "the engine keeps itself spinning", 0.16, grow(t, T[5], 0.5))
    _note(R)


# ------------------------------------------------------------------ 8. two spools
def s_jet_spools(R, t, dur, p):
    """Two spools, colour-coded (illustration, not to scale). Core spool (violet): the core (front) turbine turns the compressor through
    the OUTER hollow shaft. Fan spool (green): the fan turbine, further back, turns the fan through the INNER shaft, which runs right
    through the hollow one (the outer shaft turns see-through to show it inside). Core air passes the core turbine first, then the fan
    turbine; bypass air passes only the fan and skips the core (no label claims more). Then 'some engines add more spools'.
    "at": [two spools, core turbine to compressor, second turbine further back to fan, runs through, more spools]."""
    T = _T(p, dur, (0.1, 0.3, 0.45, 0.62, 0.82))
    _cam(R, t, target=(-0.1, 0.0, 0), dist=8.2)
    a1 = grow(t, T[1], 0.6)
    a2 = grow(t, T[2], 0.6)
    th = grow(t, T[3], 0.8)
    hi = {"hpt": a1, "comp": a1, "oshaft": a1, "lpt": a2, "fan": a2, "ishaft": a2}
    _engine(R, t, hi=hi, shafts=0.6 + 0.4 * max(a1, a2), cut=th, duct=0.8)
    _all_flow(R, t, core=0.9, byp=0.75, n=8)
    _pill(R, "two spinning sets: spools", 0.16, grow(t, T[0], 0.5) * (1 - grow(t, T[4] - 0.3, 0.3)))
    _pill(R, "some advanced engines add more spools", 0.16, grow(t, T[4], 0.5))
    _tag(R, (XH[0] + 0.1, 0.55, 0.05), (XH[0] + 1.75, RN + 0.5, 0), "core turbine turns the compressor", CORE, a1, 0.026)
    _tag(R, (0.65, 0.125, 0.05), (-2.4, RN + 0.8, 0), "outer hollow shaft", CORE, a1, 0.026)
    _tag(R, (XL[1] - 0.2, -0.7, 0.05), (XL[1] + 0.6, -RN - 0.8, 0), "fan turbine, further back, turns the fan", FAN, a2, 0.026)
    _tag(R, (-1.85, 0.0, 0.05), (-2.6, -RN - 0.8, 0), "inner shaft runs through it", FAN, th, 0.026)
    _note(R)


# ------------------------------------------------------------------ 9. blow
def s_jet_nozzle(R, t, dur, p):
    """Step five, the nozzle (illustration, not to scale, no speeds): the nozzle lights, the core exhaust speeds up as it leaves (the
    particles spread out and stretch into streaks), a 'thrust' arrow grows, 'sets how much air flows through' appears, then a mixer
    blends hot core air with cooler bypass air behind the engine, 'mixed: quieter, in some engines'. "at": [nozzle, speed up, thrust,
    sets the flow, mix]."""
    T = _T(p, dur, (0.08, 0.2, 0.32, 0.45, 0.62))
    _cam(R, t, target=(1.0, 0.0, 0), dist=7.6)
    nz = grow(t, T[0], 0.5)
    fs = grow(t, T[1], 0.8)
    _engine(R, t, hi={"nozzle": nz}, shafts=0.3, duct=0.7)
    for f in (0.2, 0.5, 0.85):
        _flow(R, t, "byp", f, BYP, 0.6, n=8)
    for f in (0.2, 0.5, 0.8):
        _flow(R, t, "core", f, AIR, 1.0, n=13, fast=0.2 + 1.3 * fs)
    th = grow(t, T[2], 0.8)
    R.arrow((XI + 0.6, -RN - 0.45, 0.0), (XI + 0.6 - 1.5 * th, -RN - 0.45, 0.0), "amber", 0.06, th, 0.28)
    R.label((XI - 0.1, -RN - 0.85, 0.0), "thrust", "amber", 0.032, th)
    _tag(R, (XN - 0.3, 0.72, 0.05), (XN + 0.2, RN + 0.75, 0), "nozzle: speeds up the hot exhaust", "white", nz, 0.028)
    _tag(R, (XN - 0.5, -0.4, 0.05), (XN - 0.6, -RN - 0.8, 0), "sets how much air flows through", "white", grow(t, T[3], 0.5), 0.026)
    mx = grow(t, T[4], 0.8)
    if mx > 0.01:   # behind the engine hot and cool air blend
        for j in range(16):
            u = ((t * 0.5 + j / 16) % 1.0)
            x = XN + 0.2 + 1.6 * u
            for s in (1, -1):
                y = s * (0.55 + 0.45 * ((j * 0.61) % 1) * (1 - 0.6 * u))
                R.sphere((x, y, 0.05), 0.04, _mix(HOT, BYP, 0.5), mx * math.sin(math.pi * u))
        R.label((XN + 1.1, -RN + 0.05, 0), "some mix hot + cool air: quieter", _mix(HOT, BYP, 0.5), 0.024, mx)
    _note(R)


# ------------------------------------------------------------------ 10. the bypass ratio
def s_jet_bypass(R, t, dur, p):
    """The bypass ratio in words (illustration, not to scale, no number): the section with the bypass stream (cyan) and the core
    stream (white) both flowing; the duct lights 'air around the core', the core 'air through the core', then the pill 'bypass ratio =
    air around the core / air through it'; then a fuel gauge on the core that barely moves 'fuel: nearly the same' and a big cyan
    arrow 'a lot more air moved' and 'more thrust'. "at": [ratio, around, through, bypass ratio, fuel, more air, more thrust]."""
    T = _T(p, dur, (0.1, 0.18, 0.27, 0.36, 0.52, 0.66, 0.82))
    _cam(R, t, target=(0.0, 0.0, 0), dist=8.4)
    ar = grow(t, T[1], 0.5)
    th = grow(t, T[2], 0.5)
    _engine(R, t, hi={"duct": ar, "comp": 0.4 * th}, shafts=0.3)
    for f in (0.15, 0.5, 0.85):
        _flow(R, t, "byp", f, BYP, 0.55 + 0.45 * ar, n=10)
    for f in (0.2, 0.8):
        _flow(R, t, "core", f, AIR, 0.55 + 0.45 * th, n=12)
    _tag(R, (-0.5, 1.18, 0.03), (-0.9, RN + 0.75, 0), "air around the core", BYP, ar, 0.03)
    _tag(R, (-0.5, -0.5, 0.03), (-0.9, -RN - 0.7, 0), "air through the core", "white", th, 0.03)
    _pill(R, "bypass ratio = air around the core ÷ air through it", 0.16, grow(t, T[3], 0.5) * (1 - grow(t, T[4] - 0.2, 0.3)), "white", 0.03)
    fu = grow(t, T[4], 0.5)
    if fu > 0.01:   # a small gauge: core fuel with and without the fan, nearly the same
        gx, gy = XN - 0.5, -1.1
        for k, (name, v) in enumerate((("fuel, no fan", 0.62), ("fuel, with fan", 0.64))):
            y = gy - 0.68 * k
            R.poly([(gx, y - 0.08, 0), (gx + 1.2 * v, y - 0.08, 0), (gx + 1.2 * v, y + 0.08, 0), (gx, y + 0.08, 0)], "amber", 0.85 * fu, shade=False)
            R.label((gx + 1.2 * v + 1.4, y, 0), name, "amber", 0.027, fu)
        _pill(R, "core fuel: nearly the same", 0.16, fu * (1 - grow(t, T[6] - 0.2, 0.3)), "amber", 0.03)
    ma = grow(t, T[5], 0.8)
    R.arrow((XN + 0.3, RN + 0.45, 0), (XN + 0.3 + 1.4 * ma, RN + 0.45, 0), BYP, 0.08, ma, 0.3)
    R.label((XN + 0.8, RN + 0.85, 0), "a lot more air moved", BYP, 0.026, ma)
    _pill(R, "more thrust for nearly the same fuel", 0.16, grow(t, T[6], 0.5), "green", 0.032)
    _note(R, "illustration, not to scale: no values")


# ------------------------------------------------------------------ 11. narrow and fast, or wide and slow
def s_jet_jets(R, t, dur, p):
    """Why it saves fuel (illustration, no values): two jets of air side by side. Top: a narrow jet, particles racing in long streaks.
    Bottom: a wide jet, particles moving a little more slowly in short streaks, labelled 'more air, a little slower: the trick'. Then
    the pills 'nearly as fuel efficient as turboprops' and 'still good at airliner speeds'. "at": [more air, slowly, turboprops,
    high speeds]."""
    T = _T(p, dur, (0.08, 0.25, 0.55, 0.78))
    R.set_camera(yaw=0.08 * math.sin(0.2 * t), pitch=0.05, dist=7.0, target=(0.3, 0.0, 0))
    R.fit_box = BOX
    a0 = grow(t, 0.2, 0.6)
    wide = grow(t, T[0], 0.7)
    slow = grow(t, T[1], 0.6)
    x0, x1 = -1.6, 3.2
    for yc, hw, v, c, al in ((1.0, 0.18, 1.6, "amber", a0), (-0.9, 0.62, 1.6 - 0.75 * slow, BYP, wide)):
        R.poly([(x0 - 0.9, yc - hw - 0.08, 0), (x0, yc - hw - 0.08, 0), (x0, yc + hw + 0.08, 0), (x0 - 0.9, yc + hw + 0.08, 0)], "grey", 0.5 * al, shade=False)
        rng = np.random.default_rng(3 if hw < 0.3 else 5)
        lanes = rng.random((24 if hw > 0.3 else 8, 2))
        for k, (f, ph) in enumerate(lanes):
            u = (t * v * 0.22 + ph) % 1.0
            x = x0 + (x1 - x0) * u
            y = yc + (f - 0.5) * 2 * hw * (1 + 0.15 * u)
            R.line((x, y, 0), (x + 0.15 + 0.45 * v / 1.6, y, 0), c, 0.028, al * math.sin(math.pi * u))
    R.label((x0 - 0.45, 1.55, 0), "narrow, fast jet", "amber", 0.03, a0)
    R.label((x0 - 1.4, 1.0, 0), "exit", "grey", 0.024, a0)
    R.label((x0 - 1.4, -0.9, 0), "exit", "grey", 0.024, wide)
    _pill(R, "more air, a little more slowly", 0.16, grow(t, T[0], 0.5) * (1 - grow(t, T[2] - 0.3, 0.3)), "white", 0.03)
    R.label((x0 - 0.2, -1.85, 0), "wide, slower jet: more air, a little slower", BYP, 0.03, wide)
    R.bound((x1 + 0.6, 0, 0), 0.05)
    _pill(R, "high bypass: nearly as fuel efficient as turboprops", 0.16, grow(t, T[2], 0.5) * (1 - grow(t, T[3] - 0.3, 0.3)), "white", 0.03)
    _pill(R, "and still good at the high speeds airliners fly", 0.16, grow(t, T[3], 0.5), "white", 0.03)
    _note(R, "illustration: no values")


# ------------------------------------------------------------------ 12. fighters: low bypass with an afterburner
def s_jet_fighter(R, t, dur, p):
    """A low-bypass turbofan (illustration, not to scale): a slim engine with a small fan, a thin bypass duct and a larger share of the air
    through the core, then a long afterburner pipe behind it where extra fuel is sprayed into the exhaust and burns ('more thrust');
    then the pill 'still more efficient than a basic turbojet'. "at": [fighter, low bypass, afterburner, extra fuel, more thrust,
    turbojet]."""
    T = _T(p, dur, (0.08, 0.22, 0.42, 0.55, 0.7, 0.85))
    R.set_camera(yaw=0.3 + 0.05 * math.sin(0.18 * t), pitch=0.1, dist=8.2, target=(0.4, 0.0, 0))
    R.fit_box = BOX
    a0 = grow(t, T[0], 0.6)
    lb = grow(t, T[1], 0.6)
    ab = grow(t, T[2], 0.6)
    fu = grow(t, T[3], 0.5)
    mt = grow(t, T[4], 0.6)
    X0, X1, X2 = -2.6, 1.4, 3.6             # fan, end of core, end of afterburner pipe
    ro, rcore, rhub = 0.78, 0.6, 0.22
    for s in (1, -1):
        R.poly([(X0 - 0.3, s * ro, 0), (X2, s * ro * 0.92, 0), (X2, s * (ro + 0.1), 0), (X0 - 0.3, s * (ro + 0.1), 0)], "grey", 0.55 * a0, shade=False)
        R.poly([(X0 + 0.4, s * rcore, 0), (X1, s * rcore, 0), (X1, s * (rcore + 0.07), 0), (X0 + 0.4, s * (rcore + 0.07), 0)], "grey", 0.55 * a0, shade=False)
        R.polyline([(X0 - 0.2, s * 0.05, 0), (X0, s * rhub, 0), (X1, s * rhub, 0), (X1 + 0.4, s * 0.05, 0)], "grey", 0.01, 0.6 * a0)
    _row3d(R, X0, rhub, ro - 0.03, FAN, 1.2 * t, 0.85 * a0, n=16, w=0.07)
    for x in _rows(X0 + 0.5, X1 - 0.1, 9):
        _row3d(R, x, rhub, rcore - 0.02, CORE if x < 0 else "orange" if x < 0.5 else CORE, 1.8 * t, 0.55 * a0, n=12, w=0.04)
    # flows: thin bypass, larger core share
    for j in range(14):
        u = ((t * 0.3 + j / 14) % 1.0)
        x = -4.0 + 8.0 * u
        for s in (1, -1):
            if x < X2:
                R.sphere((x, s * (rcore + 0.04 + 0.05 * ((j * 0.37) % 1)) if x > X0 else s * 0.7, 0.03), 0.028, BYP, lb * math.sin(math.pi * u))
    for k in range(3):
        for j in range(12):
            u = ((t * 0.28 + j / 12 + k * 0.29) % 1.0)
            x = -4.0 + 8.0 * u
            y = (0.3 + 0.12 * k) if x > X0 else 0.15 + 0.15 * k
            c = _mix(AIR, HOT, (x + 0.3) / 0.6)
            if x > X1 + 0.4 and ab > 0.01:
                c = _mix(c, "red", fu)
            for s in (1, -1):
                R.sphere((x, s * y * (1.25 if x > X1 + 0.3 else 1), 0.02), 0.035, c, a0 * math.sin(math.pi * u))
    if fu > 0.01:   # afterburner: fuel sprayed into the exhaust, flame
        for k in range(8):
            y = -0.45 + 0.9 * k / 7
            R.sphere((X1 + 0.5, y, 0.04), 0.045, "amber", fu)
            R.sphere((X1 + 1.1 + 0.2 * math.sin(6 * t + k), y * 0.9, 0.04), 0.14, HOT, 0.6 * fu, glow=True)
    R.arrow((X0 - 0.6, -1.5, 0), (X0 - 0.6 - 1.2 * mt, -1.5, 0), "amber", 0.06, mt, 0.26)
    R.label((X0 - 1.0, -1.9, 0), "more thrust", "amber", 0.03, mt)
    _tag(R, (X0 + 0.5, rcore + 0.08, 0.03), (X0 + 0.4, 1.35, 0), "low bypass: small fan, thin duct", BYP, lb, 0.026)
    _tag(R, (X1 + 1.4, -ro * 0.95, 0), (X1 + 1.2, -1.55, 0), "afterburner: extra fuel burned in the exhaust", "orange", ab, 0.026)
    _pill(R, "many fighter jets: low-bypass turbofans", 0.16, a0 * (1 - grow(t, T[5] - 0.3, 0.3)))
    _pill(R, "still more efficient than a basic turbojet", 0.16, grow(t, T[5], 0.5), "green")
    R.bound((-4.0, 0, 0), 0.05); R.bound((4.0, 0, 0), 0.05)
    _note(R)


# ------------------------------------------------------------------ 13. the speed limit at the inlet
def s_jet_inlet(R, t, dur, p):
    """Supersonic air slowed in the inlet (illustration, not to scale, no speeds): air streaks arrive fast (long streaks, red-orange
    'faster than sound'), pass angled shock lines at a ramped inlet and come out slower (short cyan streaks) 'slower than sound at
    the fan', reaching the fan face. "at": [speed limit, slower than sound, supersonic plane, slow the air down, fan]."""
    T = _T(p, dur, (0.1, 0.35, 0.55, 0.75, 0.9))
    R.set_camera(yaw=0.2 + 0.05 * math.sin(0.18 * t), pitch=0.08, dist=7.6, target=(0.0, 0.0, 0))
    R.fit_box = BOX
    a0 = grow(t, T[0] * 0.5, 0.6)
    sub = grow(t, T[1], 0.6)
    sup = grow(t, T[2], 0.6)
    sl = grow(t, T[3], 0.8)
    fa = grow(t, T[4], 0.5)
    xr, xf = -0.6, 1.9        # ramp tip, fan face
    # inlet walls: an angled ramp below, a cowl above, narrowing to the fan
    R.poly([(xr, -0.9, 0), (xf, -0.55, 0), (xf, -0.7, 0), (xr, -1.0, 0)], "grey", 0.6 * a0, shade=False)
    R.poly([(xr + 0.6, 0.9, 0), (xf, 0.75, 0), (xf, 0.9, 0), (xr + 0.6, 1.02, 0)], "grey", 0.6 * a0, shade=False)
    _row3d(R, xf + 0.1, 0.15, 0.72, _mix(FAN, "white", 0.4 * fa), 1.2 * t, (0.5 + 0.5 * fa) * a0, n=16, w=0.08)
    # shock lines: appear with "supersonic"
    for k, (x0, y0, x1, y1) in enumerate(((xr, -0.9, xr + 1.1, 0.95), (xr + 0.6, -0.78, xr + 1.6, 0.9))):
        R.line((x0, y0, 0.02), (x1, y1, 0.02), "amber", 0.018, 0.85 * sup)
    for j in range(22):
        lane = (j * 0.41) % 1
        y = -0.7 + 1.4 * lane
        u = ((t * 0.32 + j / 22) % 1.0)
        x = -3.8 + 5.6 * u
        before = x < xr + 0.6 + 0.5 * (y + 0.9)
        v = 1.0 if (before or sl < 0.01) else 1.0 - 0.6 * sl
        c = _mix("orange", BYP, 0 if before else sl) if sup > 0.01 else BYP
        L = 0.55 * v if sup > 0.01 or before else 0.3
        al = a0 * math.sin(math.pi * u)
        R.line((x - L, y * (1 if before else 0.85), 0.03), (x, y * (1 if before else 0.85), 0.03), c, 0.026, al)
    R.label((-2.7, 1.4, 0), "supersonic air: faster than sound", "orange", 0.028, sup)
    _tag(R, (xr + 1.4, 0.2, 0.03), (xr + 1.2, -1.55, 0), "the inlet slows the air down", BYP, sl, 0.028)
    _tag(R, (xf + 0.1, 0.72, 0.05), (xf + 0.6, 1.45, 0), "fan: air must arrive slower than sound", FAN, max(sub * 0.0, fa), 0.026)
    _pill(R, "for high efficiency: slower than the speed of sound", 0.16, sub)
    R.bound((-3.9, 0, 0), 0.05); R.bound((xf + 0.5, 0, 0), 0.05)
    _note(R)


SCENES.update({"jet_hero": s_jet_hero, "jet_flow": s_jet_flow, "jet_split": s_jet_split, "jet_squeeze": s_jet_squeeze, "jet_burn": s_jet_burn,
               "jet_turbine": s_jet_turbine, "jet_spools": s_jet_spools, "jet_nozzle": s_jet_nozzle, "jet_bypass": s_jet_bypass,
               "jet_jets": s_jet_jets, "jet_fighter": s_jet_fighter, "jet_inlet": s_jet_inlet})
